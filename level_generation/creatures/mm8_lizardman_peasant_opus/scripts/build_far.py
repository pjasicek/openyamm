"""The shared lod_repair_claude/scripts/build_lods.py with a triangle budget per part family: a plain collapse eats the thin parts first (claws, fangs, fins, feathers). All reduced
levels are subsets of LOD0's vertices. build_far.py <in.glb> <out.glb>; run with lod_repair_claude/venv."""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import build_lods_own as b
from sets import fam
#            LOD1  LOD2  LOD3   (both sides together)
B = dict(Skin=(1500, 760, 440), Head=(860, 320, 160), Tunic=(560, 270, 170), Skirt=(400, 200, 110), Scarf=(300, 120, 60), Fringe=(420, 220, 110), Claw=(208, 80, 40), Fin=(330, 120, 60), FinSpine=(140, 56, 28), FinRib=(128, 32, 0), Rings=(200, 96, 48), Bind=(230, 80, 0), Belt=(84, 48, 24), Gorget=(90, 24, 12), Ruff=(140, 40, 0), Apron=(68, 28, 14), Fang=(80, 24, 16), Eye=(40, 16, 8), Tooth=(16, 0, 0), Cord=(72, 0, 0), PlugSkirt=(60, 32, 16), Plug=(104, 56, 30))
LEVEL = {.5: 0, .18: 1, .09: 2}; g = np.load(P / 'work/rig.npz'); vi = np.load(P / 'work/vis.npz'); names = [str(x) for x in g['parts']]; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
# only triangles one can see (vis.py) go into a reduced level; the lining is reduced apart from its outer cloth, or the two sheets grow together into dark patches
CEN = g['v'][g['f']].mean(1) @ C.T; FAM = np.array([fam(names[i]) for i in g['part'][g['f'][:, 0]]]); LIN = (vi['side'] < 0) & (FAM == 'Skirt'); SEEN = vi['open'] >= .004; tree = cKDTree(CEN); plain = b.collapse
B.update({'Skirt': (290, 160, 96), 'Skirt lining': (134, 90, 50), 'Fringe': (800, 330, 150), 'Ruff': (234, 72, 0)}); FAM = np.where(LIN, 'Skirt lining', FAM)
import pymeshlab
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
EXT = {}
for q in ('Foot', 'Toe', 'Hand', 'Finger', 'Thumb'): EXT[q] = [i for i, n in enumerate(g['names']) if q in str(n)]
ext = g['w'][:, sum(EXT.values(), [])].sum(1); GUARD = np.zeros(len(ext)); USE = [0.]; vt = cKDTree(g['v'] @ C.T); FEATHER = dict(Fringe=(12, 12, 3), Ruff=(9, 9, 4), Gorget=(7, 4, 4)); HOLD = (1, 0, 0)
_, WV = np.unique(np.round(g['v'], 5), axis=0, return_inverse=True); WV = WV.ravel(); near = np.zeros(WV.max() + 1, bool); near[WV[g['f'][SEEN]]] = True; SEEN = SEEN | (near[WV[g['f']]].any(1) & ~np.isin(FAM, ['Belt', 'Rings', 'Fringe', 'Ruff'])); SEEN &= ~(np.isin(FAM, ['Belt', 'Rings']) & (vi['open'] < .05))      # one ring more than what shows, so that no edge opens
def reduce(points, own, t, weight, hold):
    """Quadric collapse that holds open edges (hold = boundary weight) and spares hands, feet and thin parts."""
    used, loc = np.unique(own, return_inverse=True); fm = loc.reshape(-1, 3).astype(np.int32); q = b.curvature_quality(points[used], fm, max(weight, 2)) * (1 + 5 * ext[vt.query(points[used])[1]]) * (1 + USE[0] * GUARD[vt.query(points[used])[1]]); m = pymeshlab.MeshSet(); m.add_mesh(pymeshlab.Mesh(vertex_matrix=points[used], face_matrix=fm, v_scalar_array=q))
    m.meshing_decimation_quadric_edge_collapse(targetfacenum=max(int(t), 4), qualitythr=.3, preserveboundary=bool(hold), boundaryweight=6 if hold else 3, optimalplacement=False, preservenormal=True, planarquadric=True, qualityweight=True)
    d, i = cKDTree(points[used]).query(m.current_mesh().vertex_matrix()); assert d.max() < 1e-9; return used[i][m.current_mesh().face_matrix().astype(np.int64)]
NM = [str(x) for x in g['names']]; J0 = g['pos'] @ C.T
def axis_point(x, kind):
    """The point of the limb's axis next to x."""
    if kind == 'Gorget': return x - np.array([0, 0, 1.])
    s = 'L' if x[0] > 0 else 'R'; a, b_ = (J0[NM.index(f'B_{s}_{k}')] for k in (('Calf', 'Foot') if kind == 'Fringe' else ('UpperArm', 'Forearm'))); d = b_ - a; return a + d * ((x - a) @ d) / (d @ d)
def feathers(points, own, t, per, kind):
    """Whole feathers: the largest ones, spread round the limb, each reduced on its own."""
    k = points.shape[0]; _, c = connected_components(coo_matrix((np.ones(own.size), (own.ravel(), np.roll(own, 1, 1).ravel())), shape=(k, k)), directed=False); c = c[own[:, 0]]; ids = np.unique(c); T = points[own]; ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) * vi['open'][tree.query(T.mean(1))[1]] ** 1.5; A = np.array([ar[c == i].sum() for i in ids]); M = np.array([T[c == i].mean((0, 1)) for i in ids]); score = A.copy(); pick = []
    while len(pick) * per < t and score.max() > 0: j = int(score.argmax()); pick.append(j); score[j] = 0; score *= 1 - .7 * np.exp(-(np.linalg.norm(M - M[j], axis=1) / .022) ** 2)
    out = []
    for j in pick:
        f = own[c == ids[j]]; q = T[c == ids[j]]; lv = 0 if per > 8 else 1; nn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); f = f[((q.mean(1) - axis_point(q.mean((0, 1)), kind)) * nn).sum(1) > (0 if lv else -9)]      # LOD3: the side towards the limb goes
        if not len(f): continue
        out.append(f if len(f) <= per else reduce(points, f, per, 0, 0))
    return np.vstack(out), len(ids), len(pick)
# LOD2 and LOD3 (the lead, STOP B): parts that are swept tubes or cones are not collapsed but built from chosen rings of LOD0, so they stay closed: (columns, rows) for LOD2, LOD3
import uv_safe
GRID = {'Belt': (24, 4, ((1, (0, 1, 2, 3)), (1, (0, 1, 2)))), 'Bind_arm': (24, 4, ((2, (0, 2, 3)), (2, (0, 2, 3)))), 'Bind_neck': (40, 4, ((2, (0, 2, 3)), (2, (0, 2, 3)))), 'Rings': (12, 10, ((1, (0, 1, 8, 9)), (1, (0, 1, 8, 9))))}
FARB = dict(Skin=(990, 520), Skirt=(170, 95), Fringe=(60, 40)); RF = g['f']; RP = g['part'][RF[:, 0]]; GN = np.cross(g['v'][RF[:, 1]] - g['v'][RF[:, 0]], g['v'][RF[:, 2]] - g['v'][RF[:, 0]])
# kept longest at the far levels: the finger ends that carry the claws, the arm inside the rings, the tunic's edge at the belt
# LIZ_BUDGET=<json>: other budgets for a trial (scripts/reduce); {"B": {family: [LOD1, LOD2, LOD3]}, "FARB": {family: [LOD2, LOD3]}, "GRID": {part: [[step, rows] LOD2, LOD3]}}; without it as before
if __import__('os').environ.get('LIZ_BUDGET'):
    _j = __import__('json').loads(Path(__import__('os').environ['LIZ_BUDGET']).read_text()); B.update({k: tuple(v) for k, v in _j.get('B', {}).items()}); FARB.update({k: tuple(v) for k, v in _j.get('FARB', {}).items()}); GRID.update({k: (*GRID[k][:2], tuple((a, tuple(r)) for a, r in v)) for k, v in _j.get('GRID', {}).items()})
_v = g['v']; _fam = np.empty(len(_v), object); _fam[RF.ravel()] = np.repeat(np.array([fam(names[i]) for i in RP]), 3); near_ = lambda k, d: cKDTree(_v[_fam == k]).query(_v)[0] < d
GUARD[(_fam == 'Skin') & near_('Claw', .012)] = 1.; GUARD[(_fam == 'Skin') & near_('Rings', .02)] = .3; GUARD[(_fam == 'Tunic') & near_('Belt', .02)] = .3
LOST = cKDTree(CEN[np.isin(FAM, ['Cord', 'Ruff', 'Fringe'])])
def sheets(points, own, t):
    """The ear membrane: one of its two sheets reduced, its back the very same triangles."""
    k = len(points); _, c = connected_components(coo_matrix((np.ones(own.size), (own.ravel(), np.roll(own, 1, 1).ravel())), shape=(k, k)), directed=False); c = c[own[:, 0]]; out = []
    for side in (-1, 1):
        ids = [i for i in np.unique(c) if np.sign(points[own[c == i]].mean((0, 1))[0]) == side]; j = max(ids, key=lambda i: (c == i).sum()); q = reduce(points, own[c == j], t // 4, 0, 0); out += [q, q[:, ::-1]]
    return np.vstack(out)
def turned(f, like):
    """Each triangle (rig vertices) turned to face the way of the nearest LOD0 triangle in `like`."""
    v = g['v']; n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); i = cKDTree(v[RF[like]].mean(1)).query(v[f].mean(1), k=3)[1]; bad = (GN[like][i].sum(1) * n).sum(1) < 0; f = f.copy(); f[bad] = f[bad][:, ::-1]; return f
def outward(f):
    v = g['v']; q = v[f]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); bad = ((q.mean(1) - v[np.unique(f)].mean(0)) * n).sum(1) < 0; f = f.copy(); f[bad] = f[bad][:, ::-1]; return f
def strips(a, b_): n = len(a); return [t for i in range(n) for t in ((a[i], a[(i + 1) % n], b_[i]), (a[(i + 1) % n], b_[(i + 1) % n], b_[i]))]
def cone(a, tip): return [(a[i], a[(i + 1) % len(a)], tip) for i in range(len(a))]
def structured(lv):
    out = {}
    for pid, name in enumerate(names):
        like = np.flatnonzero(RP == pid)
        if not len(like): continue
        o = np.unique(RF[like])[0]; k = next((k for k in GRID if name.split('.')[0] == k), None)
        if k: c, rw, plan = GRID[k]; step, rows_ = plan[lv - 1]; R = [[o + q * c + i for i in range(0, c, step)] for q in rows_]; f = turned(np.array([t for a, b_ in zip(R, R[1:]) for t in strips(a, b_)]), like); out.setdefault('Belt' if k == 'Belt' else 'Rings' if k == 'Rings' else 'Bind', []).append(f)
        elif name.startswith('Claw_'):      # rings of 4 (fingers) or 6 (toes), three of them, and the tip
            m = 4 if len(like) == 20 else 6; A = [[o + q * m + i for i in ((0, 1, 2, 3) if m == 4 and lv == 1 else (0, 1, 2) if m == 4 else (0, 2, 4))] for q in range(3)]; tip = o + 3 * m; f = np.array(cone(A[0], tip) if lv == 2 else strips(A[0], A[1]) + cone(A[1], tip)); out.setdefault('Claw', []).append(outward(f))
        elif name.startswith('Fringe.'):    # closed feathers: a point, the widest ring, a point
            f0 = RF[like]; n = len(g['v']); _, comp = connected_components(coo_matrix((np.ones(f0.size), (f0.ravel(), np.roll(f0, 1, 1).ravel())), shape=(n, n)), directed=False); fe = []
            for c in np.unique(comp[f0[:, 0]]):
                w = f0[comp[f0[:, 0]] == c]; v = np.unique(w)
                if len(v) in (7, 10): fe.append((v, w, vi['open'][like][comp[f0[:, 0]] == c]))
            S_ = np.array([(np.linalg.norm(GN[like][np.isin(f0[:, 0], v)], axis=1) * op ** 1.5).sum() if np.isin(f0[:, 0], v).sum() == len(op) else 0 for v, w, op in fe]); M = np.array([g['v'][v].mean(0) for v, _, _ in fe])
            for _ in range(FARB['Fringe'][lv - 1] // 2):
                j = int(S_.argmax())
                if S_[j] <= 0: break
                v, w, _ = fe[j]; S_[j] = 0; S_ *= 1 - .7 * np.exp(-(np.linalg.norm(M - M[j], axis=1) / .022) ** 2); base, tip = v[:3], v[-1]; mid = max((v[i:i + 3] for i in range(3, len(v) - 1, 3)), key=lambda m: np.ptp(g['v'][m], axis=0).sum()); far = base[np.linalg.norm(g['v'][base] - g['v'][mid].mean(0), axis=1).argmax()]; f = np.array([t[::-1] for t in cone(mid, far)] + cone(mid, tip)); q = g['v'][f] - g['v'][mid].mean(0); f = f if np.einsum('ij,ij->', q[:, 0], np.cross(q[:, 1], q[:, 2])) > 0 else f[:, ::-1]      # turned as one body: thin leaves fool a test per triangle
               
                out.setdefault('Fringe', []).append(f)
    return {k: np.vstack(v) for k, v in out.items()}
def far(points, faces, f, lv, n):
    out = []; mine = structured(lv); uv_safe.GROUP['Belt'] = 'belt'
    for k, t in mine.items():
        own = faces[f == k] if (f == k).any() else None
        if own is None: continue
        used = np.unique(faces[np.isin(FAM[tree.query(points[faces].mean(1))[1]], [k])]); d, i = cKDTree(points[used]).query(g['v'] @ C.T); assert d[np.unique(t)].max() < 1e-4, (k, d[np.unique(t)].max()); out.append(used[i][t]); n[k] = str(len(t))
    return out, set(mine)
def collapse(points, faces, target, weight=0.0):
    uv_safe.GROUP['Belt'] = 'trim'; lv = LEVEL[min(LEVEL, key=lambda r: abs(r - target / len(faces)))]; d, i = tree.query(points[faces].mean(1)); assert d.max() < 3e-4, d.max(); f = np.where(SEEN[i], FAM[i], ''); out = []; n = {}; done = set()
    USE[0] = 20. if lv else 0.
    if lv == 2: GUARD[(GUARD == 1) & (_v[:, 2] < .1)] = .3      # toes: less than the fingers
    if lv:      # skin that LOD0 hides under the knee cord and the arm feathers: those are gone here
        f[(FAM[i] == 'Skin') & (LOST.query(CEN[i])[0] < .05)] = 'Skin'; out, done = far(points, faces, f, lv, n)
    for k in np.unique(f[f != '']):
        own = faces[f == k]; t = B[k][lv]; k = str(k); w = ''
        if lv: t = FARB[k][lv - 1] if k in ('Skin', 'Skirt') else t
        if not t or k in done or (lv and k == 'Skirt lining'): continue
        if len(own) <= t: keep = own
        elif k in FEATHER: keep, all_, got = feathers(points, own, t, FEATHER[k][lv], k); w = f' ({got} of {all_})'
        elif k == 'Fin' and lv == 2: keep = sheets(points, own, 72)
        elif k == 'Claw': keep = plain(points, own, t, 0.)
        else: keep = reduce(points, own, t, weight, HOLD[lv] and k not in ('Belt', 'Rings', 'Fin', 'FinSpine', 'FinRib', 'Scarf'))
        if lv and k == 'Skirt': keep = np.vstack([keep, keep[:, ::-1]])      # the lining is the back of the very same triangles, so nothing opens between the two
        out.append(keep); n[k] = f'{len(keep)}{w}'
    print('LOD', lv + 1, n); return np.vstack(out)
b.collapse = collapse; sys.argv = [sys.argv[0], sys.argv[1], 'Lizardman', sys.argv[2], '1:.5,2:.18,3:.09']; b.main()
