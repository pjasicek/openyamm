#!/usr/bin/env python3
"""Digit probe for the wand fist (fix lane rob_fix_anim, 2026-12-12: the user's "what is the finger" close-up).
Poses the body GLB at clip:t moments with the prop GLB on its node, colours the hand skin by its dominant bone
(palm grey, thumb 1/2/3 red shades, index orange, middle yellow, ring green, little blue, forearm dark) and the prop
gold, and renders offline z-buffer views in the hand frame: palm, back, radial (index side), distal (fingertips),
plus the world front. Prints per digit: skin inside the prop's cylinder (cm), angle range round the prop axis
(0 = towards the palm centre, positive = towards the knuckles' fold) and the nearest distance to the prop.

    fix_digit_probe.py <body glb> <prop glb> <node> <hand prefix e.g. 'Bip01 L '> <out dir> <tag> clip:t [...]
Writes <out dir>/<tag>_<clip>_<t>.png, <out dir>/<tag>_sheet.png and <out dir>/<tag>.json."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

body, prop, node, pre, out, tag = sys.argv[1:7]
moments = [(a.split(':')[0], float(a.split(':')[1])) for a in sys.argv[7:]]
out = Path(out); out.mkdir(parents=True, exist_ok=True)
g = Glb(Path(body)); m = Model(g)
names = [n.get('name') or '' for n in g.json['nodes']]; ni = {n: i for i, n in enumerate(names)}
jn = np.array([names[j] for j in m.joints])
LAB = {pre + 'Hand': 1, pre + 'Thumb1': 2, pre + 'Thumb2': 3, pre + 'Thumb3': 4}
for k in (1, 2, 3):
    LAB[pre + f'Finger{k}'] = 0
for f, lab in (('Index', 5), ('Middle', 6), ('Ring', 7), ('Pinky', 8)):
    for k in (1, 2, 3):
        LAB[pre + f'{f}{k}'] = lab
LAB[pre + 'Forearm'] = 9
COL = {1: (205, 190, 180), 2: (230, 60, 60), 3: (200, 30, 90), 4: (255, 120, 160), 5: (240, 150, 40),
       6: (240, 225, 60), 7: (90, 200, 90), 8: (80, 140, 240), 9: (120, 100, 90), 10: (200, 160, 40)}
NAME = {2: 'thumb1', 3: 'thumb2', 4: 'thumb3', 5: 'index', 6: 'middle', 7: 'ring', 8: 'little', 1: 'palm'}

# skinned body: per primitive positions, joints, weights, triangles
P = []
for p in m.primitives:
    if not p['skinned']:
        continue
    dom = jn[p['joints'][np.arange(len(p['positions'])), p['weights'].argmax(1)]]
    lab = np.array([LAB.get(d, -1) for d in dom])
    P.append((np.c_[p['positions'], np.ones(len(p['positions']))], p['joints'], p['weights'], p['triangles'], lab))
pm = Model(Glb(Path(prop))); Wp = pm.world({})
PV, PT = [], []; base = 0
for pr in pm.primitives:
    V = (np.c_[pr['positions'], np.ones(len(pr['positions']))] @ Wp[pr['node']].T)
    PV.append(V); PT.append(pr['triangles'] + base); base += len(V)
PV = np.vstack(PV); PT = np.vstack(PT)


def unit(v): return v / np.linalg.norm(v)


def raster(V, T, C, S=520, span=None, ctr=None):
    lo, hi = V[:, :2].min(0), V[:, :2].max(0)
    span = span or max(hi - lo) * 1.06
    ctr = (lo + hi) / 2 if ctr is None else ctr
    px = (V[:, 0] - ctr[0]) / span * S + S / 2; py = S / 2 - (V[:, 1] - ctr[1]) / span * S; z = V[:, 2]
    zb = np.full((S, S), np.inf); img = np.full((S, S, 3), 70.0)
    t0, t1, t2 = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    nrm = np.cross(t1 - t0, t2 - t0); nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-12
    shade = 0.3 + 0.7 * np.abs(nrm @ unit(np.array([-0.3, 0.5, -0.8])))
    for i in range(len(T)):
        (ax, ay), (bx, by), (cx, cy) = [(px[j], py[j]) for j in T[i]]
        x0, x1 = int(max(min(ax, bx, cx), 0)), int(min(max(ax, bx, cx) + 1, S))
        y0, y1 = int(max(min(ay, by, cy), 0)), int(min(max(ay, by, cy) + 1, S))
        if x0 >= x1 or y0 >= y1: continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(d) < 1e-12: continue
        w0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / d
        w1 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / d
        w2 = 1 - w0 - w1
        mk = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not mk.any(): continue
        zz = w0 * z[T[i, 0]] + w1 * z[T[i, 1]] + w2 * z[T[i, 2]]
        sub = zb[y0:y1, x0:x1]; mk &= zz < sub; sub[mk] = zz[mk]
        img[y0:y1, x0:x1][mk] = np.array(C[i], float) * shade[i]
    return Image.fromarray(img.clip(0, 255).astype(np.uint8))


report = {}
tiles = []
for clip, t in moments:
    W = m.world(m.sample(clip, t)); pal = W[m.joints] @ m.inverse_binds
    Xs, Ts, Ls, base = [], [], [], 0
    for hp, J, Wt, T, lab in P:
        X = np.einsum('vk,vkij,vj->vi', Wt, pal[J], hp)[:, :3]
        keep = lab >= 1
        tk = keep[T].all(1)
        idx = -np.ones(len(X), int); idx[keep] = np.arange(keep.sum()) + base
        Xs.append(X[keep]); Ts.append(idx[T[tk]]); Ls.append(lab[keep]); base += int(keep.sum())
    X = np.vstack(Xs); T = np.vstack(Ts); L = np.concatenate(Ls)
    Q = (PV @ W[ni[node]].T)[:, :3]
    # hand frame
    wrist = W[ni[pre + 'Hand']][:3, 3]
    roots = {f: W[ni[pre + f + '1']][:3, 3] for f in ('Index', 'Middle', 'Ring', 'Pinky')}
    kn = np.mean(list(roots.values()), 0); h = unit(kn - wrist)
    a = roots['Index'] - roots['Pinky']; a = unit(a - h * (a @ h)); n = unit(np.cross(a, h))
    # prop axis near the hand: PCA of prop vertices within 6 cm of the knuckle centroid's projection
    c0 = Q.mean(0); u = np.linalg.eigh(np.cov((Q - c0).T))[1][:, -1]
    s_k = (kn - c0) @ u
    near = np.abs((Q - c0) @ u - s_k) < 0.06
    if near.sum() < 8:  # a long staff has no shaft vertices at the hand: take the 40 nearest along the axis
        near = np.zeros(len(Q), bool); near[np.argsort(np.abs((Q - c0) @ u - s_k))[:40]] = True
    cq = Q[near].mean(0)
    cq = cq + u * (s_k - (cq - c0) @ u)
    rad = np.linalg.norm((Q[near] - cq) - np.outer((Q[near] - cq) @ u, u), axis=1)
    R = float(np.median(rad))
    if (cq - kn) @ n < 0:
        n = -n  # palm side = the side the prop is on
    v = X - cq; s = v @ u; rv = v - np.outer(s, u); r = np.linalg.norm(rv, axis=1)
    ref = unit((wrist - cq) - u * ((wrist - cq) @ u))  # 0 deg: towards the wrist/palm heel
    ang = np.degrees(np.arctan2(np.cross(ref, rv) @ u, rv @ ref))
    ptree = cKDTree(Q)
    rep = {'R_cm': round(R * 100, 2)}
    span_slab = np.abs(s) < 0.06
    for lab in (1, 2, 3, 4, 5, 6, 7, 8):
        sel = (L == lab) & span_slab
        if not sel.any(): continue
        rep[NAME[lab]] = {'inside_cm': round(float(max(0, (R - r[sel]).max())) * 100, 2),
                          'n_inside': int((r[sel] < R).sum()),
                          'min_r_cm': round(float(r[sel].min()) * 100, 2),
                          'ang_deg': [round(float(np.percentile(ang[sel], 5))), round(float(np.percentile(ang[sel], 95)))],
                          'near_prop_cm': round(float(ptree.query(X[sel])[0].min()) * 100, 2)}
    report[f'{clip}:{t}'] = rep
    print(clip, t, json.dumps(rep), flush=True)
    # render: hand frame basis rows (x right, y up, z into the screen)
    allV = np.vstack([X, Q]); allT = np.vstack([T, PT + len(X)])
    C = [COL[l] for l in L[T[:, 0]]] + [COL[10]] * len(PT)
    focus = kn * 0.5 + wrist * 0.5
    vis = np.linalg.norm(allV - focus, axis=1) < 0.13
    tk = vis[allT].all(1); allT2 = allT[tk]; C2 = [C[i] for i in np.where(tk)[0]]
    views = {'palm': (a, -h, -n), 'back': (-a, -h, n), 'radial': (n, -h, -a), 'distal': (a, n, -h),
             'world_front': (np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, -1.0]))}
    row = []
    for vn, (ex, ey, ez) in views.items():
        B = np.stack([ex, ey, ez]); V = (allV - focus) @ B.T
        im = raster(V, allT2, C2, span=0.2, ctr=np.zeros(2))
        ImageDraw.Draw(im).text((6, 6), f'{clip} {t:.2f}s {vn}', fill=(255, 255, 255))
        im.save(out / f'{tag}_{clip}_{t:.2f}_{vn}.png'); row.append(im)
    tiles.append(row)
    # one digit at a time, seen along the wand from the index side (radial), with the palm and the wand
    row = []
    labT = np.r_[L[T[:, 0]], np.full(len(PT), 10)][tk]
    for name, labs in (('thumb', (2, 3, 4)), ('index', (5,)), ('middle', (6,)), ('ring', (7,)), ('little', (8,))):
        keep = np.isin(labT, labs + (1, 10))
        ex, ey, ez = n, -h, -a
        B = np.stack([ex, ey, ez]); V = (allV - focus) @ B.T
        im = raster(V, allT2[keep], [c for c, k in zip(C2, keep) if k], span=0.2, ctr=np.zeros(2))
        ImageDraw.Draw(im).text((6, 6), f'{clip} {t:.2f}s radial: {name} only (+palm, wand)', fill=(255, 255, 255))
        row.append(im)
    tiles.append(row)
S = 520
sheet = Image.new('RGB', (S * 5, S * len(tiles) + 30), (30, 30, 30))
ImageDraw.Draw(sheet).text((6, 8), f'{tag}: thumb red/crimson/pink (1/2/3), index orange, middle yellow, ring green, '
                                   f'little blue, palm grey, wand gold', fill=(255, 255, 255))
for i, row in enumerate(tiles):
    for j, im in enumerate(row):
        sheet.paste(im, (j * S, 30 + i * S))
sheet.save(out / f'{tag}_sheet.png')
(out / f'{tag}.json').write_text(json.dumps(report, indent=1))
print('SHEET', out / f'{tag}_sheet.png')
