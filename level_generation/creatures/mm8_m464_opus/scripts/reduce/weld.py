"""weld.py <in.glb> <out.glb> [--lod0 25] [--shadows]: fewer vertices, same triangles. --lod0 D: LOD0 vertices equal in everything but the normal become one when the normals differ by less than D degrees (mean normal). --shadows (opaque models
only): shadow vertices with the same place, joints and weights become one; the shadow shader reads nothing else."""
import argparse, sys; from pathlib import Path; import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); import glb as G
a = argparse.ArgumentParser(); a.add_argument('src'); a.add_argument('dst'); a.add_argument('--lod0', type=float, default=0); a.add_argument('--shadows', action='store_true'); a = a.parse_args(); g = G.Glb(a.src); vs = lambda m: sum(g.d['accessors'][p['attributes']['POSITION']]['count'] for p in m['primitives'])
def put(p, A, F): p['attributes'] = {k: g.add(v, g.d['accessors'][i]['type'], g.d['accessors'][i]['componentType'], 'min' in g.d['accessors'][i]) for (k, i), v in zip(p['attributes'].items(), A.values())}; p['indices'] = g.add(F.reshape(-1, 1), 'SCALAR', 5123)
def unit(x): return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9)
if a.lod0:
    n0 = vs(g.lod(0)); c = np.cos(np.radians(a.lod0))
    for p in g.lod(0)['primitives']:
        A = {k: g.acc(i) for k, i in p['attributes'].items()}; F = g.acc(p['indices']).ravel().astype(int); N = A['NORMAL'].astype(float); q = np.unique(np.hstack([A[k].astype(float).round(6) for k in A if k != 'NORMAL']), axis=0, return_inverse=True)[1].ravel(); o = np.argsort(q, kind='stable'); to = np.arange(len(N)); new = N.copy()
        for h in np.split(o, np.flatnonzero(np.diff(q[o])) + 1):
            left = list(h)
            while left: s = [x for x in left if N[x] @ N[left[0]] >= c]; new[s[0]] = unit(N[s].sum(0)); to[s] = s[0]; left = [x for x in left if x not in s]
        A['NORMAL'] = new; u, i = np.unique(to[F], return_inverse=True); put(p, {k: v[u] for k, v in A.items()}, i.ravel())
    print('LOD0 vertices', n0, '->', vs(g.lod(0)))
if a.shadows:
    assert all(m.get('alphaMode', 'OPAQUE') == 'OPAQUE' for m in g.d['materials']), 'a cut-out shadow needs its UVs'
    for k in range(4):
        n0 = vs(g.lod(k, True))
        for p in g.lod(k, True)['primitives']:
            A = {x: g.acc(i) for x, i in p['attributes'].items()}; F = g.acc(p['indices']).ravel().astype(int); _, first, to = np.unique(np.hstack([A[x].astype(float).round(6) for x in A if x not in ('NORMAL', 'TEXCOORD_0')]), axis=0, return_index=True, return_inverse=True); to = to.ravel(); N = np.zeros((len(first), 3)); np.add.at(N, to, A['NORMAL'].astype(float)); N = np.where(np.linalg.norm(N, axis=1)[:, None] > .05, unit(N), A['NORMAL'][first]); put(p, {x: N if x == 'NORMAL' else A[x][first] for x in A}, to[F])
        print('shadow', k, 'vertices', n0, '->', vs(g.lod(k, True)))
g.compact(); g.save(a.dst)
