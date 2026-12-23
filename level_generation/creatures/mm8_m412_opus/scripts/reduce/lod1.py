"""lod1.py <base.glb> <out.glb> <body npz:target> <head npz:target> [shadow0 npz:target shadow1 npz:target]: LOD1 with the body collapsed from LOD0 (sharper folds and cuffs) and the head too, with a list named h0*.npz, or from the installed LOD1
(whose collapse left a scarf-coloured spot on the left cheek); optional shadow shapes for LOD0 and LOD1 from lists of the installed LOD1. The lists come from qem.py, each run with the other material dropped. Everything not named stays byte for byte."""
import copy, sys; from pathlib import Path; import numpy as np
R = Path(__file__).resolve().parents[5]; sys.path[:0] = [str(R / 'tools'), str(R / 'level_generation/creatures/lod_repair_claude/scripts')]
from build_actor_lods import read_glb, write_glb, accessor_bytes, append_accessor, merge_shadow; import splice_lods as sp
src, out, body, head, *sh = sys.argv[1:]; FROM0 = 'h0' in Path(head).name; d, B = read_glb(Path(src)); B = bytearray(B); W = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4); T = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; M = {m['name']: m for m in d['meshes']}; L0, L1 = copy.deepcopy(M['Pirate']), copy.deepcopy(M['Pirate_LOD1'])
def arr(i): q = d['accessors'][i]; return np.frombuffer(accessor_bytes(d, B, i), T[q['componentType']]).reshape(q['count'], W[q['type']])
def add(x, like):
    q = {k: v for k, v in like.items() if k in ('type', 'normalized', 'componentType')}; q['count'] = len(x)
    if 'min' in like and q['type'] == 'VEC3': q.update(min=x.min(0).tolist(), max=x.max(0).tolist())
    return append_accessor(d, B, q, np.ascontiguousarray(x).tobytes())
def lists(x): f, t = x.rsplit(':', 1); return np.load(f)[f'tris_{t}']
def four(A):
    """At most four weights: the four largest, divided by their sum, as LOD0, LOD2 and LOD3 have them."""
    if 'JOINTS_1' not in A: return A
    J, Q = np.hstack([A['JOINTS_0'], A['JOINTS_1']]), np.hstack([A['WEIGHTS_0'], A['WEIGHTS_1']]).astype(float); k = np.argsort(-Q, axis=1, kind='stable')[:, :4]; Q = np.take_along_axis(Q, k, 1); global LOST; LOST = max(LOST, float((1 - Q.sum(1) / np.hstack([A['WEIGHTS_0'], A['WEIGHTS_1']]).astype(float).sum(1)).max())); Q /= Q.sum(1)[:, None]
    A = {s: v for s, v in A.items() if s not in ('JOINTS_1', 'WEIGHTS_1')}; assert A['WEIGHTS_0'].dtype == np.dtype('<f4'); A['JOINTS_0'] = np.where(Q > 0, np.take_along_axis(J, k, 1), 0).astype(J.dtype); A['WEIGHTS_0'] = Q.astype('<f4'); return A
LOST = 0.
def prim(p, l, k):
    A = four({s: arr(i) for s, i in p['attributes'].items()}); F = l[l[:, 0] == k][:, 1:4]; V = np.hstack([A[s].astype(float) for s in A]); u, first, to = np.unique(V, axis=0, return_index=True, return_inverse=True); F = first[to.ravel()][F]; u, i = np.unique(F, return_inverse=True); q = copy.deepcopy(p); like = {s: d['accessors'][p['attributes'][s]] for s in A}
    q['attributes'] = {s: add(A[s][u], like[s]) for s in A}; q['indices'] = append_accessor(d, B, dict(componentType=5125, type='SCALAR', count=F.size), i.reshape(-1).astype('<u4').tobytes()); return q
M['Pirate_LOD1']['primitives'] = [prim(L0['primitives'][0], lists(body), 0), prim((L0 if FROM0 else L1)['primitives'][1], lists(head), 1)]
for L, s in enumerate(sh):
    q = dict(name='Pirate' + ('_LOD1' if L else ''), primitives=[prim(p, lists(s), k) for k, p in enumerate(L1['primitives'])]); m = merge_shadow(d, B, q); sp.tuck_shadow(d, B, m, L0, 1); M[q['name'] + '_Shadow']['primitives'] = m['primitives']
B = sp.compact(d, B); d['buffers'][0]['byteLength'] = len(B); Path(out).parent.mkdir(parents=True, exist_ok=True); write_glb(Path(out), d, B); print(f'largest share of weights 5 to 8 left out {LOST:.3f}')
for m in d['meshes']: print(f"{m['name']:22s} {sum(d['accessors'][p['indices']]['count'] // 3 for p in m['primitives']):6d} triangles {sum(d['accessors'][p['attributes']['POSITION']]['count'] for p in m['primitives']):6d} vertices")
