#!/usr/bin/env python3
"""Banner against body by real intersection, at every key of every clip (LOD0): the edges of the banners' back sheet
against the body's triangles (Moller-Trumbore on segments; triangles prefiltered to the banners' box). An edge that
crosses a triangle is cloth passing through the body or the cape (the heightfield in banner_check.py cannot tell a
banner under a flared cape edge from one through it). Reports per clip the keys with crossings, the most crossing
edges at one key, the body joints of the crossed triangles. Usage: banner_cross.py <glb> [--json out] [--offset metres]"""
import json
import sys
from collections import Counter
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

g = Glb(Path(sys.argv[1]))
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
jn = [names[j] for j in m.joints]
body_p, ban_p = m.primitives[0], m.primitives[1]
dom = np.array([jn[body_p['joints'][v][np.argmax(body_p['weights'][v])]] for v in range(len(body_p['positions']))])
tri_b = body_p['triangles']
tri_n = ban_p['triangles']
per_banner = len(tri_n) // 2                             # two banners of equal size, each [back sheet, front sheet]
sheet = per_banner // 2
back = np.concatenate([tri_n[:sheet], tri_n[per_banner:per_banner + sheet]])
E = np.unique(np.sort(np.concatenate([back[:, [0, 1]], back[:, [1, 2]], back[:, [2, 0]]]), axis=1), axis=0)


def crossings(P0, P1, A, B, C):
    """(segments, triangles) boolean: segment P0-P1 crosses triangle ABC (strictly inside both)."""
    e1, e2 = B - A, C - A
    d = P1 - P0
    h = np.cross(d[:, None, :], e2[None])
    a = np.einsum('tk,stk->st', e1, h)
    ok = np.abs(a) > 1e-12
    f = np.where(ok, 1.0 / np.where(ok, a, 1.0), 0.0)
    s = P0[:, None, :] - A[None]
    u = f * np.einsum('stk,stk->st', s, h)
    q = np.cross(s, e1[None])
    v = f * np.einsum('sk,stk->st', d, q)
    t = f * np.einsum('tk,stk->st', e2, q)
    return ok & (u > 1e-4) & (v > 1e-4) & (u + v < 1 - 1e-4) & (t > 1e-4) & (t < 1 - 1e-4)


OFFSET = float(sys.argv[sys.argv.index('--offset') + 1]) if '--offset' in sys.argv else 0.0   # self-test: move the
# banners forward (glTF +z) by this much; a forward shift into the body must report crossings
out = {}
fails = 0
for clip in m.clips:
    keys_with = 0
    most = 0
    joints = Counter()
    worst_t = None
    for tt in m.clip_times(clip):
        posed = m.skinned_positions(m.world(m.sample(clip, tt)))
        bp, npos = posed[0][0], posed[1][0] + np.array([0.0, 0.0, OFFSET])
        lo, hi = npos.min(0) - 0.02, npos.max(0) + 0.02
        A, B, C = bp[tri_b[:, 0]], bp[tri_b[:, 1]], bp[tri_b[:, 2]]
        tmin = np.minimum(np.minimum(A, B), C)
        tmax = np.maximum(np.maximum(A, B), C)
        cand = np.where(np.all(tmax >= lo, 1) & np.all(tmin <= hi, 1))[0]
        if not len(cand):
            continue
        P0, P1 = npos[E[:, 0]], npos[E[:, 1]]
        hit_edges = 0
        for c0 in range(0, len(cand), 512):
            cc = cand[c0:c0 + 512]
            X = crossings(P0, P1, A[cc], B[cc], C[cc])
            if X.any():
                hit_edges += int(X.any(1).sum())
                for ti in cc[np.where(X.any(0))[0]]:
                    joints[dom[tri_b[ti, 0]]] += 1
        if hit_edges:
            keys_with += 1
            if hit_edges > most:
                most, worst_t = hit_edges, tt
    ok = keys_with == 0
    fails += not ok
    out[clip] = {'keys_with_crossings': keys_with, 'keys': len(m.clip_times(clip)), 'most_edges': most,
                 'at_s': worst_t, 'body_joints': joints.most_common(4), 'ok': ok}
    print(f"{clip:9s} keys with crossings {keys_with:3d}/{len(m.clip_times(clip)):3d}  most edges {most:4d} at {worst_t}"
          f"  {joints.most_common(3)}  {'ok' if ok else 'FAIL'}")
print('BANNER CROSS', 'PASS' if not fails else f'{fails} clips with crossings')
if '--json' in sys.argv:
    json.dump(out, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1, default=str)
