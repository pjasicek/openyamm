"""The shared build_lods.py, but every part keeps its own triangle budget at LOD2 and LOD3: one collapse over everything eats fingers, tines, wing points, torn cloth and
embers first. Limbs are collapsed piece by piece, without the inner shells (shell.py). Called by repair_run.py with build_lods.py's arguments."""
import json, os, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import numpy as np, pymeshlab
from scipy.spatial import cKDTree
import build_lods as b
sys.path.insert(0, str(P / 'scripts')); import shell, far_parts as fp
g = np.load(P / 'work/rig.npz'); pn = np.array([str(x) for x in g['parts']])[g['part'][g['f'][:, 0]]]; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
#       part name starts with, LOD2, LOD3 triangles of the whole group (0 = left out)
BUD = [('Skull', 210, 165), ('Jaw', 100, 86), ('Arch', 32, 20), ('Teeth', 7, 5), ('Crown.band', 14, 10), ('Crown', 64, 58), ('Tine', 64, 40), ('Eye', 24, 16), ('Gem', 0, 0), ('Sinew.jaw', 12, 0),
       ('Bone.pelvis', 40, 40), ('Bone.fibula', 28, 0), ('Bone.radius', 24, 0), ('Bone.patella', 20, 16), ('Bone.humerus', 48, 32), ('Bone.ulna', 36, 24), ('Bone.tibia', 60, 52), ('Bone.femur', 92, 80), ('Hand', 260, 120), ('Sinew.neck', 40, 0), ('Sinew.hand', 0, 0), ('Sinew', 76, 0),
       ('Cuirass', 230, 120), ('Sleeve.outer', 110, 64), ('Sleeve.inner', 50, 0), ('Boot', 164, 112), ('Cuff', 92, 60), ('Sole', 60, 44), ('Neck.collar', 12, 0), ('Neck', 6, 5), ('Cloth', 90, 44), ('Bracer', 48, 32), ('Wing', 100, 56), ('Hem', 32, 0), ('Rim', 64, 30),
       ('Belt', 44, 28), ('Buckle', 36, 18), ('Disc', 16, 10), ('Plug.bracer', 0, 0), ('Plug.sleeve', 0, 0), ('Plug.neck', 40, 24), ('Plug.belt', 38, 26), ('Plug.boot', 28, 20), ('Niche', 24, 24), ('Rib', 16, 8), ('Inner', 16, 8), ('Lip', 0, 0), ('Red', 0, 0)]
CFG = json.loads(Path(os.environ['LCH_FAR']).read_text()) if os.environ.get('LCH_FAR') else {}; LOD_DIR = Path(CFG.get('dir', P / 'work/lod')); BUD = [(n, *CFG.get('bud', {}).get(n, t)) for n, *t in BUD]      # a budget file (scripts/reduce/) in place of the numbers above
grp = np.full(len(pn), -1)
for j, (k, *_) in enumerate(BUD): grp[np.char.startswith(pn, k) & (grp < 0)] = j
assert (grp >= 0).all(), set(pn[grp < 0]); tree = cKDTree((g['v'] @ C.T)[g['f']].mean(1)); BYPIECE = ('Bone', 'Hand', 'Tine', 'Arch', 'Eye', 'Bracer', 'Sleeve', 'Boot', 'Cuff', 'Sole', 'Wing'); HIDE = shell.inner()
def dec(points, faces, target, weight):
    if target >= len(faces): return faces
    used, local = np.unique(faces, return_inverse=True); F = local.reshape(-1, 3).astype(np.int32); s = pymeshlab.MeshSet(); kw = dict(v_scalar_array=b.curvature_quality(points[used], F, weight)) if weight else {}; s.add_mesh(pymeshlab.Mesh(vertex_matrix=points[used], face_matrix=F, **kw))
    s.meshing_decimation_quadric_edge_collapse(targetfacenum=int(target), qualitythr=.3, preserveboundary=False, optimalplacement=False, preservenormal=True, planarquadric=True, preservetopology=False, qualityweight=bool(weight))
    d, n = cKDTree(points[used]).query(s.current_mesh().vertex_matrix()); assert d.max() < 1e-9; return used[n][s.current_mesh().face_matrix().astype(np.int64)]
def tube(points, faces, sides):
    """A bracer: one ring at each end, picked from its own vertices (the collapse eats the open ends)."""
    u = np.unique(faces); v = points[u]; c = v.mean(0); ax = np.linalg.svd(v - c, full_matrices=False)[2][0]; s = (v - c) @ ax; e = np.cross(ax, [0, 0, 1.]); e /= np.linalg.norm(e); w = np.cross(ax, e); a = np.arctan2((v - c) @ w, (v - c) @ e); r = np.hypot((v - c) @ w, (v - c) @ e); R = []
    for sign in (1, -1): R.append([u[np.argmax(sign * s + .5 * r - .12 * np.abs((a - 2 * np.pi * i / sides + np.pi) % (2 * np.pi) - np.pi))] for i in range(sides)])
    A, B = R; j = lambda i: (i + 1) % sides; F = np.array([t for i in range(sides) for t in ((A[i], B[i], B[j(i)]), (A[i], B[j(i)], A[j(i)]))]); T = points[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); m = T.mean(1) - c; m -= (m @ ax)[:, None] * ax
    F = F if (n * m).sum() > 0 else F[:, ::-1]; print('TUBE', len(faces), '->', len(F), 'different corners', len(np.unique(F)), 'of', 2 * sides); return F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
def collapse(points, faces, target, weight=0.0):
    ratio = target / len(faces); far = ratio < .125; K = 1 if CFG.get('bud') else ratio / (.095 if far else .19); d, i = tree.query(points[faces].mean(1)); assert d.max() < 2e-4, d.max(); G, pc = np.where(HIDE[i], -1, grp[i]), pn[i]; out = []; of = lambda *n: np.unique(faces[np.isin(pc, n)])
    for j in np.unique(G[G >= 0]):
        n, *t = BUD[j]; t = t[far] * K; m = G == j
        if not t: continue
        t0 = BUD[j][1 + far]                               # laid by hand: the number is columns or sides, not triangles
        if n == 'Teeth': q, dark = fp.mouth(points, of('Teeth.up'), of('Teeth.low'), of('Skull', *(x for x in set(pc) if x.startswith('Arch'))), of('Jaw'), t0); out += [q, dark]; np.save(LOD_DIR / f'dark_{3 if far else 2}.npy', points[dark].mean(1)); np.save(LOD_DIR / f'teeth_{3 if far else 2}.npy', points[q].mean(1)); print('MOUTH', len(q), len(dark)); continue
        if n == 'Crown.band': out.append(fp.band(points, of('Crown.band'), t0)); print('BAND', len(out[-1])); continue
        if n == 'Neck': y = points[np.unique(faces[m])][:, 1]; out.append(fp.bar(points, np.unique(faces[m]), np.linspace(y.min() + .015, y.max() - .012, 3 if far else 4), t0, band=.022)); print('NECK', len(out[-1])); continue
        bars = CFG.get('bars', {}).get('3' if far else '2', {})      # {part: [sides, [heights]]}
        if n in bars: [(out.append(fp.bar(points, np.unique(faces[m & (pc == x)]), bars[n][1], bars[n][0])), print('BAR', x, len(out[-1]))) for x in np.unique(pc[m])]; continue
        if n == 'Hand' and CFG.get('fingers', {}).get('3' if far else '2'):
            for x in 'LR': q = fp.fingers(points, faces[m], pc[m], x, *CFG['fingers']['3' if far else '2']); k = m & (pc == f'Hand.carpus.{x}'); out += [q, dec(points, faces[k], max(8, round(t / 2) - len(q)), weight)]; print('FINGERS', x, len(q), '+', len(out[-1]))
            continue
        if n in (('Bone.femur', 'Bone.tibia', 'Bone.humerus') if far else ('Bone.tibia',)):
            for x in np.unique(pc[m]): out.append(fp.bar(points, np.unique(faces[m & (pc == x)]), {'Bone.femur': (.538, .60, .80, .975), 'Bone.tibia': (.30, .40, .522) if far else (.30, .37, .44, .495, .525), 'Bone.humerus': (1.225, 1.33, 1.46)}[n], 4 if n == 'Bone.humerus' else 5 if far else 6)); print('BAR', x, len(out[-1]))
            continue
        if n.startswith(BYPIECE):
            for x in np.unique(pc[m]): k = m & (pc == x); q = dec(points, faces[k], max(6 if far else 8, round(t * (k.sum() / m.sum()) ** 1.)), weight) if n != 'Bracer' else tube(points, faces[k], CFG.get('tube', [12, 8])[far]); out.append(q)
        else: out.append(dec(points, faces[m], max(6, round(t)), weight))
    q = np.vstack(out); print('BUDGETS', 'LOD3' if far else 'LOD2', len(faces), '->', len(q)); return q
plain = b.subset_primitive
def subset(doc, binary, primitive, corners, added):
    """"facing": [parts]: the cuff is a thin shell; the builder gives its far corners rim and inside normals, the light and the bake (which picks its source by them) then show the dark side. Such a corner
    (over 60 degrees off its face) gets the mean normal of the far faces of that part round it that look the same way."""
    from build_actor_lods import append_accessor
    out = plain(doc, binary, primitive, corners, added); names = tuple(CFG['facing']); A = out['attributes']; pos, nor = (b.floats(doc, binary, A[k]).astype(float) for k in ('POSITION', 'NORMAL')); F = b.source_faces(doc, binary, out).astype(int); T = pos[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-15
    k = np.flatnonzero([x.startswith(names) for x in shell.face_parts(AT(pos), F, n, names)])
    if not len(k): return out
    w = np.unique(pos.round(5), axis=0, return_inverse=True)[1].ravel(); T = pos[F[k]]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); u = n / (np.linalg.norm(n, axis=1)[:, None] + 1e-15); src, new, G = [], [], F.copy(); made = {}
    for i, f in enumerate(k):
        for c in range(3):
            v = F[f, c]
            if nor[v] @ u[i] >= .5: continue
            near = (w[F[k]] == w[v]).any(1) & (u @ u[i] > .4); m = n[near].sum(0); m /= np.linalg.norm(m); key = (int(v), *m.round(3)); 
            if key not in made: made[key] = len(pos) + len(new); src.append(v); new.append(m)
            G[f, c] = made[key]
    if not new: return out
    print('FACING', len(k), 'triangles,', len(new), 'new corner normals')
    for s_, i in list(A.items()):
        r = b.rows(doc, binary, i); e = np.array(new, '<f4').view(np.uint8).reshape(len(new), -1) if s_ == 'NORMAL' else r[src]; q = copy.deepcopy(doc['accessors'][i]); [q.pop(x, None) for x in ('bufferView', 'byteOffset')]; q['count'] = len(r) + len(e); A[s_] = append_accessor(doc, binary, q, np.vstack([r, e]).tobytes())
    out['indices'] = append_accessor(doc, binary, dict(componentType=5125, type='SCALAR', count=int(G.size)), G.astype('<u4').tobytes()); return out
if CFG.get('facing'): import copy; AT = shell.at_points(); b.subset_primitive = subset
b.collapse = collapse; b.main()
