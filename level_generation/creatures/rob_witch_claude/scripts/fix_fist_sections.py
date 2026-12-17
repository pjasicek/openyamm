#!/usr/bin/env python3
"""Cross-sections of the wand fist (fix lane rob_fix_anim, 2026-12-12): the posed hand skin and the wand cut by planes
perpendicular to the wand axis through each finger's middle joint (index, middle, ring, little), drawn in the plane
(x = palmar normal n, y = towards the wrist), coloured by the dominant bone as fix_digit_probe.py does. Shows whether
each finger closes round the shaft or the shaft sits outside its curl.

    fix_fist_sections.py <body glb> <prop glb> <node> <hand prefix> <out png> [clip:t]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

body, prop, node, pre, outp = sys.argv[1:6]
clip, t = (sys.argv[6].split(':')[0], float(sys.argv[6].split(':')[1])) if len(sys.argv) > 6 else ('Standing', 0.0)
g = Glb(Path(body)); m = Model(g)
names = [n.get('name') or '' for n in g.json['nodes']]; ni = {n: i for i, n in enumerate(names)}
jn = np.array([names[j] for j in m.joints])
LAB = {pre + 'Hand': 1, pre + 'Thumb1': 2, pre + 'Thumb2': 3, pre + 'Thumb3': 4, pre + 'Forearm': 9}
for f, lab in (('Index', 5), ('Middle', 6), ('Ring', 7), ('Pinky', 8)):
    for k in (1, 2, 3):
        LAB[pre + f'{f}{k}'] = lab
COL = {1: (205, 190, 180), 2: (230, 60, 60), 3: (200, 30, 90), 4: (255, 120, 160), 5: (240, 150, 40),
       6: (240, 225, 60), 7: (90, 200, 90), 8: (80, 140, 240), 9: (120, 100, 90), 10: (230, 190, 40)}
W = m.world(m.sample(clip, t)); pal = W[m.joints] @ m.inverse_binds
segs_src = []
body_tris = []  # every skinned triangle within 25 cm of the hand joint: the inside fill (winding number)
for p in m.primitives:
    if not p['skinned']:
        continue
    hp = np.c_[p['positions'], np.ones(len(p['positions']))]
    X = np.einsum('vk,vkij,vj->vi', p['weights'], pal[p['joints']], hp)[:, :3]
    dom = jn[p['joints'][np.arange(len(X)), p['weights'].argmax(1)]]
    lab = np.array([LAB.get(d, -1) for d in dom])
    T = p['triangles']; keep = (lab[T] >= 1).all(1)
    segs_src.append((X, T[keep], lab[T[keep][:, 0]]))
    near_hand = (np.linalg.norm(X[T].mean(1) - W[ni[pre + 'Hand']][:3, 3], axis=1) < 0.25)
    body_tris.append(X[T[near_hand]])
pm = Model(Glb(Path(prop))); Wp = pm.world({})
for pr in pm.primitives:
    V = (np.c_[pr['positions'], np.ones(len(pr['positions']))] @ Wp[pr['node']].T)
    Q = (V @ W[ni[node]].T)[:, :3]
    segs_src.append((Q, pr['triangles'], np.full(len(pr['triangles']), 10)))


def unit(v): return v / np.linalg.norm(v)


Qall = segs_src[-1][0]
c0 = Qall.mean(0); u = np.linalg.eigh(np.cov((Qall - c0).T))[1][:, -1]
wrist = W[ni[pre + 'Hand']][:3, 3]
roots = {f: W[ni[pre + f + '1']][:3, 3] for f in ('Index', 'Middle', 'Ring', 'Pinky')}
kn = np.mean(list(roots.values()), 0); h = unit(kn - wrist)
a = roots['Index'] - roots['Pinky']; a = unit(a - h * (a @ h))
n = unit(np.cross(a, h))
if (c0 - kn) @ n < 0 and abs((c0 - kn) @ u) < 0.2:
    n = -n
# in-plane basis: e1 = n projected off u, e2 = towards the wrist projected
e1 = unit(n - u * (n @ u)); e2 = unit(np.cross(u, e1))
if e2 @ (-h) < 0:
    e2 = -e2
S = 360; span = 0.09
BT = np.concatenate(body_tris)
panels = []
for f in ('Index', 'Middle', 'Ring', 'Pinky'):
    o = W[ni[pre + f + '2']][:3, 3]
    d0 = (o - c0) @ u
    im = Image.new('RGB', (S, S), (50, 50, 50)); dr = ImageDraw.Draw(im)
    centre = c0 + u * d0 + e1 * ((kn - c0) @ e1) * 0.3

    def P2(x):
        r = x - centre
        return (S / 2 + (r @ e1) / span * S, S / 2 - (r @ e2) / span * S)
    # inside the skin (generalized winding number > 0.5): filled dark brown, so the wand over meat shows
    G = 90
    gx, gy = np.meshgrid((np.arange(G) + 0.5) / G - 0.5, 0.5 - (np.arange(G) + 0.5) / G)
    pts = centre + np.outer(gx.ravel() * span, e1) + np.outer(gy.ravel() * span, e2)
    wn = np.zeros(len(pts))
    for k0 in range(0, len(BT), 400):
        A_, B_, C_ = (BT[k0:k0 + 400, i][None] - pts[:, None] for i in range(3))
        la, lb, lc = (np.linalg.norm(v, axis=2) for v in (A_, B_, C_))
        num = np.einsum('pti,pti->pt', A_, np.cross(B_, C_))
        den = la * lb * lc + np.einsum('pti,pti->pt', A_, B_) * lc + np.einsum('pti,pti->pt', B_, C_) * la + \
            np.einsum('pti,pti->pt', C_, A_) * lb
        wn += (2 * np.arctan2(num, den)).sum(1)
    inside = (np.abs(wn) / (4 * np.pi) > 0.5).reshape(G, G)
    cell = S / G
    for yy, xx in zip(*np.nonzero(inside)):
        dr.rectangle([xx * cell, yy * cell, (xx + 1) * cell, (yy + 1) * cell], fill=(95, 75, 65))
    for X, T, lab in segs_src:
        s = (X - c0) @ u - d0
        sa, sb, sc = s[T[:, 0]], s[T[:, 1]], s[T[:, 2]]
        cut = (np.minimum(np.minimum(sa, sb), sc) < 0) & (np.maximum(np.maximum(sa, sb), sc) > 0)
        for tri, lb in zip(T[cut], lab[cut]):
            pts = []
            for i, j in ((0, 1), (1, 2), (2, 0)):
                si, sj = s[tri[i]], s[tri[j]]
                if (si < 0) != (sj < 0):
                    w = si / (si - sj); pts.append(X[tri[i]] + w * (X[tri[j]] - X[tri[i]]))
            if len(pts) == 2:
                dr.line([P2(pts[0]), P2(pts[1])], fill=COL[int(lb)], width=3)
    for k, col in ((1, (255, 255, 255)), (2, (255, 255, 255)), (3, (255, 255, 255))):
        p = W[ni[pre + f + str(k)]][:3, 3]; x, y = P2(p); dr.ellipse([x - 3, y - 3, x + 3, y + 3], outline=col)
    dr.text((6, 6), f'{clip} {t:.2f}s cut through {f}2 (x palmar, y wrist up)', fill=(255, 255, 255))
    dr.line([(S - 70, S - 12), (S - 70 + S * 0.01 / span, S - 12)], fill=(255, 255, 255), width=2)
    dr.text((S - 70, S - 28), '1 cm', fill=(255, 255, 255))
    panels.append(im)
sheet = Image.new('RGB', (S * 4, S), (30, 30, 30))
for i, im in enumerate(panels):
    sheet.paste(im, (i * S, 0))
sheet.save(outp)
print('SECTIONS', outp)
