"""scripts/build_far.py with a budget file (FAR_PLAN, json: level -> triangles per part, "all" = factor on every part without a number; no file: the budgets of the installed model), opus_wave/REDUCTION_BRIEF.md.
The shared build_lods.py, but every garment and limb keeps its own triangle budget at LOD2 and LOD3 (one collapse over everything eats hands, feet and plume)
(borders stay free: with protected borders the cut skin and cloth keep their edges and lose their surface), and every spike becomes a three-sided cone. Called by repair_run.py."""
import sys; from pathlib import Path
P = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(Path(__file__).resolve().parent), str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import numpy as np, pymeshlab; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
import build_lods as b, feet_far, straps_plan as straps_far, json, os
PLAN = json.loads(Path(os.environ['FAR_PLAN']).read_text()) if os.environ.get('FAR_PLAN') else {}
g = np.load(P / 'work/rig.npz'); pn = np.array([str(x) for x in g['parts']])[g['part']][g['f'][:, 0]].astype(object); KS = 92.8 / 110; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); J = [str(x) for x in g['names']]
hand = g['w'][:, [i for i, x in enumerate(J) if x == 'B_R_Hand' or x.startswith('B_R_F') and x[5].isdigit()]].sum(1); pn[(pn == 'Skin') & (hand[g['f']].min(1) > .5)] = 'RHand'
SPIKES = ('Pauldron_spikes', 'Helmet_spikes', 'Vambrace_spikes', 'Lame_spikes', 'Greave_spikes')
BUD = [(SPIKES, 0, 0), (('Plume',), 124, 70), (('Knob',), 28, 10), (('RHand',), 100, 40), (('Hand',), 110, 44), (('Boot',), 176, 92), (('Sole',), 40, 28), (('Greave',), 150, 62), (('Vest',), 150, 78), (('Trousers',), 180, 92), (('Sleeve',), 84, 36), (('Pauldron',), 100, 46), (('Lame1',), 34, 16), (('Lame2',), 34, 16), (('Lame3',), 34, 16),
       (('Vambrace',), 56, 24), (('Helmet', 'Band', 'Brow'), 100, 48), (('Cheek',), 28, 12), (('Scabbard', 'Frog'), 28, 14), (('Bracer',), 60, 28), (('Goatee',), 28, 14), (('Tusk',), 16, 8), (('Hair',), 64, 30), (('Eye',), 16, 8), (('Baldric_buckle', 'Buckle', 'Trim'), 66, 8), (('Belt',), 1, 1), (('Baldric',), 1, 1), (('Skin',), None, None)]
pt = (g['v'] * KS) @ C.T; grp = np.full(len(pn), -1)
for j, (k, *_) in enumerate(BUD): m = np.array([x.startswith(k) for x in pn]) & (grp < 0); grp[m] = j
assert (grp >= 0).all(), set(pn[grp < 0]); tree = cKDTree(pt[g['f']].mean(1)); RIM = straps_far.shaft_top(pt); HAIR = [k[0][0] for k in BUD].index('Hair')
from openness import openness, inner
INSIDE = ((openness() < .04) & np.array([x.startswith('Plume') for x in pn])) | inner(); print('no budget', int(INSIDE.sum()))      # between the locks and never drawn, or the inner shell of a plate
def dec(points, faces, target, weight):
    if target >= len(faces): return faces
    used, local = np.unique(faces, return_inverse=True); F = local.reshape(-1, 3).astype(np.int32); s = pymeshlab.MeshSet(); kw = dict(v_scalar_array=b.curvature_quality(points[used], F, weight)) if weight else {}; s.add_mesh(pymeshlab.Mesh(vertex_matrix=points[used], face_matrix=F, **kw))
    s.meshing_decimation_quadric_edge_collapse(targetfacenum=int(target), qualitythr=.3, preserveboundary=False, optimalplacement=False, preservenormal=True, planarquadric=True, preservetopology=False, qualityweight=bool(weight)); d, n = cKDTree(points[used]).query(s.current_mesh().vertex_matrix()); assert d.max() < 1e-9; return used[n][s.current_mesh().face_matrix().astype(np.int64)]
def cones(points, faces, far):
    pw = np.unique(points.round(6), axis=0, return_inverse=True)[1].reshape(-1); w = pw[faces]; e = w[:, [0, 1, 1, 2]].reshape(-1, 2); n = w.max() + 1; lab = connected_components(coo_matrix((np.ones(len(e)), e.T), (n, n)))[1][w[:, 0]]; out = []
    for c in np.unique(lab):
        F = faces[lab == c]; W = pw[F]; E = np.sort(np.r_[W[:, :2], W[:, 1:], W[:, [2, 0]]], 1); u, k = np.unique(E, axis=0, return_counts=True); v = np.unique(F); X = points[v]; fn = np.cross(points[F[:, 1]] - points[F[:, 0]], points[F[:, 2]] - points[F[:, 0]])
        rim = v[np.isin(pw[v], u[k == 1])]; rim = rim if len(rim) >= 3 else v; o = points[rim].mean(0); r = np.linalg.norm(X - o, axis=1); tip = v[r.argmax()]; h = r.max(); ax = (points[tip] - o) / h; R = points[rim] - o; R -= (R @ ax)[:, None] * ax; ok = np.linalg.norm(R, axis=1) > .3 * np.linalg.norm(R, axis=1).max(); rim, R = rim[ok], R[ok]; x = R[0] / np.linalg.norm(R[0]); y = np.cross(ax, x); a = np.arctan2(R @ y, R @ x); q = [rim[np.abs(np.angle(np.exp(1j * (a - t)))).argmin()] for t in (0, 2.0944, 4.1888)]
        if len(set(q)) == 3: out.append((h, [[q[i], q[(i + 1) % 3], tip] for i in range(3)]))
    out.sort(key=lambda z: -z[0]); out = [z for z in out if z[0] > .012][:round(PLAN.get('3' if far else '2', {}).get('Spikes', 13 if far else 46))]; print('SPIKES', len(np.unique(lab)), '->', len(out), 'heights mm', [round(z[0] * 1000) for z in out][::6]); return np.array([f for z in out for f in z[1]]).reshape(-1, 3)
def collapse(points, faces, target, weight=0.0):
    ratio = target / len(faces); far = ratio < .125; K = ratio / (.085 if far else .17); d, i = tree.query(points[faces].mean(1)); assert d.max() < 2e-4, d.max(); G = grp[i]; out = []; shoe = {}; head = (G == HAIR).any(); plan = PLAN.get('3' if far else '2', {}); size = lambda name, now: max(8, round(plan.get(name, now * plan.get('all', 1))))
    for j in np.unique(G):
        F = faces[(G == j) & ~INSIDE[i]]
        if j == 0: out.append(cones(points, F, far)); continue
        if BUD[j][0][0] in ('Boot', 'Sole'):      # see feet_far.py
            for a in 'LR':
                f = faces[(G == j) & ~INSIDE[i] & np.array([x.endswith('.' + a) and not x.startswith('Boot_rim') for x in pn[i]])]
                if BUD[j][0][0] == 'Boot': shoe[a] = q = feet_far.boot(points, f, size('Boot', 70 if far else 106), 1, rim=RIM, rim_weight=5. if far else 12.)
                else: q = feet_far.sole(points, f, shoe[a], 1)
                out.append(q); print('  ', BUD[j][0][0] + '.' + a, len(f), '->', len(q), end='')
            if BUD[j][0][0] == 'Boot' and not far: out.append(straps_far.rims(points, faces[G == j], pt, plan.get('rim_step', 2)))
            continue
        if BUD[j][0][0] in ('Belt', 'Baldric'): q = straps_far.band(points, faces[G == j], pt, BUD[j][0][0], far, plan); out.append(q); print('  ', BUD[j][0][0], len(F), '->', len(q), end=''); continue
        t = BUD[j][2 if far else 1] or (230, 104)[far]; q = dec(points, F, size(BUD[j][0][0] + ('.head' if head and BUD[j][0][0] == 'Skin' else ''), max(8, round(t * K))), weight); out.append(q); print('  ', BUD[j][0][0], len(F), '->', len(q), end='')
    q = np.vstack(out); print('\nBUDGETS', 'LOD3' if far else 'LOD2', 'head' if head else 'body', len(faces), '->', len(q)); return q
b.collapse = collapse; b.main()
def plume_normals(path):
    """The reduced plume keeps vertices whose old normal looks away from the new faces (a fifth to a third of the corners): normals again from its own reduced shape."""
    import json, struct; B = bytearray(open(path, 'rb').read()); n = struct.unpack_from('<I', B, 12)[0]; d = json.loads(B[20:20 + n]); o = 28 + n; q = np.array([x.startswith('Plume') for x in pn])
    def acc(i): a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; t = {5126: '<f4', 5125: '<u4', 5123: '<u2'}[a['componentType']]; k = dict(SCALAR=1, VEC2=2, VEC3=3)[a['type']]; z = np.dtype(t).itemsize; return np.ndarray((a['count'], k), t, B, o + v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride', z * k), z))
    for m in d['meshes']:
        if m['name'] not in ('M246_LOD2', 'M246_LOD3'): continue
        for p in m['primitives']:
            X = acc(p['attributes']['POSITION']).astype(float); N = acc(p['attributes']['NORMAL']); I = acc(p['indices']).reshape(-1, 3).astype(int); I = I[q[tree.query(X[I].mean(1))[1]]]
            if not len(I): continue
            w = np.unique(X.round(6), axis=0, return_inverse=True)[1].reshape(-1); fn = np.cross(X[I[:, 1]] - X[I[:, 0]], X[I[:, 2]] - X[I[:, 0]]); s = np.zeros((w.max() + 1, 3)); [np.add.at(s, w[I[:, k]], fn) for k in range(3)]; u = np.unique(I); l = np.linalg.norm(s[w[u]], axis=1); ok = l > 1e-9; N[u[ok]] = (s[w[u]] / np.maximum(l, 1e-12)[:, None])[ok]; print('PLUME NORMALS', m['name'], len(I), 'triangles', int(ok.sum()), 'vertices')
    open(path, 'wb').write(B)
plume_normals(sys.argv[3])
