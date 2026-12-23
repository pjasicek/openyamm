#!/usr/bin/env python3
"""write_lod.py <base.glb> <out.glb> <mesh> [--set L=<npz>:<target> ...] [--shadow L=<npz>:<target>|self ...] [--weld <degrees>]
Puts triangle lists of qem.py (corners are vertices of LOD0) into a GLB as LOD0 or a far level that shares LOD0's textures; levels not named stay byte for byte. --shadow makes a shadow mesh anew:
from such a list, or 'self' = from the level's new colour mesh; tucked inside LOD0's surface as splice_lods.py does. --weld joins LOD0 vertices that differ only in the normal by less than so many degrees
(test of the vertex count), --weld1 the same for LOD1.
--own1: the list for LOD1 and all lists for shadows were made from the base file's own LOD1, not from LOD0 (the base must still have the LOD1 they were made from). Unused data is dropped."""
import argparse, copy, sys; from pathlib import Path; import numpy as np
R = Path("/home/pjasicek/github/OpenYAMM"); sys.path[:0] = [str(R / 'tools'), str(R / 'level_generation/creatures/lod_repair_claude/scripts')]
from build_actor_lods import read_glb, write_glb, accessor_bytes, append_accessor, merge_shadow; import splice_lods as sp
ap = argparse.ArgumentParser(); ap.add_argument('base'); ap.add_argument('out'); ap.add_argument('mesh'); ap.add_argument('--set', nargs='*', default=[]); ap.add_argument('--shadow', nargs='*', default=[]); ap.add_argument('--weld', type=float, default=0); ap.add_argument('--weld1', type=float, default=0); ap.add_argument('--own1', action='store_true'); ap.add_argument('--merge-shadows', action='store_true', help='opaque models only: shadow vertices that differ in UV or normal alone become one; the shadow shader reads position and weights'); a = ap.parse_args()
d, B = read_glb(Path(a.base)); B = bytearray(B); W = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4); T = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; M = {m['name']: m for m in d['meshes']}; L0 = copy.deepcopy(M[a.mesh])
def arr(i): q = d['accessors'][i]; return np.frombuffer(accessor_bytes(d, B, i), T[q['componentType']]).reshape(q['count'], W[q['type']])
def add(x, like):
    q = {k: v for k, v in like.items() if k in ('type', 'normalized', 'componentType')}; q['count'] = len(x)
    if 'min' in like and q['type'] == 'VEC3': q.update(min=x.min(0).tolist(), max=x.max(0).tolist())
    return append_accessor(d, B, q, x.tobytes())
L1 = copy.deepcopy(M[a.mesh + '_LOD1'])
def subset(lists, weld=0, src=None):
    out = []
    for k, p in enumerate((src or L0)['primitives']):
        F = arr(p['indices']).reshape(-1, 3).astype(int) if lists is None else lists[lists[:, 0] == k][:, 1:4]; A = {s: arr(i) for s, i in p['attributes'].items()}; n = len(A['POSITION']); to = np.arange(n)
        if weld:
            N = A['NORMAL'].astype(float); g = np.unique(np.hstack([A[s].astype(float).round(6) for s in A if s != 'NORMAL']), axis=0, return_inverse=True)[1].ravel(); o = np.argsort(g, kind='stable'); c = np.cos(np.radians(weld)); new = N.copy()
            for q in np.split(o, np.flatnonzero(np.diff(g[o])) + 1):
                left = list(q)
                while left: h = [x for x in left if N[x] @ N[left[0]] >= c]; m = N[h].sum(0); new[h[0]] = m / np.linalg.norm(m); to[h] = h[0]; left = [x for x in left if x not in h]
            A['NORMAL'] = new.astype('<f4'); F = to[F]
        u, i = np.unique(F, return_inverse=True); like = d['accessors']; q = copy.deepcopy(p); q['attributes'] = {s: add(np.ascontiguousarray(A[s][u]), like[p['attributes'][s]]) for s in A}; q['indices'] = append_accessor(d, B, dict(componentType=5125, type='SCALAR', count=F.size), i.reshape(-1).astype('<u4').tobytes()); out.append(q)
    return out
def lists(x): f, t = x.rsplit(':', 1); return np.load(f)[f'tris_{t}']
name = lambda L: a.mesh + (f'_LOD{L}' if L else ''); tri = lambda m: sum(d['accessors'][p['indices']]['count'] // 3 for p in m['primitives']); ver = lambda m: sum(d['accessors'][p['attributes']['POSITION']]['count'] for p in m['primitives'])
def replace(L, prims, m):
    drop = set().union(*(p['attributes'] for p in prims)) - set().union(*(p['attributes'] for p in m['primitives']))
    m['primitives'] = prims; return drop
if a.weld and not any(x.startswith('0=') for x in a.set): M[name(0)]['primitives'] = subset(None, a.weld)
for x in a.set: L, s = x.split('=', 1); L = int(L); print('LOD', L, 'other attributes than before:', replace(L, subset(lists(s), a.weld if L == 0 else a.weld1, L1 if a.own1 and L == 1 else None), M[name(L)]) or 'none')
for x in a.shadow:
    L, s = x.split('=', 1); L = int(L); src = dict(name=name(L), primitives=copy.deepcopy(M[name(L)]['primitives']) if s == 'self' else subset(lists(s), 0, L1 if a.own1 else None)); s = merge_shadow(d, B, src); sp.tuck_shadow(d, B, s, L0, max(L, 1)); old = M[name(L) + '_Shadow'] if name(L) + '_Shadow' in M else None
    if old is None: print('no own shadow mesh for LOD', L); continue
    keep = set(old['primitives'][0]['attributes']); s['primitives'][0]['attributes'] = {k: v for k, v in s['primitives'][0]['attributes'].items() if k in keep}; old['primitives'] = s['primitives']
if a.merge_shadows:
    assert all(m.get('alphaMode', 'OPAQUE') == 'OPAQUE' for m in d['materials']), 'a cut-out shadow needs its UVs'
    for m in d['meshes']:
        if not m['name'].endswith('_Shadow'): continue
        for p in m['primitives']:
            A = {s: arr(i) for s, i in p['attributes'].items()}; F = arr(p['indices']).ravel().astype(int); K = np.hstack([A[s].astype(float) for s in A if s not in ('NORMAL', 'TEXCOORD_0')]); u, first, to = np.unique(K, axis=0, return_index=True, return_inverse=True); to = to.ravel(); N = np.zeros((len(u), 3)); np.add.at(N, to, A['NORMAL'].astype(float)); l = np.linalg.norm(N, axis=1); N = np.where(l[:, None] > .05, N / np.maximum(l, 1e-9)[:, None], A['NORMAL'][first]).astype('<f4')
            like = dict(p['attributes']); p['attributes'] = {s: add(np.ascontiguousarray(N if s == 'NORMAL' else A[s][first]), d['accessors'][like[s]]) for s in like}; p['indices'] = append_accessor(d, B, dict(componentType=5125, type='SCALAR', count=F.size), to[F].astype('<u4').tobytes())
B = sp.compact(d, B); d['buffers'][0]['byteLength'] = len(B); Path(a.out).parent.mkdir(parents=True, exist_ok=True); write_glb(Path(a.out), d, B)
for m in d['meshes']: print(f"{m['name']:22s} {tri(m):6d} triangles {ver(m):6d} vertices")
