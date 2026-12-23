"""The shared build_lods.py with this model's own far LODs. Called by repair_run.py with build_lods.py's arguments.
LOD2 and LOD3: every garment and limb is reduced on its own (FAR), garments with held borders, so hems, the skirt's opening and the lacing gap stay straight. Linings do not go
through the reduction: each is made of its outer cloth's own reduced triangles, turned round (TWIN). The welts and the buckle's pin go in LOD2, laces and slides in LOD3."""
import os, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import numpy as np, pymeshlab
from PIL import Image
from scipy.spatial import cKDTree
import build_lods as b
g = np.load(P / 'work/rig.npz'); N = np.array([str(x) for x in g['parts']]); fp = N[g['part'][g['f'][:, 0]]]; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); plain = b.collapse
V = g['v'] @ C.T; T3 = V[g['f']]; FN = np.cross(T3[:, 1] - T3[:, 0], T3[:, 2] - T3[:, 0]); FN /= np.maximum(np.linalg.norm(FN, axis=1), 1e-12)[:, None]; ft = cKDTree(T3.mean(1)); VT = cKDTree(V); LR = ('.L', '.R')
# part: (LOD2 triangles, LOD3 triangles, weight of its borders (0 = free), weight of the face's front)
FAR = {'Skin': (420, 270, 1, 6), 'Eye.L': (16, 12, 0, 0), 'Eye.R': (16, 12, 0, 0), 'Hair_back': (156, 100, 0, 0), 'Hair_fringe': (110, 72, 0, 0), 'Hair_lock.L': (56, 34, 0, 0), 'Hair_lock.R': (56, 34, 0, 0), 'Bodice': (130, 92, 1, 0), 'Bodice_in': (0, 0, 0, 0), 'Chemise': (44, 28, 2, 0),
       'Overskirt': (170, 84, 5, 20), 'Underskirt': (76, 42, 2, 0), 'Underskirt_disc': (12, 12, 0, 0), 'Belt': (48, 24, 0, 0), 'Belt_end': (0, 0, 0, 0), 'Buckle': (32, 24, 0, 0), 'Scabbard': (24, 12, 0, 0), 'Scab_tip': (12, 0, 0, 0), 'Scab_mouth': (12, 12, 0, 0)}
for n, v in dict(Hand=(110, 44, .5, 0), Sleeve=(100, 56, 0, 0), Flounce=(44, 24, 0, 0), Armband=(40, 20, 0, 0), Strap=(16, 8, 0, 0), Slide=(12, 0, 0, 0), Shoe=(36, 18, 0, 0), Sole=(12, 6, 0, 0), Heel=(0, 0, 0, 0), Leg=(0, 0, 0, 0)).items(): FAR.update({n + e: v for e in LR})
FAR.update({f'Lace_{k}_{j}': (12 if (k + j) % 2 == 0 else 0, 0, 0, 0) for k in range(8) for j in (0, 1)})      # every other cord of the crossing: the zigzag stays
# ring-shaped garments: (segments of LOD0, LOD2 (rings, every n-th segment), LOD3 the same); built from their own LOD0 rings, never collapsed (a collapse tore the bands open)
GRID = {'Armband': (16, ([0, 1, 3, 5, 6], 2), ([1, 5], 2)), 'Flounce': (28, ([0, 2, 3], 2), ([0, 3], 4)), 'Sleeve': (22, ([0, 2, 4, 5, 7, 10, 12, 14], 2), ([0, 2, 4, 5, 9, 13], 3.15)), 'Belt': (28, ([1, 2], 2), ([1, 2], 2))}
INSIDE = (('Belt', 'Bodice', 'Flounce.L', 'Flounce.R'), ('Belt', 'Bodice', 'Armband.L', 'Armband.R', 'Flounce.L', 'Flounce.R'))      # LOD2, LOD3: open shells that also get their inside, in their own texture
TWIN = {'Overskirt': 'Overskirt_in', 'Underskirt': 'Underskirt_in'}      # outer cloth: its lining, from the outer cloth's own reduced triangles


import fast
def shown(parts, res=700, box=None):
    """share of each triangle that is seen from the best of 90 directions, with only these parts drawn"""
    k = np.flatnonzero(np.isin(fp, parts)); f = g['f'][k]; v = g['v']; c = v[f].reshape(-1, 3); at_, size = (c.min(0) + c.max(0)) / 2, float(np.linalg.norm(np.ptp(c, 0)) * 1.02); at_, size = box or (at_, size); best = np.zeros(len(f))
    for el in (-50, -25, 0, 25, 50):
        for az in range(0, 360, 20):
            r, u, d = fast.view_axes(az, el); q = v - at_; s = res / size; X = np.c_[res / 2 + q @ r * s, res / 2 - q @ u * s, -(q @ d)].astype('f4'); t_ = np.ascontiguousarray(X[f[:, [0, 2, 1]]].reshape(-1, 9)); z = np.full(res * res, 1e9, 'f4'); im = np.zeros((res * res, 3), 'f4'); idb = np.full(res * res, -1, 'i4'); nn = np.ones((len(f), 9), 'f4'); cc = np.ones((len(f), 3), 'f4'); L = np.ones(9, 'f4')
            fast.C.raster(len(f), fast.pf(t_), fast.pf(nn), fast.pf(cc), res, res, fast.pf(z), fast.pf(im), fast.pi(idb), fast.pf(L), 1); e1, e2 = X[f[:, 1], :2] - X[f[:, 0], :2], X[f[:, 2], :2] - X[f[:, 0], :2]; area = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2; best = np.maximum(best, np.bincount(idb[idb >= 0], minlength=len(f))[:len(f)] / np.maximum(area, 5))
    return k, best
def covered():
    """insides of lids, nostrils and mouth: left out before the reduction, or they fold up around the eyes"""
    k, s = shown(['Skin', 'Eye.L', 'Eye.R'], 1200, (np.array([0, -.03, 1.63]), .34)); X = g['v'][g['f'][k]].mean(1); out = np.zeros(len(fp), bool); out[k] = (s < .3) & (np.abs(X[:, 0]) < .07) & (X[:, 1] < -.05) & (X[:, 2] > 1.55) & (X[:, 2] < 1.71); out &= fp == 'Skin'; print('insides of the face left out', int(out.sum())); return cKDTree(np.r_[T3[out].mean(1), [[9, 9, 9]]])
COVERED = None


def label(points, faces):
    """Part of each triangle: the rig triangle at the same place that faces the same way."""
    t = points[faces]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; d, i = ft.query(t.mean(1), k=4); i = i[np.arange(len(t)), (d + 1e-3 * ((FN[i] * n[:, None]).sum(2) < 0)).argmin(1)]; assert np.median(d[:, 0]) < 1e-4; return fp[i]


def rings(points, n, spec, lv):
    seg, *how = spec; row, step = how[lv - 1]; col = np.arange(0, seg - .5 * step, step).astype(int); m = len(col); X = V[g['part'] == list(N).index(n)].reshape(-1, seg, 3); d, i = cKDTree(points).query(X[row][:, col].reshape(-1, 3)); assert d.max() < 1e-4;  out = []
    for a in range(len(row) - 1):
        for b_ in range(m): p, q, r, s = a * m + b_, a * m + (b_ + 1) % m, (a + 1) * m + b_, (a + 1) * m + (b_ + 1) % m; out += [[q, r, p], [q, s, r]]
    f = np.array(out); t = X[row][:, col].reshape(-1, 3)[f]; nn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); me = fp == n; k = cKDTree(T3[me].mean(1)).query(t.mean(1))[1]
    return i[f if (FN[me][k] * nn).sum() > 0 else f[:, ::-1]]


# both skirts from LOD0's own rows and columns, the same heights in both, so they bend together; collapsed one by one they cut through each other in Attack and Death.  Per level: rows (heights), columns
CLOTH = {'Overskirt': ((.163, .363, .562, .741, .892, .968, 1.100), (.163, .363, .741, .892, .968, 1.100)), 'Underskirt': ((.055, .318, .559, .738, .895, .969, 1.084), (.055, .318, .738, .895, .969, 1.084))}; COLS = {'Overskirt': (27, 19), 'Panel': (6, 5), 'Hem': (18, 14)}
def shelf(points, col):
    """LOD0's shelf between the two skirts, with the overskirt's chosen columns: without it one looks up between them and through her. (A strip drawn to the underskirt's own ring stood before the panel as dark teeth.)"""
    X = g['v'][g['part'] == list(N).index('Overskirt_shelf')]; assert len(X) == 96; o, i_ = X[:48], X[48:]; assert np.hypot(o[:, 0], o[:, 1] + .02).min() > .15 and np.linalg.norm(o - i_, axis=1).max() < .12, np.linalg.norm(o - i_, axis=1).max()
    c = np.unique(np.clip(col, 2, 49)) - 2; d, k = cKDTree(points).query(np.r_[o[c], i_[c]] @ C.T); assert d.max() < 1e-4; m = len(c); q = np.array([t for a in range(m - 1) for t in ((k[a], k[a + 1], k[m + a + 1]), (k[a], k[m + a + 1], k[m + a]))]); T = points[q]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); return q if n[:, 1].sum() < 0 else q[:, ::-1]
def cloth(points, n, lv):
    X = np.unique(np.round(g['v'][g['part'] == list(N).index(n)], 5), axis=0); a = np.arctan2(X[:, 0], -(X[:, 1] + .02)); tree = cKDTree(points); at = lambda r: tree.query(X[r] @ C.T); q, t = [], []
    def quad(lo, hi, m, turn=()):
        for k in range(m):
            for tri in ((lo[k], lo[(k + 1) % len(lo)], hi[(k + 1) % len(hi)]), (lo[k], hi[(k + 1) % len(hi)], hi[k])):
                q.append(tri)
                if k in turn: t.append(tri)
    if n == 'Overskirt':
        V0 = g['v'][g['part'] == list(N).index(n)].reshape(-1, 52, 3); hz = V0[..., 2].mean(1); assert np.abs(np.diff(hz)).min() > .01, hz; col = np.unique(np.linspace(0, 51, COLS[n][lv - 1]).round().astype(int)); m = len(col) - 1; R = []
        for z in CLOTH[n][lv - 1]: d, i = tree.query(V0[np.abs(hz - z).argmin()][col] @ C.T); assert d.max() < 1e-4; R.append(i)
        edge = 3; low = shelf(points, col)
        for k in range(len(R) - 1): quad(R[k], R[k + 1], m, range(m) if k == 0 else [*range(edge), *range(m - edge, m)])      # inside: the lowest band and the cloth beside the slit
    else:
        zs = CLOTH[n][lv - 1]; row = lambda z: (lambda r: r[np.argsort(a[r])])(np.flatnonzero(np.abs(X[:, 2] - z) < .035 if z < .1 else np.abs(X[:, 2] - z) < .004)); hem, ring = row(zs[0]), row(zs[1]); assert len(hem) == len(ring) == 40, (len(hem), len(ring)); p_ = [row(z) for z in zs[2:]]; assert all(len(x) == 10 for x in p_), [len(x) for x in p_]
        ends = [int(np.abs(a[ring] - a[p_[0]][e]).argmin()) for e in (0, 9)]; pc = np.linspace(0, 9, COLS['Panel'][lv - 1]).round().astype(int); front = ends[0] + pc; assert ends[1] - ends[0] == 9, ends
        rest = np.linspace(ends[1], ends[0] + 40, COLS['Hem'][lv - 1] - len(pc) + 2).round().astype(int)[1:-1] % 40; col = np.r_[front, rest]; G = [at(x)[1] for x in (hem[col], ring[col])]; quad(G[0], G[1], len(col), range(len(col))); P_ = [G[1][:len(pc)]] + [at(x[pc])[1] for x in p_]
        for k in range(len(P_) - 1): quad(P_[k], P_[k + 1], len(pc) - 1)
    q, t = np.array(q), np.array(t); T = points[q]; nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); c = T.mean(1) - [0, 0, .02]; c[:, 1] = 0
    if (nn * c).sum() < 0: q, t = q[:, ::-1], t[:, ::-1]
    return q, np.vstack([t[:, ::-1], low]) if n == 'Overskirt' else t[:, ::-1]


def held(points, faces, target, border, seen):
    used, local = np.unique(faces, return_inverse=True); fm = local.reshape(-1, 3).astype(np.int32); q = {}
    if seen: X = points[used]; w = np.ones(len(X)); w[(X[:, 1] > 1.555) & (X[:, 1] < 1.70) & (X[:, 2] > .055) & (np.abs(X[:, 0]) < .075)] = float(seen); w[(X[:, 1] > 1.36) & (X[:, 1] < 1.555)] = 2.5; w = np.where((X[:, 1] > .8) & (X[:, 2] > .05) & (np.abs(X[:, 0]) < .06), float(seen), 1.) if seen > 9 else w; q = {'v_scalar_array': w}      # eyes, nose, mouth, chin
    m = pymeshlab.MeshSet(); m.add_mesh(pymeshlab.Mesh(vertex_matrix=points[used], face_matrix=fm, **q)); m.meshing_decimation_quadric_edge_collapse(targetfacenum=target, qualitythr=.3, preserveboundary=False, boundaryweight=max(border, .01), optimalplacement=False, preservenormal=True, planarquadric=True, qualityweight=bool(seen)); r = m.current_mesh()
    d, i = cKDTree(points[used]).query(r.vertex_matrix()); assert d.max() < 1e-9; return used[i][r.face_matrix().astype(np.int64)]


def collapse(points, faces, target, weight=0.0):
    ratio = target / len(faces); lv = 2 if ratio < .12 else 1 if ratio < .30 else 0      # LOD1 comes from the shared builder and never gets here
    if not lv: return plain(points, faces, target, weight)
    lab = label(points, faces); out = []; tw = TWIN
    for n in np.unique(lab):
        a, a3, hold, front = FAR.get(n, (0, 0, 0, 0)); a = (a, a3)[lv - 1]; q = faces[lab == n]; k = len(q)
        if not a or n in TWIN.values(): continue
        if n == 'Skin':
            global COVERED; COVERED = COVERED or covered(); q = q[COVERED.query(points[q].mean(1))[0] > 1e-4]
        if n in CLOTH: q, t = cloth(points, n, lv); out += [q, t]; print('FAR', lv + 1, n, k, '->', len(q), '+ inside', len(t)); continue
        if n.split('.')[0] in GRID: q = rings(points, n, GRID[n.split('.')[0]], lv)
        elif len(q) > a: q = held(points, q, a, hold, front) if hold or front else plain(points, q, a)
        out.append(q); print('FAR', lv + 1, n, k, '->', len(q))
        if n in INSIDE[lv - 1]: out.append(q[:, ::-1])
        if n in tw: out.append(q[:, ::-1]); print('FAR', lv + 1, tw[n], '->', len(q), 'turned round')
    r = np.vstack(out); print('LEVEL', lv + 1, 'triangles', len(r)); return r


def apart(x, corners, added):
    """Outer face and turned-round twin never share a vertex: their normals would cancel out (dark patches on the LOD3 arm bands)."""
    src = np.where(corners >= 0, corners, 0)
    for f, k in np.argwhere(corners < 0): src[f, k] = added[-corners[f, k] - 1][0]
    t = x[src]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; use = {}
    for f, k in np.ndindex(*corners.shape): use.setdefault(int(corners[f, k]), []).append((f, k))
    c = 0
    for r, u in use.items():
        q = np.array([n[f] for f, _ in u]); worst = np.unravel_index((q @ q.T).argmin(), (len(u), len(u)))
        if len(u) < 2 or q[worst[0]] @ q[worst[1]] > -.95: continue
        s_, uv_, fl = added[-r - 1] if r < 0 else (r, None, False); other = q @ q[worst[1]] > q @ q[worst[0]]; added.append((s_, uv_, fl)); c += 1
        for (f, k), o in zip(u, other):
            if o: corners[f, k] = -len(added)
    print('vertices split between outer face and twin', c); return corners, added


def own_normals(doc, binary, primitive, corners, added):
    """The coarse mesh gets normals of its own surface: LOD0's came from lids, lock sides and turned-in rims and left dark triangles in face, fringe and arm bands (the normal map cannot turn them back that far)."""
    corners, added = apart(b.floats(doc, binary, primitive['attributes']['POSITION']), np.array(corners), list(added))
    out = SUBSET(doc, binary, primitive, corners, added); a = out['attributes']; x = b.floats(doc, binary, a['POSITION']); f = b.source_faces(doc, binary, out); n = np.cross(x[f[:, 1]] - x[f[:, 0]], x[f[:, 2]] - x[f[:, 0]]); own = np.zeros_like(x, dtype=float); e = [x[f[:, (k + 1) % 3]] - x[f[:, k]] for k in range(3)]; e = [q / np.maximum(np.linalg.norm(q, axis=1), 1e-9)[:, None] for q in e]; u = n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    for k in range(3): np.add.at(own, f[:, k], u * np.arccos(np.clip(-(e[k] * e[k - 1]).sum(1), -1, 1))[:, None])      # by the angle at the corner
    _, at = np.unique(np.round(x, 5), axis=0, return_inverse=True); at = at.ravel(); order = np.argsort(at); cut = np.flatnonzero(np.diff(at[order])) + 1; unit = own / np.maximum(np.linalg.norm(own, axis=1), 1e-12)[:, None]; new = own.copy()
    for g_ in np.split(order, cut):
        if len(g_) > 1: new[g_] = ((unit[g_] @ unit[g_].T) > .35).astype(float) @ own[g_]
    l = np.linalg.norm(new, axis=1); old = b.floats(doc, binary, a['NORMAL']); new = np.where(l[:, None] > 1e-6, new / np.maximum(l, 1e-12)[:, None], old).astype(np.float32); src = {k: v for k, v in doc['accessors'][a['NORMAL']].items() if k in ('componentType', 'type', 'count')}; a['NORMAL'] = b.append_accessor(doc, binary, src, new.tobytes()); return out
SUBSET = b.subset_primitive


if __name__ == '__main__': b.collapse = collapse; b.subset_primitive = own_normals; b.main()
