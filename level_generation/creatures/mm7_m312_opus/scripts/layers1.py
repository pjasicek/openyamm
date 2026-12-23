"""layers1.py <lods.glb>: LOD1. The shared builder reduces skirt, lining, apron and waistband apart from each other in the rest pose; the hem took the lining's normals (dark blotches) and the layers drift apart in motion.
Here skirt with lining, apron, waistband and pocket are LOD0's own triangles; those that no clip ever shows (dash.seen) are left out. After mm7_m274_opus/scripts/layers1.py."""
import sys; from pathlib import Path; f = Path(sys.argv[1]); sys.argv = ['dash.py', str(f)]; sys.path.insert(0, str(Path(__file__).parent)); from dash import *
sys.path.insert(0, str(P.parent / 'lod_repair_claude/scripts')); import build_lods as BL
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
WHOLE = ('Skirt', 'SkirtIn', 'Apron', 'ApronIn', 'Band', 'Pocket'); b = bytearray(B); m0 = next(x for x in d['meshes'] if x['name'] == 'M312'); m1 = next(x for x in d['meshes'] if x['name'] == 'M312_LOD1'); L0, L1 = mesh('LOD0'), mesh('LOD1'); o0 = o1 = 0
for p0, p1 in zip(m0['primitives'], m1['primitives']):
    assert p0['material'] == p1['material']; F0, F1 = (acc(p['indices']).reshape(-1, 3).astype(int) for p in (p0, p1)); lab0, lab1 = L0[4][o0:o0 + len(F0)], L1[4][o1:o1 + len(F1)].copy(); o0 += len(F0); o1 += len(F1)
    if np.isin(lab0, WHOLE).any(): break
A0, A1 = ({s: acc(i) for s, i in p['attributes'].items()} for p in (p0, p1))
for s in A1:
    if s not in A0: A0[s] = np.zeros((len(A0['POSITION']), 4), A1[s].dtype)
    if A0[s].dtype != A1[s].dtype: assert s.startswith('WEIGHTS') and A1[s].dtype.kind == 'f'; A0[s] = (A0[s] / {'uint8': 255, 'uint16': 65535}[str(A0[s].dtype)]).astype(A1[s].dtype)
w = np.unique(np.round(A1['POSITION'], 6), axis=0, return_inverse=True)[1].ravel()[F1]; n = w.max() + 1; cp = connected_components(coo_matrix((np.ones(w.size), (w.ravel(), np.roll(w, 1, 1).ravel())), shape=(n, n)), directed=False)[1][w[:, 0]]
gone = np.zeros(len(F1), bool)
for q in np.unique(cp):
    m = cp == q; share = np.isin(lab1[m], WHOLE).mean()
    if share > 0: print('piece', int(m.sum()), 'triangles, share of the replaced cloth', round(float(share), 2), dict(zip(*np.unique(lab1[m], return_counts=True))))
    gone |= m & (share > .5)
PART = [(A1, F1[~gone], False), *((A0, F0[lab0 == n], True) for n in WHOLE)]
def join(keep):
    out = {s: [] for s in A1}; tri = []; o = 0
    for (A, F, _), k in zip(PART, keep): u, v = np.unique(F[k], return_inverse=True); [out[s].append(A[s][u]) for s in out]; tri.append(v.reshape(-1, 3) + o); o += len(u)
    return {s: np.concatenate(out[s]) for s in out}, np.concatenate(tri)
keep = [np.ones(len(x[1]), bool) for x in PART]; A, F = join(keep); wt = np.hstack([A[s].astype(float) for s in sorted(A) if s.startswith('WEI')]); wt /= wt.sum(1, keepdims=True); jt = np.hstack([A[s].astype(int) for s in sorted(A) if s.startswith('JOI')]); n = seen((A['POSITION'], F.astype(np.int32).copy(), jt, wt, None)); o = 0
for i, x in enumerate(PART):
    m = n[o:o + len(x[1])]; o += len(m)
    if x[2]: keep[i] = m > 0
    print(('others', *WHOLE)[i], int(keep[i].sum()), 'of', len(m), end=', ')
A, F = join(keep)
def store(x, i, tgt):
    q = d['accessors'][i]; x = np.ascontiguousarray(x)
    while len(b) % 4: b.append(0)
    d['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=x.nbytes, target=tgt)); b.extend(x.tobytes()); a = dict(bufferView=len(d['bufferViews']) - 1, componentType=q['componentType'], count=len(x), type=q['type'], **({'normalized': True} if q.get('normalized') else {}))
    if q['type'] == 'VEC3': a.update(min=x.min(0).tolist(), max=x.max(0).tolist())
    d['accessors'].append(a); return len(d['accessors']) - 1
new = {s: store(A[s], p1['attributes'][s], 34962) for s in A}; assert len(A['POSITION']) < 65536; p1['indices'] = store(F.reshape(-1, 1).astype({5123: '<u2', 5125: '<u4'}[d['accessors'][p1['indices']]['componentType']]), p1['indices'], 34963); p1['attributes'] = new
ex = m0['extras']; si = ex['openyamm_shadow_lods'][1]; sh = BL.merge_body_shadow(d, b, m1); sh['name'] = d['meshes'][si]['name']; ext = d['meshes'][si]['primitives'][0].get('extensions')      # the shadow follows the new cloth
if ext: sh['primitives'][0]['extensions'] = ext
BL.tuck_shadow(d, b, sh, m0, 1); d['meshes'][si] = sh; b = bytearray(BL.compact(d, b)); d['buffers'][0]['byteLength'] = len(b)
while len(b) % 4: b.append(0)
s = json.dumps(d, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4); t = f.with_suffix('.tmp'); t.write_bytes(struct.pack('<III', 0x46546c67, 2, 28 + len(s) + len(b)) + struct.pack('<II', len(s), 0x4e4f534a) + s + struct.pack('<II', len(b), 0x4e4942) + bytes(b)); t.rename(f)
print('\nLOD1', len(L1[1]), '->', len(L1[1]) - len(F1) + len(F), 'triangles')
