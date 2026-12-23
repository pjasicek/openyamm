"""The shared build_lods.py, but thin and signature parts (rods, tassels, stem with moon, crescent, claws, banners, belt) keep triangle budgets of their own in
LOD2 and LOD3; the rest is collapsed as before. Called by step.py with build_lods.py's arguments.
Reduction round of 2026-12-23: a copy of ../build_far.py whose budgets come from the JSON file $BUDGET (steps.json, one entry per step); one level per run. Levels not named stay byte for byte."""
import json, os, sys
from pathlib import Path
P = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import numpy as np
from scipy.spatial import cKDTree
import build_lods as b
g = np.load(P / 'work/rig.npz'); N = np.array([str(x) for x in g['parts']]); fp = N[g['part'][g['f'][:, 0]]]; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); pre = lambda *n: np.array([any(x.startswith(k) for k in n) for x in fp])
def plain(points, faces, target, weight=0.0):
    """build_lods.py collapse() without its lower limit of 12 triangles (a rod or tassel at LOD3 may have fewer)."""
    import pymeshlab as pm
    used, local = np.unique(faces, return_inverse=True); f = local.reshape(-1, 3).astype(np.int32); s = pm.MeshSet()
    s.add_mesh(pm.Mesh(vertex_matrix=points[used], face_matrix=f, v_scalar_array=b.curvature_quality(points[used], f, weight)) if weight else pm.Mesh(vertex_matrix=points[used], face_matrix=f))
    s.meshing_decimation_quadric_edge_collapse(targetfacenum=max(int(round(target)), 2), qualitythr=.3, preserveboundary=False, optimalplacement=False, preservenormal=True, planarquadric=True, preservetopology=False, qualityweight=bool(weight))
    d, i = cKDTree(points[used]).query(s.current_mesh().vertex_matrix()); assert d.max() < 1e-9
    return used[i][s.current_mesh().face_matrix().astype(np.int64)]
Q = json.loads(os.environ['BUDGET'])      # part name -> triangles; ring parts -> rows (and columns) kept; rest -> triangles of all other cloth and skin
GROUP = dict(skirt=('Skirt',), rod_L=('Rod.L',), rod_R=('Rod.R',), tassels_L=('Tassel.L', 'TasselCap.L'), tassels_R=('Tassel.R', 'TasselCap.R'), stem=('Stem', 'Moon'), hand_L=('Hand.L',), hand_R=('Hand.R',), ball=('Pendant_ball',),
    banner_L=('Banner.L',), banner_R=('Banner.R',), knot=('Knot',), collar=('Collar', 'Neck_ring'), face=('Skin',), cap=('Cap',), hair=('Hair',), tunic=('Tunic',))
KEEP = [(n, Q[n[:-2] if n[-2:] in ('_L', '_R') else n], cKDTree(g['v'][np.unique(g['f'][pre(*m)])] @ C.T)) for n, m in GROUP.items() if (n[:-2] if n[-2:] in ('_L', '_R') else n) in Q]
# the lead, STOP B: the two crescents are not collapsed but built from whole rings of LOD0 (four vertices each), so that they stay closed; a claw keeps four or six triangles
def rings(name, tips, count):
    v = np.unique(g['f'][fp == name]); a, z = v[:tips], v[len(v) - tips:]; r = v[tips:len(v) - tips].reshape(-1, 4); r = r[np.unique(np.linspace(0, len(r) - 1, count).round().astype(int))]; f = []
    for p, q in zip(r, r[1:]): f += [t for i in range(4) for t in ((p[i], p[(i + 1) % 4], q[i]), (p[(i + 1) % 4], q[(i + 1) % 4], q[i]))]
    for e, k, w in ((a, r[0], 1), (z, r[-1], -1)): h = [(k[0], k[2], k[1]), (k[0], k[3], k[2])] if not tips else [(k[1], k[0], e[0]), (k[3], k[2], e[1]), (k[0], k[3], e[1]), (k[0], e[1], e[0]), (k[2], k[1], e[0]), (k[2], e[0], e[1])]; f += [t[::w] for t in h]
    f = np.array(f); x = g['v'][f]; return f if np.einsum('ij,ij->i', x[:, 0], np.cross(x[:, 1], x[:, 2])).sum() > 0 else f[:, ::-1]
def tube(name, shape, ri, ci, ring_closed, col_closed, tip=False):
    """Chosen rows and columns of a part whose vertices form a grid; triangles turned the way of LOD0's."""
    m = fp == name; v = np.unique(g['f'][m]).reshape(shape)[np.ix_(ri, ci)]; R, K = v.shape; f = []
    for r in range(R if ring_closed else R - 1):
        for c in range(K if col_closed else K - 1): a, b_, d, e = v[r, c], v[r, (c + 1) % K], v[(r + 1) % R, c], v[(r + 1) % R, (c + 1) % K]; f += [(a, b_, d), (b_, e, d)]
    k = len(f); f += [(v[-1, 0], v[-1, i], v[-1, i + 1]) for i in range(1, K - 1)] if tip else []
    f = np.array(f); x = g['v'][g['f'][m]]; q = g['v'][f]; cr = lambda x: np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); n0 = cr(x)[cKDTree(x.mean(1)).query(q.mean(1), k=4)[1]].sum(1); s = (n0 * cr(q)).sum(1)      # a strip is wound one way throughout: one vote for all of it (single triangles of the headband took the inner wall's side)
    for m in (slice(0, k), slice(k, None)):
        if s[m].sum() < 0: f[m] = f[m][:, ::-1].copy()
    return f
cols = lambda n, k: np.unique(np.linspace(0, n, k + 1).round().astype(int))[:-1]
belt = tube('Belt', (26, 5), cols(26, Q['belt'][0]), Q['belt'][1], True, False); band = tube('Band', (6, 28), Q['band'][1], cols(28, Q['band'][0]), False, True); rope = lambda s: tube(f'Rope_end.{s}', (9, 5), Q['rope'], (0, 2, 3), False, True, True)
NONE = np.zeros((0, 3), int); RING = [(n, a, cKDTree(g['v'][np.unique(g['f'][fp == n])] @ C.T)) for n, a in (('Crescent', rings('Crescent', 2, Q['crescent'])), ('Pendant', rings('Pendant', 0, Q['pendant'])), ('Belt', belt), ('Band', band), *((f'Shin.{s}', tube(f'Shin.{s}', (3, 5), (0, 1), range(5), False, True) if Q['shin'] else NONE) for s in 'LR'), ('Rope_end.L', rope('L')), ('Rope_end.R', rope('R')))]
NAIL = [cKDTree(g['v'][np.unique(g['f'][fp == n])] @ C.T) for n in N if n.startswith('Nail')]
# a lining is the outer cloth's reduced triangles turned over: reduced on their own, the two sheets cross and the lining shows as black dashes
TWIN = []; RV = g['v'] @ C.T; SK = cKDTree(RV[np.unique(g['f'][fp == 'Skirt'])])      # the whole skirt is lined: the floor in the robe came through it at these levels (Death)
def rim(f): e = np.r_[f[:, :2], f[:, 1:], f[:, [2, 0]]]; one = {tuple(x) for x in e.tolist()}; return [x for x in one if x[::-1] not in one]      # directed open edges
def edge(f): return np.unique(rim(f))
for z, o in (('ZHem', 'Skirt'), ('ZBanner.L', 'Banner.L'), ('ZBanner.R', 'Banner.R'), ('ZSleeve.L', 'Tunic'), ('ZSleeve.R', 'Tunic')):
    zi, oi = (np.unique(g['f'][fp == n]) for n in (z, o)); d, i = cKDTree(g['v'][oi]).query(g['v'][zi]); k = d < 1e-3; assert (~k).sum() == (z[1] != 'B'), z; TWIN.append((z, g['v'][oi[i[k]]] @ C.T, g['v'][zi[k]] @ C.T, g['v'][zi[~k]] @ C.T, g['v'][edge(g['f'][fp == z])] @ C.T))
T_SK = lambda x: cKDTree(x).query(RV[np.unique(g['f'][fp == 'Skirt'])][:1])[0][0] < 5e-5
def collapse(points, faces, target, weight=0.0):
    out = []; left = np.ones(len(faces), bool)
    for z, o, i, a, e in TWIN:
        left &= ~(cKDTree(np.r_[i, a]).query(points)[0] < 5e-5)[faces].all(1)
    for n, q, t in RING:
        k = (t.query(points)[0] < 5e-5)[faces].all(1)
        if not k.any(): continue
        left &= ~k; d, i = cKDTree(points).query(g['v'][q.ravel()] @ C.T) if len(q) else (np.zeros(1), np.zeros(0, int)); assert d.max() < 5e-5; out.append(i.reshape(-1, 3)); print('RINGS', n, '->', len(q))
    for t in NAIL:
        k = (t.query(points)[0] < 5e-5)[faces].all(1) & left
        if not k.any(): continue
        left &= ~k; Q['nail'] and out.append(plain(points, faces[k], Q['nail']))
    d = cKDTree(RV).query(points)[0] > 1e-4; k = d[faces].any(1) & (points[faces][:, :, 1].max(1) < .3); left &= ~k; print('floor out', k.sum())      # the lining closes the robe up to the belt
    for n, a, t in KEEP:
        k = (t.query(points)[0] < 5e-5)[faces].all(1) & left
        if k.sum() < 20: continue
        left &= ~k; q = plain(points, faces[k], a) if a else NONE; out.append(q); print('KEEP', n, k.sum(), '->', len(q))
    body = T_SK(points); rest = Q['rest'] if body else Q['rest_head']; print('REST', 'body' if body else 'head', left.sum(), '->', rest); q = np.vstack([plain(points, faces[left], rest, weight) if rest and left.any() else NONE] + out); T = cKDTree(points); back = []
    for z, o, i, a, e in TWIN:
        if T.query(i)[0].max() > 5e-5 or z in Q.get('no_twin', ()): continue
        to = np.full(len(points), -1); to[T.query(o)[1]] = T.query(i)[1]; k = (to[q] >= 0).any(1) if z != 'ZHem' else (SK.query(points)[0] < 5e-5)[q].all(1); c = np.where(to[q[k]] >= 0, to[q[k]], q[k])[:, ::-1]; back.append(np.array([np.roll(x, -next((m for m in range(3) if x[m] in to), 0)) for x in c]).reshape(-1, 3)); print('TWIN', z, len(back[-1]), end=' ')
        if z[1] == 'S' and T.query(a)[0].max() < 5e-5: cuff = set(T.query(e)[1].tolist()); r = [x for x in rim(back[-1]) if not (x[0] in cuff and x[1] in cuff)]; back.append(np.array([(x[1], x[0], int(T.query(a)[1][0])) for x in r]).reshape(-1, 3)); print('cap', len(r), end=' ')      # the sleeve is closed up in the arm
        print()
    return np.vstack([q] + back)
b.collapse = collapse; b.main()
