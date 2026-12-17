"""Outline of the crescent fan from the prop master's alpha (prop_wings/01_front.png): marching squares on the alpha
at half resolution, loops linked, Douglas-Peucker simplified and lightly smoothed. Writes JSON with the loops in
master pixel coordinates (x right, y down) and the fan's bounding box and horn row.
Usage: python3 wings_contour.py <01_front.png> <out.json> [epsilon_px]"""
import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage

src, out = sys.argv[1], sys.argv[2]
eps = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
a = np.array(Image.open(src).convert('RGBA'))[..., 3].astype(float) / 255
# clean: largest component + its holes kept, tiny specks dropped
m = a > 0.5
lab, n = ndimage.label(m)
sizes = ndimage.sum(m, lab, range(1, n + 1))
m = lab == 1 + int(np.argmax(sizes))
# small holes (< 400 px) filled
holes = ndimage.binary_fill_holes(m) & ~m
hl, hn = ndimage.label(holes)
hs = ndimage.sum(holes, hl, range(1, hn + 1))
for i, s in enumerate(hs):
    if s < 400:
        m[hl == i + 1] = True
F = 2
f = ndimage.zoom(ndimage.gaussian_filter(m.astype(float), 1.0), 1.0 / F, order=1)
H, W = f.shape
f = np.pad(f, 1)
iso = 0.5
# marching squares: segments between edge midpoints (linear interpolation)
segs = []


def interp(p1, v1, p2, v2):
    t = (iso - v1) / (v2 - v1)
    return (p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1]))


for y in range(f.shape[0] - 1):
    for x in range(f.shape[1] - 1):
        v = [f[y, x], f[y, x + 1], f[y + 1, x + 1], f[y + 1, x]]
        idx = sum(1 << k for k in range(4) if v[k] > iso)
        if idx in (0, 15):
            continue
        P = [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]
        E = []
        for k in range(4):
            k2 = (k + 1) % 4
            if (v[k] > iso) != (v[k2] > iso):
                E.append(interp(P[k], v[k], P[k2], v[k2]))
        if len(E) == 2:
            segs.append((E[0], E[1]))
        elif len(E) == 4:
            segs.append((E[0], E[1])); segs.append((E[2], E[3]))
# link segments into loops
key = lambda p: (round(p[0], 4), round(p[1], 4))
adj = {}
for i, (p, q) in enumerate(segs):
    adj.setdefault(key(p), []).append(i)
    adj.setdefault(key(q), []).append(i)
used = np.zeros(len(segs), bool)
loops = []
for i in range(len(segs)):
    if used[i]:
        continue
    used[i] = True
    p, q = segs[i]
    loop = [p, q]
    cur = q
    while True:
        nxt = [j for j in adj[key(cur)] if not used[j]]
        if not nxt:
            break
        j = nxt[0]; used[j] = True
        a2, b2 = segs[j]
        cur = b2 if key(a2) == key(cur) else a2
        if key(cur) == key(loop[0]):
            break
        loop.append(cur)
    if len(loop) > 20:
        loops.append(np.array(loop))


def rdp(pts, e):
    if len(pts) < 3:
        return pts
    d = pts[-1] - pts[0]
    nrm = np.hypot(*d)
    if nrm < 1e-9:
        dist = np.hypot(*(pts - pts[0]).T)
    else:
        dist = np.abs(d[0] * (pts[:, 1] - pts[0, 1]) - d[1] * (pts[:, 0] - pts[0, 0])) / nrm
    k = int(np.argmax(dist))
    if dist[k] > e:
        return np.vstack([rdp(pts[:k + 1], e)[:-1], rdp(pts[k:], e)])
    return np.vstack([pts[0], pts[-1]])


result = []
for L in loops:
    L = (L - 1) * F + (F - 1) / 2.0            # back to master pixels
    # light smoothing (closed loop)
    for _ in range(2):
        L = 0.25 * np.roll(L, 1, 0) + 0.5 * L + 0.25 * np.roll(L, -1, 0)
    # simplify: split the closed loop at its farthest point
    k = int(np.argmax(np.hypot(*(L - L[0]).T)))
    S = np.vstack([rdp(L[:k + 1], eps)[:-1], rdp(np.vstack([L[k:], L[:1]]), eps)[:-1]])
    area = 0.5 * np.sum(S[:, 0] * np.roll(S[:, 1], -1) - np.roll(S[:, 0], -1) * S[:, 1])
    result.append({'points': S.round(2).tolist(), 'area': float(area), 'n_raw': len(L)})
result.sort(key=lambda r: -abs(r['area']))
rows = np.where(m.any(1))[0]; cols = np.where(m.any(0))[0]
horn_row = float(np.mean(np.where(m[:, cols.min()])[0]))
info = {'source': src, 'bbox': [int(cols.min()), int(rows.min()), int(cols.max()), int(rows.max())],
        'horn_row': horn_row, 'loops': result}
json.dump(info, open(out, 'w'))
print('loops', [(len(r['points']), round(r['area'])) for r in result], 'bbox', info['bbox'], 'horn row', horn_row)
