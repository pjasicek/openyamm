#!/usr/bin/env python3
"""Shared maps of the Bile Bloat from its 4K Meshy paint on our UVs (TEXTURE_QUALITY_PASS.md /
CLAUDE_CREATURE_TEXTURES.md; adapted from hh_gullet_maw_claude/scripts/compose.py).

    compose.py <paint job>

1. Colour 4K -> 2K once (Lanczos); gentle grade (grade_basecolor.py fine 1.0, local 0.3, AO 0.5, contrast 1.06,
   saturation 1.15) with the rest-pose AO; normal (+y down -> glTF +y up) and ORM (AO, roughness, metal 0) at 1K.
2. Region mask (1K RGB): R flesh (red hue), G chitin and veins (purple-black), B bone (pale spikes and claws). The
   yellow-green core and the ember seams stay out of every region (their paint is shared by every tier).
3. Emission mask (1K grey): the yellow-green core where the paint glows, only on the burst shards (triangles above
   the husk cut), so the corpse (husk + tentacles) never glows; per-tier colour is set in runtime.sh.
4. Ramps (textures/bloat_ramps.json) for the skins hh_bloat_a/b/c and hh_bloat_swollen (H-3: tiers differ only in
   flesh / chitin ramps; the boss has its own), fitted by least squares to recolour targets.
5. gutter_fill last on every map.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

P = Path(__file__).resolve().parents[1]
SHARED = P.parent / 'claude_shared'
sys.path[:0] = [str(SHARED), str(P.parent / 'hh_ashkite_claude' / 'scripts')]
from gutter_fill import coverage, pad
from region_variants import fit_ramps, srgb_to_linear
import glb as glbmod

job = sys.argv[1]
tex = P / 'textures'
paint = P / 'meshy' / job
upload = P / 'export' / 'bloat_upload.glb'
rig = json.loads((P / 'work' / 'bloat_rig.json').read_text())

g = glbmod.Glb(str(upload))
doc = g.json if hasattr(g, 'json') else g.doc
prim = doc['meshes'][0]['primitives'][0]
pos = g.accessor(prim['attributes']['POSITION']).astype(np.float64)
uv = g.accessor(prim['attributes']['TEXCOORD_0']).astype(np.float64)
tri = g.accessor(prim['indices']).reshape(-1, 3)
tri_uv = uv[tri]
cen_h = pos[tri][:, :, 1].mean(1)                      # glTF y up = model height
shard_tri = cen_h > rig['cut'] + 0.02
print('triangles', len(tri), 'above the husk cut', int(shard_tri.sum()))


def raster_mask(sel, size):
    im = Image.new('L', (size, size), 0)
    d = ImageDraw.Draw(im)
    for t in tri_uv[sel]:
        d.polygon([(float(u * size), float(v * size)) for u, v in t], fill=255)
    return np.asarray(im, np.float32) / 255


def load(kind, size, mode):
    return Image.open(paint / f'texture_urls_0_{kind}.png').convert(mode).resize((size, size), Image.Resampling.LANCZOS)


raw = tex / 'bloat_base_raw.png'
load('base_color', 2048, 'RGB').save(raw)
ao_file = tex / 'bloat_ao.png'
subprocess.run([sys.executable, str(SHARED / 'grade_basecolor.py'), '--ao', str(ao_file), '--fine', '1.0', '--local', '.3',
                '--ao-strength', '.5', '--contrast', '1.06', '--saturation', '1.15', str(raw)], check=True)
graded = raw.with_name(raw.stem + '_graded.png')
base = np.asarray(Image.open(graded).convert('RGB'), np.float32) / 255
cov2 = coverage(tri_uv, 2048, 2048)
cov1 = coverage(tri_uv, 1024, 1024)

normal = np.asarray(load('normal', 1024, 'RGB'), np.float32) / 127.5 - 1
normal[..., 1] *= -1
normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-4)
rough = np.asarray(load('roughness', 1024, 'L'), np.float32) / 255
ao = np.asarray(Image.open(ao_file).convert('L').resize((1024, 1024), Image.Resampling.LANCZOS), np.float32) / 255
orm = np.stack([ao, np.clip(rough, 0.35, 0.92), np.zeros_like(ao)], -1)       # wet flesh may stay glossy

b1 = np.asarray(Image.open(graded).convert('RGB').resize((1024, 1024), Image.Resampling.LANCZOS), np.float32) / 255
hsv = np.asarray(Image.fromarray(np.uint8(b1 * 255)).convert('HSV'), np.float32) / 255
h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]


def soft(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


hc = np.where(h < 120, h + 360, h)                       # crimson continuum: 330 .. 380
# The painted core is saturated yellow-orange to yellow (hue 28-52, s ~1): a blob, while the ember seams are thin
# lines (an opening keeps the blob).
core = soft(h, 24, 30) * (1 - soft(h, 65, 80)) * soft(s, 0.7, 0.85) * soft(v, 0.5, 0.65)
blob = ndimage.binary_dilation(ndimage.binary_opening(core > 0.5, iterations=3), iterations=4)
core = core * ndimage.gaussian_filter(blob.astype(np.float32), 1.5)
ember = soft(h, 8, 16) * (1 - soft(h, 45, 60)) * soft(s, 0.6, 0.8) * soft(v, 0.55, 0.75) * (1 - core)
bone = soft(0.45 - s, 0.0, 0.12) * soft(v, 0.5, 0.65) * (1 - core) * (1 - ember)
purple = soft(352 - hc, 0, 8) * soft(0.52 - v, 0, 0.14) * (1 - bone) * (1 - core)
red = np.clip(1 - bone - purple - core - ember, 0, 1)
regions = [ndimage.gaussian_filter(m, 0.8) for m in (red, purple, bone)]
tot = np.maximum(sum(regions), 1e-6)
regions = [r / np.maximum(tot, 1) for r in regions]
mask = np.stack(regions, -1)
mask = pad(np.uint8(np.clip(mask * 255, 0, 255)), cov1)

lum = b1 @ np.array([0.2126, 0.7152, 0.0722], np.float32)
shard1 = ndimage.binary_erosion(raster_mask(shard_tri, 1024) > 0.5, iterations=1).astype(np.float32)
# Around the blob the paint's flesh warms to orange: a weaker glow there widens the core (the masters' big patch).
near = ndimage.gaussian_filter(ndimage.binary_dilation(blob, iterations=16).astype(np.float32), 4)
halo = near * soft(h, 8, 22) * soft(s, 0.55, 0.75) * soft(v, 0.35, 0.55) * (1 - core)
emis = shard1 * np.maximum(core * (0.45 + 0.55 * soft(lum, 0.35, 0.75)), 0.4 * halo)
emis = pad(np.uint8(np.clip(ndimage.gaussian_filter(emis, 0.6) * 255, 0, 255)), cov1)
share = float((emis > 25).sum() / max(cov1.sum(), 1))
print('emission share of the atlas', round(share * 100, 2), '%; region shares',
      [round(float((m * (cov1 > 0)).sum() / cov1.sum()) * 100, 1) for m in (red, purple, bone, core)])

Image.fromarray(pad(np.uint8(np.clip(base * 255, 0, 255)), cov2)).save(tex / 'bloat_basecolor.png')
Image.fromarray(pad(np.uint8(np.clip((normal + 1) * 127.5, 0, 255)), cov1)).save(tex / 'bloat_normal.png')
Image.fromarray(pad(np.uint8(np.clip(orm * 255, 0, 255)), cov1)).save(tex / 'bloat_orm.png')
Image.fromarray(mask, 'RGB').save(tex / 'bloat_region_mask.png')
Image.fromarray(emis, 'L').save(tex / 'bloat_emission.png')

w2 = [np.asarray(Image.fromarray(mask[..., i]).resize((2048, 2048), Image.Resampling.BILINEAR), np.float32) / 255
      for i in range(3)]
lin = srgb_to_linear(base)
l2 = lin @ np.array([0.2126, 0.7152, 0.0722])


def enc(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)


def recolour(tint, gain):
    t = np.array(tint, np.float64)
    t = t / (t @ np.array([0.2126, 0.7152, 0.0722]))
    return enc(l2[..., None] * gain * t)


def dark(k):
    return enc(lin * k)


# H-3: dark red-maroon flesh, purple-black chitin, bone; the Creepmire adds sickly bile tones by tier.
targets = {
    'hh_bloat_a': [dark(0.62), dark(0.8), dark(0.92)],                                   # Bile Bloat: the paint
    'hh_bloat_b': [recolour([0.30, 0.05, 0.12], 0.55), recolour([0.09, 0.05, 0.12], 0.7),  # Gall Bloat: bruised
                   recolour([0.80, 0.70, 0.45], 0.9)],
    'hh_bloat_c': [recolour([0.30, 0.20, 0.07], 0.62), recolour([0.05, 0.07, 0.04], 0.6),  # Plague Bloat: sickly
                   recolour([0.70, 0.66, 0.42], 0.85)],
    'hh_bloat_swollen': [recolour([0.42, 0.03, 0.05], 0.62), recolour([0.12, 0.03, 0.14], 0.65),
                         recolour([0.86, 0.80, 0.66], 1.0)],                                 # The Swollen: crimson
}
ramps = {k: [] for k in targets}
fits = {}
for i, region in enumerate(('flesh', 'chitin', 'bone')):
    fitted, err = fit_ramps(base, {k: tg[i] for k, tg in targets.items()}, w2[i], core_threshold=0.7)
    for k in targets:
        ramps[k].append(fitted[k])
    fits[region] = err
cfg = {'variants': list(targets), 'materials': [
    {'base': 'Bloat', 'prefix': 'Bloat', 'mask': 'bloat_region_mask.png', 'ramps': ramps}]}
(tex / 'bloat_ramps.json').write_text(json.dumps(cfg) + '\n')
(tex / 'bloat_compose.json').write_text(json.dumps({'job': job, 'emission_share_pct': round(share * 100, 2),
                                                    'fit': fits}, indent=1, default=float) + '\n')
print('ramp fit', fits)
