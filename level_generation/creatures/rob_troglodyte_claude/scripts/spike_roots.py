#!/usr/bin/env python3
"""Spike roots against the skin: each spike is rigid on one joint while the skin round it blends several, so the collar
could lift off the body. Per spike and clip at 48 fps (LOD0): how deep each point of the collar's bottom ring (sunk by
spikes.json "embed" at placement) lies under the skin, by a ray from it along the spike's axis: the first body face the
ray crosses must face along it (the ray leaves the body there), and its distance is the depth; the open-mouth head has
a downward-facing inner sheet a few mm under its top, so a face against the ray directly followed by one along it
counts as the latter. A ring point without that is outside the body: its gap is its distance to the nearest face.
Prints per spike the shallowest point over all clips and its clip and time; FAIL past a 0.5 cm gap.
Usage: spike_roots.py <glb>"""
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.argv += [] if len(sys.argv) > 1 else ['export/rob_troglodyte.glb']
GLB = sys.argv[1]
sys.argv = ['spikes_gate.py', GLB, '--meshes', '0']
src = (HERE / 'spikes_gate.py').read_text()
src = src[:src.index('clips = [c for c in m.clips')]
glb_file = GLB
__file__ = str(HERE / 'spikes_gate.py')
exec(compile(src, 'spikes_gate', 'exec'))

mesh = doc['meshes'][mesh_ids[0]]
body = [load(pr) for pr in mesh['primitives'] if not is_spike(pr)]
spk = [(load(pr), mats[[mp for mp in pr['extensions']['KHR_materials_variants']['mappings']
                        if mats[mp['material']] != 'Spike_Hidden'][0]['material']])
       for pr in mesh['primitives'] if is_spike(pr)]
BP, BT, BJ, BW, off = [], [], [], [], 0
for P, T, Jn, W, _ in body:
    BP.append(P); BT.append(T + off); BJ.append(Jn); BW.append(W); off += len(P)
BP, BT, BJ, BW = map(np.concatenate, (BP, BT, BJ, BW))
rings = []
for (P, T, Jn, W, UV), tier in spk:
    lab = components(P, T)
    for c in np.unique(lab):
        comp = np.flatnonzero(lab == c)
        v = comp[UV[comp, 1] < 1e-4]
        if len(v):                                # a collar: its top ring's centre gives the axis
            v = v[np.unique(np.round(P[v], 5), axis=0, return_index=True)[1]]
            tp = comp[UV[comp, 1] > UV[comp, 1].max() - 1e-4]
            rings.append([tier, P[v], Jn[v], W[v], P[tp], Jn[tp], W[tp]])
# number the spikes head first, as spikes.json (by the root's z in Standing)
w0 = m.world(m.sample('Standing', 0.0))
pal0 = w0[m.joints] @ m.inverse_binds
rings.sort(key=lambda r: (r[0], -skin(r[1], r[2], r[3], pal0).mean(0)[2]))
tiers = [r[0][-1] for r in rings]
for i, r in enumerate(rings):
    r[0] = f'{tiers[i]}{tiers[:i + 1].count(tiers[i])}'
worst = {r[0]: (9.0, '', 0.0) for r in rings}
LIMIT = 0.005


def depth_along(O, ax, a, b, c, FN, tris, X):
    """per origin: + depth (m) under the skin, or - the gap (m) to the skin when outside. Along ax the ray must first
    cross a face that faces along it (it leaves the body there; depth = that distance); a face against it directly
    followed (within 6 mm) by one along it counts as that one (the head's inner sheet under its top). Else the point
    is outside, and the gap is its distance to the nearest body face."""
    e1, e2 = b - a, c - a
    h = np.cross(ax, e2)
    det = np.einsum('ij,ij->i', e1, h)
    ok = np.abs(det) > 1e-12
    f = np.where(ok, 1 / np.where(ok, det, 1), 0)
    out = np.zeros(len(O))
    for i, o in enumerate(O):
        s_ = o - a
        u = f * np.einsum('ij,ij->i', s_, h)
        q = np.cross(s_, e1)
        v = f * (q @ ax)
        t = f * np.einsum('ij,ij->i', e2, q)
        hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (t < 0.12)
        ks = np.flatnonzero(hit)[np.argsort(t[hit])]
        side = FN[ks] @ ax > 0
        if len(ks) and side[0]:
            out[i] = t[ks[0]]
        elif len(ks) > 1 and side[1] and t[ks[1]] - t[ks[0]] < 0.006:
            out[i] = t[ks[1]]
        else:
            out[i] = -float(np.abs(signed(o[None], X, tris)).min())
    return out


for clip in [c for c in m.clips if not os.environ.get("CLIPS") or c in os.environ["CLIPS"].split(",")]:
    dur = max(m.clip_times(clip))
    for t in np.arange(0, dur + 1e-9, 1 / 48):
        w = m.world(m.sample(clip, t))
        pal = w[m.joints] @ m.inverse_binds
        X = skin(BP, BJ, BW, pal)
        for name, P, Jn, W, tipP, tipJ, tipW in rings:
            S = skin(P, Jn, W, pal)
            tip = skin(tipP, tipJ, tipW, pal).mean(0)
            base = S.mean(0)
            ax = (tip - base) / np.linalg.norm(tip - base)
            near = np.linalg.norm(X[BT].mean(1) - base, axis=1) < 0.25
            a, b, c = X[BT[near, 0]], X[BT[near, 1]], X[BT[near, 2]]
            FN = np.cross(b - a, c - a)
            FN /= np.maximum(np.linalg.norm(FN, axis=1, keepdims=True), 1e-12)
            d = depth_along(S, ax, a, b, c, FN, BT[near], X)
            val = float(d.min())
            if val < worst[name][0]:
                worst[name] = (val, clip, t)
bad = 0
for name, (v, clip, t) in worst.items():
    bad += v < -LIMIT
    print(f'{name:4s} shallowest ring point ' + (f'{100 * v:5.2f} cm deep' if v >= 0 else f'{-100 * v:5.2f} cm OUT')
          + f' (worst {clip} {t:.3f} s){"  FAIL" if v < -LIMIT else ""}')
print('SPIKE_ROOTS', 'FAIL' if bad else 'PASS', f'(a ring point may stand at most {100 * LIMIT:.1f} cm off the skin)')
sys.exit(1 if bad else 0)
