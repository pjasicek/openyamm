#!/usr/bin/env python3
"""quick.py <ref.glb> <new.glb> [...] --level 3 : a small software picture of far levels, for choosing budgets between game runs (the game stays the judge). For every P-pose of poses.json and six
directions it draws the mesh (front faces only, own textures, soft light) at the size the game shows that level, four times supersampled, and prints against the LEVEL ABOVE and against LOD0
of the reference: outline overlap and mean colour difference; --parts lists where the outline differs (part of the pixel, mm of area per picture)."""
import argparse, io, json, sys, collections, re; from pathlib import Path; import numpy as np; from PIL import Image
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]; from skin import load, acc, pose, posed
ap = argparse.ArgumentParser(); ap.add_argument('ref'); ap.add_argument('new', nargs='*'); ap.add_argument('--level', type=int, default=3); ap.add_argument('--ss', type=int, default=3); ap.add_argument('--parts', action='store_true'); ap.add_argument('--scale', type=float, default=105.42); ap.add_argument('--png'); ap.add_argument('--poses', default=str(Path(__file__).resolve().parents[2] / 'work/reduce/poses.json')); a = ap.parse_args()
PX = {1: 550, 2: 220, 3: 88}[a.level]; DIAM = 2.16; S = PX / DIAM * a.ss; VIEWS = [(az, 8) for az in range(0, 360, 60)]
T = {'stand': ('Standing', 1.35), 'walk': ('Walking', .27), 'run': ('Running', .18), 'attack': ('Attack', .333), 'cast': ('Cast', .867), 'death': ('Death', .8), 'dead': ('Dead', 1.)}
def tex(d, B, m):
    p = d['materials'][m]['pbrMetallicRoughness']['baseColorTexture']['index']; v = d['bufferViews'][d['images'][d['textures'][p]['source']]['bufferView']]; im = Image.open(io.BytesIO(B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])).convert('RGB'); k = max(1, im.width // 512); return np.asarray(im.resize((im.width // k, im.height // k), Image.BOX)).astype(float)
def draw(X, N, U, C, F, part, az, el, size, cen):
    z, e = np.radians(az), np.radians(el); D = -np.array([np.sin(z) * np.cos(e), np.sin(e), np.cos(z) * np.cos(e)]); r = np.cross(D, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, D); x, y, w = (X - cen) @ r * S + size / 2, size / 2 - (X - cen) @ u * S, (X - cen) @ D; t = F; ar = (x[t[:, 1]] - x[t[:, 0]]) * (y[t[:, 2]] - y[t[:, 0]]) - (x[t[:, 2]] - x[t[:, 0]]) * (y[t[:, 1]] - y[t[:, 0]]); k = np.flatnonzero(ar < 0); t = t[k]     # front faces
    xs, ys = x[t], y[t]; x0, y0 = np.floor(xs.min(1)).astype(int).clip(0, size - 1), np.floor(ys.min(1)).astype(int).clip(0, size - 1); nx, ny = np.ceil(xs.max(1)).astype(int).clip(1, size) - x0, np.ceil(ys.max(1)).astype(int).clip(1, size) - y0; n = np.maximum(nx, 0) * np.maximum(ny, 0); i = np.repeat(np.arange(len(t)), n); o = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n); px, py = x0[i] + o % nx[i], y0[i] + o // nx[i]
    cx, cy = px + .5, py + .5; A = xs[i], ys[i]; de = ar[k][i]; b1 = ((cx - A[0][:, 0]) * (A[1][:, 2] - A[1][:, 0]) - (A[0][:, 2] - A[0][:, 0]) * (cy - A[1][:, 0])) / de; b2 = ((A[0][:, 1] - A[0][:, 0]) * (cy - A[1][:, 0]) - (cx - A[0][:, 0]) * (A[1][:, 1] - A[1][:, 0])) / de; ok = (b1 >= 0) & (b2 >= 0) & (b1 + b2 <= 1); i, px, py, b1, b2 = i[ok], px[ok], py[ok], b1[ok], b2[ok]; b0 = 1 - b1 - b2
    dep = b0 * w[t[i, 0]] + b1 * w[t[i, 1]] + b2 * w[t[i, 2]]; q = py * size + px; o = np.lexsort((dep, q)); f = o[np.r_[True, q[o][1:] != q[o][:-1]]]; i, q, B3 = i[f], q[f], np.stack([b0[f], b1[f], b2[f]], 1); tt = t[i]; uv = (B3[..., None] * U[tt]).sum(1); nn = (B3[..., None] * N[tt]).sum(1); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; m = C[1][k[i]]; col = np.zeros((len(i), 3))
    for g in np.unique(m): h = m == g; I = C[0][g]; col[h] = I[(uv[h, 1] % 1 * I.shape[0]).astype(int).clip(0, I.shape[0] - 1), (uv[h, 0] % 1 * I.shape[1]).astype(int).clip(0, I.shape[1] - 1)]
    lit = .55 + .45 * (nn @ -(D + [-.4, -.7, 0]) / 1.3).clip(0, 1); im = np.full((size * size, 3), np.array([96., 130, 190])); im[q] = col * lit[:, None]; mk = np.zeros(size * size, bool); mk[q] = True; pt = np.full(size * size, -1); pt[q] = part[k[i]]; return im.reshape(size, size, 3), mk.reshape(size, size), pt.reshape(size, size)
names = []
def scene(f, L):
    d, B = load(f); M = next(m for m in d['meshes'] if (m['name'].endswith(f'_LOD{L}') if L else m is d['meshes'][0])); R = {}; mats = {p['material']: tex(d, B, p['material']) for p in M['primitives']}
    for n, (c, s) in T.items():
        Q = posed(d, B, M, pose(d, B, c, s)); off = np.cumsum([0] + [len(q[0]) for q in Q]); R[n] = [np.concatenate([q[0] for q in Q]), np.concatenate([q[1] for q in Q]), np.concatenate([q[2] for q in Q]), (mats, np.concatenate([np.full(len(q[3]), q[4]) for q in Q])), np.concatenate([q[3] + o for q, o in zip(Q, off)])]
    if a.parts:
        import shell; from scipy.spatial import cKDTree; tr = cKDTree(shell.CEN); Q = posed(d, B, M, None); X = np.concatenate([q[0][q[3]].mean(1) for q in Q]); pn = np.array([re.sub(r'\.f\d\d', '', x) for x in shell.PN[tr.query(X)[1]]]); ids = []
        for x in pn:
            x = re.sub(r'\.[LR]$', '', x)
            if x not in names: names.append(x)
            ids.append(names.index(x))
        pt = np.array(ids)
    else: pt = np.zeros(sum(len(q[3]) for q in Q), int)
    return R, pt, sum(len(q[3]) for q in Q)
def pics(sc):
    R, pt, n = sc; out = []
    for q in T:
        X, N, U, C, F = R[q]; size = int(1.25 * PX * a.ss * (1.3 if q in ('dead', 'death', 'run', 'attack', 'cast') else 1)); size -= size % a.ss; cen = CEN.setdefault(q, (X.min(0) + X.max(0)) / 2)
        for az, el in VIEWS: out.append(draw(X, N, U, C, F, pt, az, el, size, cen))
    return out
CEN = {}; l0 = pics(scene(a.ref, 0)); base = {}
def down(x): s = a.ss; h = x.shape[0] // s; return x.reshape(h, s, h, s, -1).mean((1, 3))
def cmp(A, B): return np.mean([(x[1] & y[1]).sum() / (x[1] | y[1]).sum() for x, y in zip(A, B)]), np.mean([np.abs(down(x[0]) - down(y[0])).mean(2)[down((x[1] | y[1]).astype(float))[..., 0] > .5].mean() for x, y in zip(A, B)])
for f in [a.ref, *a.new]:
    sc = scene(f, a.level); up = pics(scene(f, a.level - 1)) if a.level > 1 else l0; me = pics(sc); i0, c0 = cmp(l0, me); i1, c1 = cmp(up, me); s = ''
    if f == a.ref: old = me
    else: s = ' | old: IoU %.4f colour %.2f' % cmp(old, me)
    print(f"{'/'.join(Path(f).parts[-2:]):34s} L{a.level} {sc[2]:5d} | LOD0: IoU {i0:.4f} colour {c0:.2f} | level above: IoU {i1:.4f} colour {c1:.2f}{s}", flush=True)
    if a.parts:
        lost, new = collections.Counter(), collections.Counter(); un = PX * a.ss / DIAM; k = (100 / un) ** 2 / len(me)
        for x, y in zip(l0, me): lost.update(x[2][x[1] & ~y[1]].tolist()); new.update(y[2][y[1] & ~x[1]].tolist())
        print('   cm2 per picture lost/extra:', ', '.join(f'{names[i]} {lost[i] * k:.1f}/{new[i] * k:.1f}' for i in sorted(set(lost) | set(new), key=lambda i: -lost[i] - new[i])[:26]))
    if a.png: r = [Image.fromarray(np.hstack([down(y[0]) for y in me[j * 6:j * 6 + 6]]).clip(0, 255).astype('u1')) for j in (0, 1, 3, 4)]; h = sum(x.height for x in r); O = Image.new('RGB', (max(x.width for x in r), h)); y = 0; [(O.paste(x, (0, y)), y := y + x.height) for x in r]; O.save(a.png + '_' + Path(f).parent.name + '.png')
