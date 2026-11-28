#!/usr/bin/env python3
"""Shared maps of one model from its 4K Meshy paint on our UVs (TEXTURE_QUALITY_PASS.md / CLAUDE_CREATURE_TEXTURES.md).

    compose.py maw|ganglion <paint job>

1. Colour 4K -> 2K once (Lanczos); gentle grade (grade_basecolor.py fine 1.0, local 0.3, AO 0.5, contrast 1.06,
   saturation 1.15) with the rest-pose AO; normal (+y down -> glTF +y up) and ORM (AO, roughness, metal 0) at 1K.
2. Region mask (1K RGBA): R flesh (red hue), G chitin and veins (purple-black), B bone (pale teeth, claws, spikes;
   also every loose mesh piece of the Maw). The glowing parts (Maw throat, Ganglion knot) stay out of every region.
3. Emission mask (1K grey): the Maw's throat cone / the Ganglion's knot piece, weighted by the paint's own glow.
4. Ramps (textures/<m>_ramps.json): the Maw's boss skin reproduces the paint; its alternate skin ("gorged": bruised
   violet flesh, green-black chitin, yellowed bone) is a recolour target fitted by least squares. The Ganglion has one
   skin (no ramps).
5. gutter_fill last on every map.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

P = Path(__file__).resolve().parents[1]
SHARED = P.parent / 'claude_shared'
sys.path[:0] = [str(SHARED), str(P.parent / 'hh_ashkite_claude' / 'scripts')]
from gutter_fill import coverage, pad, uv_triangles
from region_variants import fit_ramps, write_mask, srgb_to_linear
import glb as glbmod

model, job = sys.argv[1], sys.argv[2]
tex = P / 'textures'
tex.mkdir(exist_ok=True)
paint = P / 'meshy' / job
upload = P / 'export' / f'{model}_upload.glb'

# --- geometry classes per triangle (upload GLB: positions welded to find loose pieces) -------------------------
g = glbmod.Glb(str(upload))
doc = g.json if hasattr(g, 'json') else g.doc
prim = doc['meshes'][0]['primitives'][0]
pos = g.accessor(prim['attributes']['POSITION']).astype(np.float64)
uv = g.accessor(prim['attributes']['TEXCOORD_0']).astype(np.float64)
tri = g.accessor(prim['indices']).reshape(-1, 3)
key = np.round(pos, 5)
_, weld = np.unique(key, axis=0, return_inverse=True)
weld = weld.ravel()
wt = weld[tri]
n = weld.max() + 1
e = np.concatenate([wt[:, [0, 1]], wt[:, [1, 2]], wt[:, [2, 0]]])
A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n))
_, lab = connected_components(A + A.T, directed=False)
tlab = lab[wt[:, 0]]
sizes = np.bincount(tlab)
order = np.argsort(-sizes)
print('components', len(order), 'largest', sizes[order[:4]].tolist())
if model == 'maw':
    glow_comp = order[1]                              # the toothed throat cone
    loose = np.isin(tlab, order[2:])                  # teeth, spikes
else:
    # The knot piece: the component whose triangles' centres are inside the knot band with the widest extent.
    info = json.loads((P / 'work' / 'ganglion_rig.json').read_text())
    lo_k, hi_k = info['knot_band']
    best = None
    for c in order[:12]:
        p = pos[tri[tlab == c]].reshape(-1, 3)        # glTF: y up
        if p[:, 1].min() > lo_k - 0.2 and p[:, 1].max() < hi_k + 0.45:
            ext = max(np.ptp(p[:, 0]), np.ptp(p[:, 2]))
            if ext > 1.0 and (best is None or ext > best[1]):
                best = (c, ext)
    glow_comp = best[0]
    loose = np.zeros(len(tri), bool)
glow_tri = tlab == glow_comp
print('glow triangles', int(glow_tri.sum()), 'loose', int(loose.sum()))
tri_uv = uv[tri]


def raster_mask(sel, size):
    """Texels covered by the selected triangles (centre test, glTF v down)."""
    from PIL import ImageDraw
    im = Image.new('L', (size, size), 0)
    d = ImageDraw.Draw(im)
    for t in tri_uv[sel]:
        d.polygon([(float(u * size), float(v * size)) for u, v in t], fill=255)
    return np.asarray(im, np.float32) / 255


# --- colour --------------------------------------------------------------------------------------------------------
def load(kind, size, mode):
    return Image.open(paint / f'texture_urls_0_{kind}.png').convert(mode).resize((size, size), Image.Resampling.LANCZOS)


raw = tex / f'{model}_base_raw.png'
load('base_color', 2048, 'RGB').save(raw)
ao_file = tex / f'{model}_ao.png'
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
orm = np.stack([ao, np.clip(rough, 0.45, 0.95), np.zeros_like(ao)], -1)

# --- classes on the colour (1K) ------------------------------------------------------------------------------------
b1 = np.asarray(Image.open(graded).convert('RGB').resize((1024, 1024), Image.Resampling.LANCZOS), np.float32) / 255
import colorsys
hsv = np.asarray(Image.fromarray(np.uint8(b1 * 255)).convert('HSV'), np.float32) / 255
h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]


def soft(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


hc = np.where(h < 120, h + 360, h)                       # crimson continuum: 330 .. 380
bone = soft(0.5 - s, 0.0, 0.12) * soft(v, 0.55, 0.7)      # pale teeth, claws, spikes
purple = soft(352 - hc, 0, 8) * soft(0.56 - v, 0, 0.14) * (1 - bone)   # purple-black chitin and veins
red = np.clip(1 - bone - purple, 0, 1)
glow1 = raster_mask(glow_tri, 1024)
keep = 1 - ndimage.gaussian_filter(glow1, 1.0)
regions = [ndimage.gaussian_filter(m, 0.8) * keep for m in (red, purple, bone)]
tot = np.maximum(sum(regions), 1e-6)
regions = [r / np.maximum(tot, 1) for r in regions]
mask = np.stack(regions + [np.zeros_like(red)], -1)
mask = pad(np.uint8(np.clip(mask * 255, 0, 255)), cov1)

# --- emission -------------------------------------------------------------------------------------------------------
lum = b1 @ np.array([0.2126, 0.7152, 0.0722], np.float32)
if model == 'maw':
    hot = soft(b1[..., 0] - b1[..., 2], 0.25, 0.6) * soft(lum, 0.12, 0.45)
    emis = glow1 * (0.35 + 0.65 * hot)
else:
    hot = soft(b1[..., 0] + b1[..., 2] - 1.2 * b1[..., 1], 0.3, 0.9)     # magenta-violet
    emis = glow1 * (0.3 + 0.7 * hot)
emis = pad(np.uint8(np.clip(ndimage.gaussian_filter(emis, 0.6) * 255, 0, 255)), cov1)
share = float((emis > 25).sum() / max(cov1.sum(), 1))
print('emission share of the atlas', round(share * 100, 2), '%')

# --- write maps (gutters filled last) --------------------------------------------------------------------------------
Image.fromarray(pad(np.uint8(np.clip(base * 255, 0, 255)), cov2)).save(tex / f'{model}_basecolor.png')
Image.fromarray(pad(np.uint8(np.clip((normal + 1) * 127.5, 0, 255)), cov1)).save(tex / f'{model}_normal.png')
Image.fromarray(pad(np.uint8(np.clip(orm * 255, 0, 255)), cov1)).save(tex / f'{model}_orm.png')
Image.fromarray(mask[..., :3], 'RGB').save(tex / f'{model}_region_mask.png')   # RGB: 3 regions, no alpha
Image.fromarray(emis, 'L').save(tex / f'{model}_emission.png')

report = {'job': job, 'emission_share_pct': round(share * 100, 2), 'glow_triangles': int(glow_tri.sum())}
if model == 'maw':
    # Ramps fitted on the 2K colour against recolour targets (sRGB in 0..1), region weights resampled to 2K.
    w2 = [np.asarray(Image.fromarray(mask[..., i]).resize((2048, 2048), Image.Resampling.BILINEAR), np.float32) / 255
          for i in range(3)]
    lin = srgb_to_linear(base)
    l2 = lin @ np.array([0.2126, 0.7152, 0.0722])

    def recolour(tint, gain):
        """Target: the texel's luminance x gain, tinted (linear rgb normalised to luminance 1)."""
        t = np.array(tint, np.float64)
        t = t / (t @ np.array([0.2126, 0.7152, 0.0722]))
        out = np.clip(l2[..., None] * gain * t, 0, 1)
        return np.where(out <= 0.0031308, out * 12.92, 1.055 * out ** (1 / 2.4) - 0.055)

    def dark(k):
        out = np.clip(lin * k, 0, 1)
        return np.where(out <= 0.0031308, out * 12.92, 1.055 * out ** (1 / 2.4) - 0.055)

    # Boss skin: the paint's own hues, darker (H-3: dark red-maroon flesh; the paint reads salmon in daylight).
    targets = {
        'hh_gullet_maw': [dark(0.55), dark(0.75), dark(0.9)],
        'hh_gullet_maw_b': [recolour([0.26, 0.04, 0.17], 0.5), recolour([0.05, 0.085, 0.045], 0.6),
                            recolour([0.75, 0.62, 0.30], 0.95)],
    }
    ramps = {v: [] for v in targets}
    fits = {}
    for i, region in enumerate(('flesh', 'chitin', 'bone')):
        fitted, err = fit_ramps(base, {v: tg[i] for v, tg in targets.items()}, w2[i], core_threshold=0.7)
        for v in targets:
            ramps[v].append(fitted[v])
        fits[region] = err
    cfg = {'variants': list(targets), 'materials': [
        {'base': 'Maw', 'prefix': 'Maw', 'mask': 'maw_region_mask.png', 'ramps': ramps},
        {'base': 'DeadThroat', 'prefix': 'DeadThroat', 'mask': 'maw_region_mask.png', 'ramps': ramps}]}
    (tex / 'maw_ramps.json').write_text(json.dumps(cfg) + '\n')
    report['fit'] = fits
    print('ramp fit', fits)
(tex / f'{model}_compose.json').write_text(json.dumps(report, indent=1, default=float) + '\n')
print('wrote', model, 'maps')
