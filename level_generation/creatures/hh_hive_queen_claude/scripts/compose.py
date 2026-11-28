#!/usr/bin/env python3
"""Maps of the Queen's three texture sets from their 4K Meshy paints (TEXTURE_QUALITY_PASS.md, CLAUDE_CREATURE_TEXTURES.md).

    compose.py body <paint job>     body (lower 3/4 of the paint) + head (upper 1/4): queen_* and queen_head_*
    compose.py limb <paint job>     the shared scythe-limb set: limb_*

Per set: colour 4K -> final size once (Lanczos), gentle grade (fine 1.0, local 0.3, AO 0.5, contrast 1.06, saturation
1.15) with the rest-pose AO; normal (+y down -> glTF +y up) and ORM (AO, roughness, metal 0) at half size; RGB region
mask (R flesh, G purple-black chitin, B bone: horns, claws, spikes, blades); emission mask (the egg sac's membrane and
the eyes: the paint's own hot ember texels); gutter fill last. Sizes: body 2048 x 1536, head 2048 x 512 (the head's
own set, a 1K-equivalent), limb 1024 x 1024.
Ramps: textures/queen_ramps.json, the boss skin reproducing the paint (kc_apply.py owns the bound skin's key colours).
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

P = Path(__file__).resolve().parents[1]
SHARED = P.parent / 'claude_shared'
sys.path[:0] = [str(SHARED), str(P.parent / 'hh_ashkite_claude' / 'scripts')]
from gutter_fill import coverage, pad
from region_variants import fit_ramps, srgb_to_linear
import glb as glbmod

Image.MAX_IMAGE_PIXELS = None
which, job = sys.argv[1], sys.argv[2]
tex = P / 'textures'
tex.mkdir(exist_ok=True)
paint = P / 'meshy' / job
HEAD_SHARE = 0.25
LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)


def soft(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def tris(upload):
    g = glbmod.Glb(str(upload))
    doc = g.json if hasattr(g, 'json') else g.doc
    prim = doc['meshes'][0]['primitives'][0]
    pos = g.accessor(prim['attributes']['POSITION']).astype(np.float64)
    uv = g.accessor(prim['attributes']['TEXCOORD_0']).astype(np.float64)
    tri = g.accessor(prim['indices']).reshape(-1, 3)
    return pos, uv, tri


def raster(tri_uv, w, h):
    from PIL import ImageDraw
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    for t in tri_uv:
        d.polygon([(float(u * w), float(v * h)) for u, v in t], fill=255)
    return np.asarray(im, np.float32) / 255


def load(kind, box, size, mode):
    im = Image.open(paint / f'texture_urls_0_{kind}.png').convert(mode)
    W, H = im.size
    if box:
        im = im.crop((0, int(box[0] * H), W, int(box[1] * H)))
    return im.resize(size, Image.Resampling.LANCZOS)


def classes(rgb):
    """flesh, chitin, bone weights from the graded colour (same rules as the Gullet Maw, the same paint family)."""
    hsv = np.asarray(Image.fromarray(np.uint8(np.clip(rgb, 0, 1) * 255)).convert('HSV'), np.float32) / 255
    h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    hc = np.where(h < 120, h + 360, h)
    bone = soft(0.5 - s, 0.0, 0.12) * soft(v, 0.5, 0.66)
    br = rgb[..., 2] / np.maximum(rgb[..., 0], 1e-3)
    # the Queen's chitin is painted maroon-violet: bluer than the flesh (b/r over 0.42-0.52) and darker
    purple = np.maximum(soft(352 - hc, 0, 8), soft(br, 0.42, 0.52)) * soft(0.56 - v, 0, 0.14) * (1 - bone)
    red = np.clip(1 - bone - purple, 0, 1)
    return red, purple, bone


def make_set(stem, box, size, tri_uv, glow_tri_uv, ao_box, glow_rule):
    """One texture set: tri_uv in this set's own [0,1] (glTF v down)."""
    w, h = size
    raw = tex / f'{stem}_base_raw.png'
    load('base_color', box, (w, h), 'RGB').save(raw)
    ao_full = Image.open(tex / ('limb_ao.png' if stem == 'limb' else 'queen_ao.png')).convert('L')
    A = ao_full.size[1]
    ao_img = ao_full.crop((0, int(ao_box[0] * A), ao_full.size[0], int(ao_box[1] * A))).resize((w, h), Image.BILINEAR)
    ao_file = tex / f'{stem}_ao_set.png'
    ao_img.save(ao_file)
    subprocess.run([sys.executable, str(SHARED / 'grade_basecolor.py'), '--ao', str(ao_file), '--fine', '1.0',
                    '--local', '.3', '--ao-strength', '.5', '--contrast', '1.06', '--saturation', '1.15', str(raw)],
                   check=True)
    graded = raw.with_name(raw.stem + '_graded.png')
    base = np.asarray(Image.open(graded).convert('RGB'), np.float32) / 255
    cov = coverage(tri_uv, h, w)
    hw, hh = w // 2, h // 2
    cov_h = coverage(tri_uv, hh, hw)
    normal = np.asarray(load('normal', box, (hw, hh), 'RGB'), np.float32) / 127.5 - 1
    normal[..., 1] *= -1
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-4)
    rough = np.asarray(load('roughness', box, (hw, hh), 'L'), np.float32) / 255
    ao = np.asarray(ao_img.resize((hw, hh), Image.BILINEAR), np.float32) / 255
    orm = np.stack([ao, np.clip(rough, 0.45, 0.95), np.zeros_like(ao)], -1)
    b1 = np.asarray(Image.open(graded).convert('RGB').resize((hw, hh), Image.Resampling.LANCZOS), np.float32) / 255
    red, purple, bone = classes(b1)
    glow_geo = raster(glow_tri_uv, hw, hh) if len(glow_tri_uv) else np.zeros((hh, hw), np.float32)
    lum = b1 @ LUMA
    hot = soft(b1[..., 0] - b1[..., 2], 0.3, 0.7) * soft(b1[..., 1] - b1[..., 2], 0.08, 0.35) * soft(lum, 0.18, 0.5)
    if glow_rule == 'sac':
        emis = glow_geo * (0.25 + 0.75 * hot)
        keep = 1 - ndimage.gaussian_filter(glow_geo, 1.0)
    elif glow_rule == 'eyes':
        emis = soft(hot, 0.45, 0.8) * soft(lum, 0.35, 0.6)
        keep = 1 - ndimage.gaussian_filter(emis, 0.8)
    else:
        emis = np.zeros_like(lum)
        keep = np.ones_like(lum)
    regions = [ndimage.gaussian_filter(m, 0.8) * keep for m in (red, purple, bone)]
    mask = np.stack(regions, -1)
    mask = pad(np.uint8(np.clip(mask * 255, 0, 255)), cov_h)
    emis = pad(np.uint8(np.clip(ndimage.gaussian_filter(emis, 0.6) * 255, 0, 255)), cov_h)
    share = float((emis > 25).sum() / max(cov_h.sum(), 1))
    Image.fromarray(pad(np.uint8(np.clip(base * 255, 0, 255)), cov)).save(tex / f'{stem}_basecolor.png')
    Image.fromarray(pad(np.uint8(np.clip((normal + 1) * 127.5, 0, 255)), cov_h)).save(tex / f'{stem}_normal.png')
    Image.fromarray(pad(np.uint8(np.clip(orm * 255, 0, 255)), cov_h)).save(tex / f'{stem}_orm.png')
    Image.fromarray(mask, 'RGB').save(tex / f'{stem}_region_mask.png')
    Image.fromarray(emis, 'L').save(tex / f'{stem}_emission.png')
    # boss skin ramps reproduce the paint (darkened a little: a red-sky room washes flesh toward salmon)
    m2 = [np.asarray(Image.fromarray(mask[..., i]).resize((w, h), Image.Resampling.BILINEAR), np.float32) / 255
          for i in range(3)]
    lin = srgb_to_linear(base)

    def dark(k):
        o = np.clip(lin * k, 0, 1)
        return np.where(o <= 0.0031308, o * 12.92, 1.055 * o ** (1 / 2.4) - 0.055)

    ramps, fits = [], {}
    for i, (region, k) in enumerate((('flesh', 0.8), ('chitin', 0.85), ('bone', 0.95))):
        fitted, err = fit_ramps(base, {'boss': dark(k)}, m2[i], core_threshold=0.7)
        ramps.append(fitted['boss'])
        fits[region] = err
    print(stem, 'emission share', round(share * 100, 2), '%', 'fit', fits, flush=True)
    return {'emission_share_pct': round(share * 100, 2), 'fit': fits, 'ramps': ramps,
            'regions_pct': [round(float((m > 0.5).mean() * 100), 1) for m in regions]}


report = {'job': job}
if which == 'body':
    info = json.loads((P / 'work' / 'queen_rig.json').read_text())
    pos, uv, tri = tris(P / 'export' / 'queen_upload.glb')
    tuv = uv[tri]
    vc = tuv[..., 1].mean(1)
    head = vc < HEAD_SHARE                      # glTF v: the head strip is the top quarter of the image
    c = np.array(info['sac_centre'])
    cg = np.array([c[0], c[2], -c[1]])         # Blender -> glTF axes
    cen = pos[tri].mean(1)
    d = np.linalg.norm(cen - cg, axis=1)
    sac = (~head) & (d < info['sac_r'] * 1.035) & (cen[:, 1] < cg[1] + info['sac_r'] * 0.9)
    body_uv = tuv[~head].copy()
    body_uv[..., 1] = (body_uv[..., 1] - HEAD_SHARE) / (1 - HEAD_SHARE)
    sac_uv = tuv[sac].copy()
    sac_uv[..., 1] = (sac_uv[..., 1] - HEAD_SHARE) / (1 - HEAD_SHARE)
    head_uv = tuv[head].copy()
    head_uv[..., 1] = head_uv[..., 1] / HEAD_SHARE
    report['sac_triangles'] = int(sac.sum())
    report['queen'] = make_set('queen', (HEAD_SHARE, 1.0), (2048, 1536), body_uv, sac_uv, (HEAD_SHARE, 1.0), 'sac')
    report['queen_head'] = make_set('queen_head', (0.0, HEAD_SHARE), (2048, 512), head_uv, [], (0.0, HEAD_SHARE), 'eyes')
else:
    pos, uv, tri = tris(P / 'export' / 'limb_upload.glb')
    report['limb'] = make_set('limb', None, (1024, 1024), uv[tri], [], (0.0, 1.0), None)
cfg_path = tex / 'queen_ramps.json'
cfg = json.loads(cfg_path.read_text()) if cfg_path.exists() else {'variants': ['hh_hive_queen'], 'materials': []}
names = {'queen': ('QueenBody', 'queen_region_mask.png'), 'queen_head': ('QueenHead', 'queen_head_region_mask.png'),
         'limb': ('QueenLimb', 'limb_region_mask.png')}
for stem, (mat, mask) in names.items():
    if stem in report:
        cfg['materials'] = [m for m in cfg['materials'] if m['base'] != mat]
        ramps = report[stem].pop('ramps')
        cfg['materials'].append({'base': mat, 'prefix': mat, 'mask': mask, 'ramps': {'hh_hive_queen': ramps}})
        if stem == 'queen':
            cfg['materials'] = [m for m in cfg['materials'] if m['base'] != 'SacDead']
            cfg['materials'].append({'base': 'SacDead', 'prefix': 'SacDead', 'mask': mask,
                                     'ramps': {'hh_hive_queen': ramps}})
order = {'QueenBody': 0, 'QueenHead': 1, 'QueenLimb': 2, 'SacDead': 3}
cfg['materials'].sort(key=lambda m: order[m['base']])
cfg_path.write_text(json.dumps(cfg) + '\n')
(tex / f'compose_{which}.json').write_text(json.dumps(report, indent=1, default=float) + '\n')
print('wrote', which)
