#!/usr/bin/env python3
"""Escaping LOD0 faces of a reduction_uv_audit JSON mapped onto the reduced npz groups and onto source faces.
    escapes.py <audit.json> <part> <tag> [--lock out.npy] [--radius r]
--lock writes the source faces to keep exactly next round: every source face with a vertex inside an escaping face's
footprint (distance to the escaping triangle below r, default 1.5 cm), merged with an existing lock file."""
import argparse
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument('audit'); ap.add_argument('part'); ap.add_argument('tag')
ap.add_argument('--lock'); ap.add_argument('--radius', type=float, default=0.005)
ap.add_argument('--min_colour', type=float, default=8.0)
a = ap.parse_args()


def point_triangle_distance(P, t):
    """Distance from points P (n, 3) to triangle t (3, 3) (Ericson's closest point, vectorised)."""
    a_, b_, c_ = t
    ab, ac = b_ - a_, c_ - a_
    ap_ = P - a_
    n = np.cross(ab, ac)
    nn = max(float(n @ n), 1e-20)
    # barycentric of the projection
    v = np.einsum('ij,j->i', np.cross(ap_, ac), -n) / nn * -1
    w = np.einsum('ij,j->i', np.cross(ab, ap_), n) / nn
    u = 1 - v - w
    inside = (u >= 0) & (v >= 0) & (w >= 0)
    proj = np.abs(ap_ @ n) / np.sqrt(nn)

    def seg(p, q):
        pq = q - p
        s = np.clip(((P - p) @ pq) / max(float(pq @ pq), 1e-20), 0, 1)
        return np.linalg.norm(P - (p + s[:, None] * pq), axis=1)
    edge = np.minimum(np.minimum(seg(a_, b_), seg(b_, c_)), seg(c_, a_))
    return np.where(inside, proj, edge)
j = json.load(open(a.audit))


node = next(iter(j['nodes'].values()))
esc = node[0][0]['faces_list']        # LOD0, primitive 0
d = np.load(HERE / f'work/{a.part}_{a.tag}.npz')
groups = json.loads(str(d['groups']))
gid = d['group']
idx = np.array([e['face'] for e in esc if e.get('colour_err', 99) >= a.min_colour], int)
print('LOD0 escaping', len(esc), 'used', len(idx), 'per group',
      {groups[k].get('name', k): int((gid[idx] == k).sum()) for k in range(len(groups))})
if a.lock:
    src = np.load(HERE / f'work/{a.part}.npz')
    V, F = src['verts'], src['faces']
    tri = d['verts'][d['faces'][idx]]
    hit = np.zeros(len(F), bool)
    pts = V[F].mean(1)
    for t in tri:
        hit |= point_triangle_distance(pts, t) < a.radius
    lock = Path(a.lock)
    old = np.load(lock) if lock.exists() else np.zeros(0, int)
    new = np.union1d(old, np.where(hit)[0])
    np.save(lock, new)
    print('LOCK', lock, len(old), '->', len(new), 'source faces')
