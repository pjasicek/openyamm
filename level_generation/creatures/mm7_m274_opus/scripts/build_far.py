"""The shared build_lods.py with budgets of this model's own. Called by repair_run.py with build_lods.py's arguments.
LOD2: belt, medallion with stone, collar and braids keep triangles of their own; the plain collapse removes or tears them. Of belt, medallion and stone only the outward
faces go on: their dark hidden sides would mix into the visible ones.
LOD3: every part is reduced on its own (FAR), garments with held borders, so that hems, trims and the skirt's opening stay straight and closed."""
import json, os, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import numpy as np, pymeshlab
from PIL import Image
from scipy.spatial import cKDTree
import build_lods as b
g = np.load(P / 'work/rig.npz'); N = np.array([str(x) for x in g['parts']]); fp = N[g['part'][g['f'][:, 0]]]; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); plain = b.collapse
fp[-2:] = 'Patch'; V = g['v'] @ C.T; T3 = V[g['f']]; FN = np.cross(T3[:, 1] - T3[:, 0], T3[:, 2] - T3[:, 0]); FN /= np.maximum(np.linalg.norm(FN, axis=1), 1e-12)[:, None]; ft = cKDTree(T3.mean(1)); VT = cKDTree(V)
KEEP = [(n, a, z, cKDTree(g['v'][np.unique(g['f'][np.isin(fp, n)])] @ C.T)) for n, a, z in ((('Gem',), 30, 12), (('Medal',), 50, 20), (('Belt',), 84, 44), (('Collar', 'Collar_rim'), 130, 64), *(((n + e,), a, 0) for e in ('.L', '.R') for n, a in (('Braid', 38), ('Ring', 10), ('Tassel', 14))))]
# part: triangles, weight of its borders (0 = free), weight of the face's front, free reduction to so many first (it takes the folds out, and the held borders then cost less)
FAR = {'Skin': (264, .3, 6, 500), 'Beard': (126, .3, 3, 220), 'Hair': (98, 0, 0, 0), 'Eye.L': (12, 0, 0, 0), 'Eye.R': (12, 0, 0, 0), 'Skirt': (156, 30, 0, 0), 'SkirtIn': (50, 2, 0, 0), 'Inner': (25, 2, 0, 0), 'InnerBack': (30, 0, 0, 0), 'Cape': (108, 2, 0, 0), 'CapeIn': (64, 0, 0, 0),
       'Top': (216, .3, 0, 0), 'SleeveIn': (60, 1, 0, 0), 'Mantle': (110, .1, 0, 130), 'Roll': (28, 0, 0, 0), 'Hand.L': (48, 1, 0, 0), 'Hand.R': (52, 1, 0, 0), 'Leg.L': (10, 0, 0, 0), 'Leg.R': (10, 0, 0, 0), 'Shoe.L': (36, 1, 0, 0), 'Shoe.R': (36, 1, 0, 0), **{n + e: (0, 0, 0, 0) for n in ('Braid', 'Ring', 'Tassel') for e in ('.L', '.R')}}
# LOD2: the cloth with budgets of its own, everything else as the shared collapse leaves it (REST triangles)
MID = {'Skirt': (296, 15, 0, 0), 'Inner': (44, 2, 0, 0), 'Cape': (210, 2, 0, 0), 'Top': (380, .3, 0, 0), 'Mantle': (170, 2, 0, 0)}; REST = 480
# outer cloth: its lining, made of the outer cloth's own reduced triangles turned round, so that both move together (reduced apart they drift, and the dark inside comes through as dashes when
# the cloth bends). Lining triangles that no clip shows are left out (UNSEEN: share of the lining's pixels that may be lost).
TWIN = {'Skirt': 'SkirtIn', 'Inner': 'InnerBack', 'Cape': 'CapeIn', 'Top': 'SleeveIn'}; SOFT = ('Shoe.L', 'Shoe.R', 'Hand.L', 'Hand.R'); UNSEEN = .005; MOVING = float(os.environ.get('MOVING', '1'))      # 0: cloth by the rest pose alone
for k_, v_ in json.loads(os.environ.get('FARSET', '{}')).items():
    if k_ == 'REST': REST = v_
    elif k_ == 'UNSEEN': UNSEEN = v_
    elif k_ == 'SOFT': SOFT = tuple(v_)
    else: (MID if k_[0] == '2' else FAR)[k_[1:]] = tuple(v_)
JOIN = {'Mantle_rim': 'Mantle', 'Shoe.L_sole': 'Shoe.L', 'Shoe.R_sole': 'Shoe.R'}      # reduced together, or a gap opens between them


def light():
    """How open each rig vertex lies, 0 to 1 (baked occlusion)."""
    s, c = np.zeros(len(g['v'])), np.zeros(len(g['v']))
    for w in ('Body', 'Head'):
        q = np.load(P / f'work/geo_{w}.npz'); a = np.asarray(Image.open(P / f'work/{w}_ao.png').convert('L'), float) / 255; h = len(a); m = q['uv'].mean(1, keepdims=True); u = np.clip(((.7 * q['uv'] + .3 * m) * h).astype(int), 0, h - 1); np.add.at(s, q['ri'], a[u[..., 1], u[..., 0]]); np.add.at(c, q['ri'], 1)
    return np.where(c > 0, s / np.maximum(c, 1), 1)


def label(points, faces):
    """Part of each triangle: the rig triangle at the same place that faces the same way."""
    t = points[faces]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; d, i = ft.query(t.mean(1), k=4); i = i[np.arange(len(t)), (d + 1e-3 * ((FN[i] * n[:, None]).sum(2) < 0)).argmin(1)]; assert np.median(d[:, 0]) < 1e-4; return fp[i]


def held(points, faces, target, border, seen, name):
    used, local = np.unique(faces, return_inverse=True); fm = local.reshape(-1, 3).astype(np.int32); q = {}
    if seen:
        X = points[used]; low = 1.62 if name == 'Skin' else 1.585; w = np.ones(len(X))
        if name == 'Skin': w[(X[:, 1] > low) & (X[:, 1] < 1.84) & (X[:, 2] > FRONT - BAND)] = max(seen * SIDE, 1.)      # under the hairline and to the ears, or a gap opens there
        w[(X[:, 1] > low) & (X[:, 1] < 1.79) & (X[:, 2] > FRONT)] = float(seen)
        q = {'v_scalar_array': w}
    m = pymeshlab.MeshSet(); m.add_mesh(pymeshlab.Mesh(vertex_matrix=points[used], face_matrix=fm, **q)); m.meshing_decimation_quadric_edge_collapse(targetfacenum=target, qualitythr=.3, preserveboundary=border > 0, boundaryweight=max(border, .01), optimalplacement=False, preservenormal=True, planarquadric=True, qualityweight=bool(seen)); r = m.current_mesh()
    d, i = cKDTree(points[used]).query(r.vertex_matrix()); assert d.max() < 1e-9; return used[i][r.face_matrix().astype(np.int64)]


def outward(points, f, limit):
    t3 = points[f]; nn = np.cross(t3[:, 1] - t3[:, 0], t3[:, 2] - t3[:, 0]); nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-12)[:, None]; c = t3.mean(1) - [0, 0, .01]; c[:, 1] = 0; c /= np.linalg.norm(c, axis=1)[:, None]; return f[(nn * c).sum(1) > limit]


def bones(points, faces, parts):
    """LOD0 vertex of each triangle corner by place and part (one place can have several weights), as a mesh of its own: positions, triangles, joints, weights."""
    import importlib; a = sys.argv; sys.argv = ['dash.py', a[1]]; D = importlib.import_module('dash'); sys.argv = a; V0, F0, J0, W0, l0 = D.M0; X, JJ, WW = [], [], []; F = np.empty((len(faces), 3), np.int32); o = 0; back = []
    for n in np.unique(parts):
        u, w = np.unique(faces[parts == n], return_inverse=True); v = np.unique(F0[np.isin(l0, [n, 'Patch'])] if n in TWIN else F0); d, i = cKDTree(V0[v]).query(points[u]); assert np.median(d) < 5e-5, n
        X.append(V0[v[i]]); JJ.append(J0[v[i]]); WW.append(W0[v[i]]); F[parts == n] = w.reshape(-1, 3) + o; o += len(u); back.append(u)
    return D, (np.concatenate(X), F, np.concatenate(JJ), np.concatenate(WW), None), np.concatenate(back)


def shown(points, faces, parts):
    """Pixels every triangle shows over all clips (dash.seen)."""
    D, m, _ = bones(points, faces, parts); return D.seen(m)


def moving(points, faces, target, border, name, seams=()):
    """Collapse with the error summed over poses of all clips (posed.py)."""
    import posed; D, (V, F, J, W, _), back = bones(points, faces, np.full(len(faces), name)); X = [V.astype(float)]
    for c in D.An:
        e = D.times(D.An[c])
        for t in np.linspace(0, e, 6 if c == 'Death' else 3, endpoint=c == 'Death'): q = D.pose(D.An[c], t); X.append(np.einsum('vk,vkab,vb->va', W, q[J][:, :, :3], np.c_[V, np.ones(len(V))]))
    at = {int(b): i for i, b in enumerate(back)}; return back[posed.collapse(np.array(X), F, target, border, seams=[(at[a], at[b]) for a, b in seams if a in at and b in at])]


def collapse(points, faces, target, weight=0.0):
    lab = label(points, faces); far = target / len(faces) < .12; faces = faces[lab != 'Patch']; lab = lab[lab != 'Patch']; out, who = [], []; left = np.ones(len(faces), bool)
    def put(q, n): out.append(q); who.extend([n] * len(q))
    for n, a, z, t in KEEP:
        k = (t.query(points)[0] < 5e-5)[faces].all(1) & left
        if k.sum() < 20: continue
        left &= ~k; f = faces[k]
        if not z and far: left |= k; continue
        if n[0] in ('Gem', 'Medal', 'Belt'): f = outward(points, f, .35 if n[0] == 'Belt' else .1)
        q = plain(points, f, a if target > 1300 or not z else z); put(q, n[0]); print('KEEP', n[0], k.sum(), '->', len(q))
    lab = np.array([JOIN.get(n, n) for n in lab]); cloth = [k for k, v in TWIN.items() if (lab == k).any()]; plan = FAR if far else MID
    for n in np.unique(lab[left]) if far else MID if cloth else ():
        k = left & (lab == n); a, hold, front, first = plan.get(n, (1e9, 1, 0, 0)); q = faces[k]      # the ring round the neck has no entry and stays
        if not a or n in TWIN.values(): continue
        if first and len(q) > first: q = held(points, q, first, 0, front, n) if front else plain(points, q, first)
        if len(q) > a and n in (*TWIN, 'Mantle', *SOFT) and MOVING: q = moving(points, q, a, max(hold, .5) * MOVING, n)
        elif len(q) > a: q = held(points, q, a, hold, front, n) if hold or front else plain(points, q, a)
        put(q, n); print('FAR' if far else 'MID', n, k.sum(), '->', len(q))
    if not far:
        k = left & ~np.isin(lab, [*MID, *TWIN.values()] if cloth else []); put(plain(points, faces[k], REST if cloth else target, weight), 'rest'); print('REST', k.sum(), '->', len(out[-1]))
    if cloth:
        q, w = np.vstack(out), np.array(who); m = np.isin(w, cloth); t = q[m][:, ::-1]; n = shown(points, np.vstack([q, t]), np.r_[w, w[m]])[len(q):]
        for c in cloth:
            i = np.flatnonzero(w[m] == c); z = np.sort(n[i]); i = i[n[i] > z[min(np.searchsorted(np.cumsum(z), (0 if c == 'Cape' else UNSEEN) * z.sum()), len(z) - 1)]] if c != 'Top' else i[n[i] > max(z.sum() * .002, 1)]; put(t[i], TWIN[c]); print('TURNED', TWIN[c], len(i), 'of', (w[m] == c).sum())
    return np.vstack(out)


BAND, SIDE = .12, 1; LIGHT = light(); FRONT = float(np.median(V[np.unique(g['f'][fp == 'Eye.L'])][:, 2])) - .045
if __name__ == '__main__': b.collapse = collapse; b.main()
