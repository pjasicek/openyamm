#!/usr/bin/env python3
"""Magog King textures and tier ramps (T of rob_devil, 0 credits). Run in the project folder with the gltf venv python.
Inputs: the devil's final set (textures/dv_*.png, copied), work/uv_v1_uv.npz (the devil's per-face data; the head faces
are unchanged), work/tail_uv.json (magog_mesh.py).

- Head set (1K, HeadUV; it carries the tail too):
  - the tail's rects take a skin patch of the body set (the largest all-skin square of the 1K body maps, mirror-tiled
    along the tail's length and round it; normal flattened to half and signed for the mirrors), region skin;
  - region G "bone": the head faces grey in the body paint (horns and teeth), feathered;
- Body set: unchanged colour; region G emptied (the whip is gone).
- Tier looks (HSV per region on the devil's tier-A paint) fitted to ramps (region_variants): skin toward Maestro
  xm1077's orange (its lit median), bone ivory, leather dark; B burnt red-orange, C amber gold (the four MonList rows
  share xm1077 and one tint: B and C are our choice).
Writes textures/mg_*.png and textures/mg_ramps.json; review/tex_mg_*.png."""
import json, sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from horn_mask import fix_roots
T = Path('textures'); D = np.load('work/uv_v1_uv.npz'); TJ = json.load(open('work/tail_uv.json'))
S = 1024


def lin(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def srgb(l):
    l = np.clip(l, 0, 1); return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)


def load(name, mode='RGB'):
    return np.asarray(Image.open(T / name).convert(mode)).astype(float) / 255


def raster(uv, faces, size):
    im = Image.new('I', (size, size)); d = ImageDraw.Draw(im)
    for f in faces:
        d.polygon([(float(u * size), float((1 - w) * size)) for u, w in uv[f]], fill=int(f) + 1)
    return np.asarray(im).astype(np.int64)


body = load('dv_basecolor.png'); body1k = np.asarray(Image.open(T / 'dv_basecolor.png').resize((S, S), Image.LANCZOS)).astype(float) / 255
bnorm = load('dv_normal_1k.png'); bmr = load('dv_metal_rough_1k.png'); bmask = load('dv_region_mask.png', 'RGBA')
hcol = load('dv_head_basecolor.png'); hnorm = load('dv_head_normal_1k.png'); hmr = load('dv_head_metal_rough_1k.png')
hmask = load('dv_head_region_mask.png', 'RGBA'); hemit = load('dv_head_emission_mask.png', 'L')

# ---- skin patch: the largest all-skin square in the 1K body maps
skin1k = (bmask[..., 2] > 0.95) & (bmask[..., 0] < 0.05) & (bmask[..., 1] < 0.05)
dist = ndimage.distance_transform_cdt(skin1k, metric='chessboard')
cy, cx = np.unravel_index(np.argmax(dist), dist.shape); r = int(dist[cy, cx]) - 1
P = slice(cy - r, cy + r + 1), slice(cx - r, cx + r + 1)
pc, pn, pm = body1k[P], bnorm[P], bmr[P]; PS = pc.shape[0]
pc = np.clip(pc - ndimage.gaussian_filter(pc, (6, 6, 0)) + np.median(pc.reshape(-1, 3), 0), 0, 1)   # fine detail only
pm = np.clip(pm - ndimage.gaussian_filter(pm, (6, 6, 0)) + np.median(pm.reshape(-1, 3), 0), 0, 1)
print('PATCH', 'centre', (int(cx), int(cy)), 'size', PS)


def mirror(i, n):
    i = np.mod(i, 2 * n); flip = i >= n
    return np.where(flip, 2 * n - 1 - i, i), flip


# ---- tail rects in the head set
L, NR, R0, R1, TD = TJ['tail_length'], TJ['rings'], TJ['R0'], TJ['R1'], TJ['TD']; G = TJ['grid']; cell = S / G
ss = np.linspace(0, L, NR)
tailcov = np.zeros((S, S), bool)
for rc in TJ['rects']:
    y0, x0 = int(rc['y'] * cell), int(rc['x'] * cell)
    hh, ww = (rc['w'], rc['h']) if rc['rot'] else (rc['h'], rc['w'])
    H, W = int(hh * cell), int(ww * cell)
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    uu, vv = (yy + 0.5) / H, (xx + 0.5) / W                    # rect-local, before the rotation
    if not rc['rot']:
        uu, vv = (xx + 0.5) / W, (yy + 0.5) / H
    if rc['kind'] == 'tube':                                 # undo magog_mesh's half-cell margin; mirror round the tube
        mu, mv = 0.5 / rc['w'], 0.5 / rc['h']
        uu = (uu - mu) / (1 - 2 * mu); vv = np.clip((vv - mv) / (1 - 2 * mv), 0, 1)
        i0, i1 = rc['rings']; s = ss[i0] + vv * (ss[i1] - ss[i0])
        rad = R0 + (R1 - R0) * (s / L) ** 0.75
        sx = np.abs(uu - 0.5) * 2 * math.pi * rad * TD; sy = s * TD
    else:
        sx = uu * W; sy = vv * H + 37.0                       # the arrowhead: plain patch
    ix, fx = mirror(np.round(sx).astype(int), PS); iy, fy = mirror(np.round(sy).astype(int), PS)
    # texture rows run top-down; our rect y is from the bottom (UV v up)
    ty0 = S - y0 - H
    sl = (slice(ty0, ty0 + H), slice(x0, x0 + W))
    hcol[sl] = pc[iy, ix][::-1]
    n = pn[iy, ix].copy() * 2 - 1
    n[..., 0] = np.where(fx, -n[..., 0], n[..., 0]); n[..., 1] = np.where(fy, -n[..., 1], n[..., 1])
    n[..., :2] *= 0.5; n /= np.linalg.norm(n, axis=-1, keepdims=True)
    if rc['rot']:
        n = n[..., [1, 0, 2]]
    hnorm[sl] = ((n + 1) / 2)[::-1]
    hmr[sl] = pm[iy, ix][::-1]
    hmask[sl] = np.array([0, 0, 1, 1.0]); hemit[sl] = 0
    tailcov[sl] = True
print('TAIL texels', int(tailcov.sum()))

# ---- bone region of the head set (horns, teeth): head faces grey in the body paint
head = D['head']; HU = D['HU']; UV = D['UV']; tri = D['tri']; co = D['co']
hf = np.nonzero(head)[0]
f0 = raster(HU, hf, S) - 1; cov = (f0 >= 0) & ~tailcov
Bh = np.asarray(Image.fromarray((body * 255).astype(np.uint8)).convert('HSV')).astype(float) / 255
cuv = UV[hf].mean(1)
gx = np.clip((cuv[:, 0] * body.shape[1]).astype(int), 0, body.shape[1] - 1)
gy = np.clip(((1 - cuv[:, 1]) * body.shape[0]).astype(int), 0, body.shape[0] - 1)
bonef = np.zeros(len(head), bool); bonef[hf[Bh[gy, gx, 1] < 0.3]] = True
bone = cov & bonef[np.maximum(f0, 0)]
bone_w = np.clip(ndimage.gaussian_filter(bone.astype(float), 1.0) * cov, 0, 1)
hmask[..., 1] = np.where(tailcov, 0, bone_w); hmask[..., 2] = np.where(tailcov, 1, hmask[..., 2] * (1 - bone_w))
bmask[..., 1] = 0
print('BONE head texels', int(bone.sum()), 'faces', int(bonef.sum()))

# ---- tier looks and ramps
M = np.asarray(Image.open('../rise_of_baa/native/xm1077/standing_views.png').convert('RGBA')).astype(float)
MH = np.asarray(Image.open('../rise_of_baa/native/xm1077/standing_views.png').convert('RGB').convert('HSV')).astype(float)
orange = (M[..., 3] > 128) & (MH[..., 0] * 360 / 255 > 8) & (MH[..., 0] * 360 / 255 < 30) & (MH[..., 1] > 150) & (MH[..., 2] > 50)
m_rgb = np.median(M[..., :3][orange], 0) / 255
m_hsv = np.asarray(Image.fromarray((m_rgb[None, None] * 255).astype(np.uint8)).convert('HSV')).astype(float)[0, 0] / 255
print('MAESTRO skin', (m_rgb * 255).round().tolist(), 'hsv', (m_hsv * [360, 1, 1]).round(3).tolist(), 'px', int(orange.sum()))


def hsv_of(rgb):
    return np.asarray(Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).convert('HSV')).astype(float) / 255


def tier_look(base, W, spec):
    out = base.copy(); hsv = hsv_of(base)
    for k, w in W.items():
        hh, ss_, vv = spec[k]
        x = hsv.copy(); x[..., 0] = hh / 360
        x[..., 1] = np.minimum(1, ss_ * np.clip(hsv[..., 1] / 0.6, 0.3, 1.2)) if ss_ >= 0 else np.clip(-ss_, 0, 1)
        x[..., 2] = np.clip(hsv[..., 2] * vv, 0, 1)
        rgbt = np.asarray(Image.fromarray((x * 255).astype(np.uint8), 'HSV').convert('RGB')).astype(float) / 255
        out = out * (1 - w[..., None]) + rgbt * w[..., None]
    return out


bskin = skin1k
v_dev = float(np.median(hsv_of(body1k)[..., 2][bskin]))
VA = float(np.clip(m_hsv[2] / v_dev, 1.0, 3.0)) ** 0.75                     # three quarters of the way to Maestro's lit value
print('VALUE devil skin', round(v_dev, 3), 'Maestro', round(float(m_hsv[2]), 3), 'gain', round(VA, 3))
SPEC = {'mg_a': {'leather': (20, 0.3, 0.8), 'bone': (40, -0.18, 2.4), 'skin': (float(m_hsv[0] * 360) + 6, 0.95, VA)},
        'mg_b': {'leather': (5, 0.4, 0.7), 'bone': (32, -0.3, 1.7), 'skin': (8, 0.98, VA * 0.8)},
        'mg_c': {'leather': (35, 0.25, 1.1), 'bone': (45, -0.08, 2.8), 'skin': (34, 0.85, VA * 1.12)}}
sys.path.insert(0, '../claude_shared')
import region_variants as RV
REG = ('leather', 'bone', 'skin')
mats = []
sets = (('BaaDevil_A', 'BaaDevil', body1k, bmask, 'mg_region_mask.png'),
        ('BaaDevilHead_A', 'BaaDevilHead', hcol, hmask, 'mg_head_region_mask.png'))
fits = {}
for name, prefix, base, mask, maskname in sets:
    W = {k: mask[..., i] for i, k in enumerate(REG)}
    looks = {'base': base}; looks.update({vn: tier_look(base, W, sp) for vn, sp in SPEC.items()})
    flat = {k: v.reshape(-1, 3)[:, None] for k, v in looks.items()}
    for k in REG:
        if (W[k] >= 0.9).sum() >= 100:                      # a region this set lacks takes the other set's ramp
            fits[name, k], err = RV.fit_ramps(flat['base'], {vn: flat[vn] for vn in SPEC}, W[k].reshape(-1)[:, None])
            print('FIT', name, k, json.dumps(err)[:160])
    if mask is hmask:
        fix_roots(hmask, hcol, cov, f0, co[tri], HU)
    RV.write_mask([mask[..., i] for i in range(3)], T / maskname, size=S)
    for vn in SPEC:
        Image.fromarray((np.clip(looks[vn], 0, 1) * 255).astype(np.uint8)).save(f'review/tex_{vn}_{prefix}.png')
for name, prefix, base, mask, maskname in sets:
    other = next(n for n, *_ in sets if n != name)
    ramps = {vn: [(fits.get((name, k)) or fits[other, k])[vn] for k in REG] for vn in SPEC}
    mats.append(dict(base=name, prefix=prefix, mask=maskname, regions=list(REG), ramps=ramps))
Image.fromarray((np.clip(hcol, 0, 1) * 255).round().astype(np.uint8)).save(T / 'mg_head_basecolor.png')
Image.fromarray((np.clip(hnorm, 0, 1) * 255).round().astype(np.uint8)).save(T / 'mg_head_normal_1k.png')
Image.fromarray((np.clip(hmr, 0, 1) * 255).round().astype(np.uint8)).save(T / 'mg_head_metal_rough_1k.png')
Image.fromarray((np.clip(hemit, 0, 1) * 255).round().astype(np.uint8)).save(T / 'mg_head_emission_mask.png')
json.dump(dict(variants=list(SPEC), materials=mats,
               note='Magog King (xm1077): skin toward Maestro orange; B burnt red-orange, C amber gold (our choice)'),
          open(T / 'mg_ramps.json', 'w'), indent=1)
print('DONE')
