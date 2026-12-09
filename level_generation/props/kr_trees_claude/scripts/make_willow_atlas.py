#!/usr/bin/env python3
"""Kore's willow leaf atlas (shared/willow_*): the clump cards of the willow's crown, which drew MM8's maple sprays (the
shared leaf atlas) and read as maple clumps over the strands. Four 512 px cells (2 x 2 in 1024), each a spray of
thin twigs radiating from the hub with narrow leaves (ambientCG LeafSet018, CC0, narrowed to 35 % as
make_willow.py's strands) alternating along them and pointing out and a little down the twig, a few leaves across the
hub. Leaves take make_willow.py's yellow-green palette; the atlas is normalised to the willow's albedo ALBEDO (the
strand texture is normalised to this atlas's mean), so cards and strands share one colour and the leaf tint is 1. Each leaf keeps its
tangent normal, rotated with it; RGB and normals are filled into transparent texels from the nearest opaque one.
A cell spans one card (about 1.1 m), so a 60-80 px leaf is 13-17 cm.
Writes willow_basecolor.png, willow_normal.png, willow.json. Usage: make_willow_atlas.py"""
import json, math, os
import numpy as np
from PIL import Image
from scipy import ndimage
import common

lin, srgb = common.lin, common.srgb
SRC = os.path.join(common.SOURCE, 'LeafSet018')
color = np.asarray(Image.open(os.path.join(SRC, 'LeafSet018_1K-PNG_Color.png')).convert('RGB'), np.float32) / 255
alpha = np.asarray(Image.open(os.path.join(SRC, 'LeafSet018_1K-PNG_Opacity.png')).convert('L'), np.float32) / 255
normal = np.asarray(Image.open(os.path.join(SRC, 'LeafSet018_1K-PNG_NormalGL.png')).convert('RGB'), np.float32) / 255
if alpha.shape != color.shape[:2]:
    alpha = np.asarray(Image.fromarray((alpha * 255).astype(np.uint8)).resize(color.shape[1::-1]), np.float32) / 255
if normal.shape[:2] != color.shape[:2]:
    normal = np.asarray(Image.fromarray((normal * 255).astype(np.uint8)).resize(color.shape[1::-1]), np.float32) / 255
lab, _ = ndimage.label(alpha > 0.5)
leaves = []
for sl in ndimage.find_objects(lab):
    if sl[0].stop - sl[0].start < 100:
        continue
    c, a, n = color[sl], alpha[sl], normal[sl]
    leaves.append((c, a, n, lin(c)[a > 0.5].mean(0)))
# The atlas carries the willow's final albedo (the species' target_srgb equals it, so the leaf tint is 1): glTF COLOR_0
# is stored normalised, so a tint above 1 would be clamped (the first willow's strands lost their yellow that way).
ALBEDO = np.array([218, 220, 92])
REF = lin(ALBEDO / 255.0)
PALETTE = [([176, 214, 64], 0.45), ([194, 222, 72], 0.2), ([150, 200, 60], 0.15), ([222, 220, 68], 0.2)]
CELL = 512


def resize(img, w, h):
    return np.asarray(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS),
                      np.float32) / 255


def paste(acc_c, acc_a, acc_n, r, bx, by, angle_deg, length, value):
    """A narrow leaf with its base at (bx, by), tip at screen angle angle_deg (0 = up, clockwise)."""
    c, a, nm, mean = leaves[int(r.integers(len(leaves)))]
    s = length / c.shape[0]
    h, w = max(int(c.shape[0] * s), 4), max(int(c.shape[1] * s * 0.35), 3)
    c, a, nm = resize(c, w, h), resize(a, w, h), resize(nm, w, h)
    n = nm * 2 - 1
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    pad = lambda img: np.concatenate([img, np.zeros(img.shape, img.dtype)], 0)  # noqa: E731
    cR = ndimage.rotate(pad(c), -angle_deg, reshape=True, order=1)
    aR = ndimage.rotate(pad(a), -angle_deg, reshape=True, order=1)
    nR = ndimage.rotate(pad(n), -angle_deg, reshape=True, order=1)
    th = math.radians(-angle_deg)
    nx, ny = nR[..., 0], -nR[..., 1]
    rx = nx * math.cos(th) - ny * math.sin(th); ry = nx * math.sin(th) + ny * math.cos(th)
    nR = np.stack([rx, -ry, nR[..., 2]], -1) * 0.5 + 0.5
    weights = np.array([p[1] for p in PALETTE]); weights /= weights.sum()
    target = lin(np.array(PALETTE[int(r.choice(len(PALETTE), p=weights))][0]) / 255.0)
    cl = target * value * lin(np.clip(cR, 0, 1)) / mean
    hh, ww = aR.shape
    ox, oy = int(round(bx - ww / 2)), int(round(by - hh / 2))
    ys_, xs_ = np.nonzero(aR > 0.05)
    if ys_.size == 0 or oy + ys_.min() < 8 or ox + xs_.min() < 8 or oy + ys_.max() >= CELL - 8 \
            or ox + xs_.max() >= CELL - 8:
        return 0
    x0, y0 = max(ox, 0), max(oy, 0); x1, y1 = min(ox + ww, CELL), min(oy + hh, CELL)
    sub = (slice(y0 - oy, y1 - oy), slice(x0 - ox, x1 - ox))
    region = (slice(y0, y1), slice(x0, x1))
    av = np.clip(aR[sub], 0, 1)[..., None]
    acc_c[region] = acc_c[region] * (1 - av) + srgb(np.clip(cl[sub], 0, 1)) * av
    acc_n[region] = acc_n[region] * (1 - av) + nR[sub] * av
    acc_a[region] = np.maximum(acc_a[region], av[..., 0])
    return 1


def spray(seed):
    r = np.random.default_rng(seed)
    acc_c = np.zeros((CELL, CELL, 3), np.float32); acc_a = np.zeros((CELL, CELL), np.float32)
    acc_n = np.zeros((CELL, CELL, 3), np.float32); acc_n[...] = (0.5, 0.5, 1.0)
    yy, xx = np.mgrid[:CELL, :CELL]
    origin = np.array([CELL * 0.5, CELL * 0.5]) + r.uniform(-10, 10, 2)
    twigs = int(r.integers(8, 11))
    placed = 0
    for heading in np.linspace(0, 360, twigs, endpoint=False) + r.uniform(0, 360) + r.uniform(-12, 12, twigs):
        steps = int(r.uniform(85, 110)); ang = math.radians(heading); p = origin.copy(); path = []
        bend = r.uniform(-0.006, 0.006)
        for i in range(steps):
            path.append(p.copy()); p += 2.0 * np.array([math.sin(ang), -math.cos(ang)]); ang += bend + r.uniform(-0.015, 0.015)
        for i, (tx, ty) in enumerate(path):
            if i < 0.25 * steps:
                continue                                     # no twig at the hub (no dark star from below)
            w = 1.2 * (1 - i / steps) + 0.6
            m = (xx - tx) ** 2 + (yy - ty) ** 2 < w * w
            acc_c[m] = (0.26, 0.21, 0.12); acc_a[m] = 1
        k = 0
        f = 0.22
        while f < 0.97:
            i = min(int(f * steps), steps - 1); tx, ty = path[i]
            side = 1 if k % 2 == 0 else -1
            value = r.uniform(0.85, 1.15) * (0.8 + 0.2 * f)
            placed += paste(acc_c, acc_a, acc_n, r, tx, ty, heading + side * r.uniform(22, 42), r.uniform(60, 80), value)
            f += r.uniform(0.05, 0.08); k += 1
        tx, ty = path[-1]
        placed += paste(acc_c, acc_a, acc_n, r, tx, ty, heading + r.uniform(-8, 8), r.uniform(62, 80), r.uniform(0.95, 1.15))
    for _ in range(int(r.integers(8, 12))):                   # leaves across the hub
        heading = r.uniform(0, 360); d = r.uniform(0, 40)
        tx, ty = origin + d * np.array([math.sin(math.radians(heading + 140)), -math.cos(math.radians(heading + 140))])
        placed += paste(acc_c, acc_a, acc_n, r, tx, ty, heading, r.uniform(60, 76), r.uniform(0.85, 1.05))
    border = np.zeros_like(acc_a); border[6:-6, 6:-6] = 1
    return acc_c, acc_a * border, acc_n, placed


size = 2 * CELL
base = np.zeros((size, size, 4), np.float32); nrm = np.zeros((size, size, 3), np.float32); nrm[...] = (0.5, 0.5, 1.0)
cells = []
for cell, seed in enumerate((6101, 6102, 6103, 6104)):
    c, a, nm, placed = spray(seed)
    row, col = divmod(cell, 2)
    sl = (slice(row * CELL, (row + 1) * CELL), slice(col * CELL, (col + 1) * CELL))
    base[sl[0], sl[1], :3] = c; base[sl[0], sl[1], 3] = a; nrm[sl] = nm
    cells.append({'group': 'green', 'uv': [col * 0.5, 1 - (row + 1) * 0.5, 0.5, 0.5], 'leaves': int(placed)})
inside = base[..., 3] > 0.5
scale = REF / lin(base[..., :3][inside]).mean(0)
base[..., :3] = srgb(np.clip(lin(base[..., :3]) * scale, 0, 1))
idx = ndimage.distance_transform_edt(~inside, return_distances=False, return_indices=True)
base[..., :3] = base[..., :3][idx[0], idx[1]]
nrm = np.where(inside[..., None], nrm, nrm[idx[0], idx[1]])
Image.fromarray((np.clip(base, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(common.shared_path('willow_basecolor.png'))
Image.fromarray((np.clip(nrm, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGB').save(common.shared_path('willow_normal.png'))
linear = lin(base[..., :3])
for k, c in enumerate(cells):
    row, col = divmod(k, 2)
    sl = (slice(row * CELL, (row + 1) * CELL), slice(col * CELL, (col + 1) * CELL))
    a = inside[sl]
    c['mean_linear'] = [round(float(v), 5) for v in linear[sl][a].mean(0)]
    c['coverage'] = round(float(a.mean()), 4)
json.dump({'size': [size, size], 'cells': cells}, open(common.shared_path('willow.json'), 'w'), indent=1)
print('WILLOW atlas', [(c['leaves'], c['coverage']) for c in cells])
