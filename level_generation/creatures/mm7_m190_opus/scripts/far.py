"""Step 8: far.py <lods.glb> <out.glb>: LOD2 and LOD3 made here, in place of the shared collapse. Run with lod_repair_claude/venv/bin/python.
Shape: rims, belt, bracers, skirts, collar and boot shafts are rebuilt from chosen rings of LOD0's own grids, so they stay closed; everything else has its own triangle budget. Only LOD0 vertices.
Texture: one set per level with its own UVs (xatlas); every texel reads the nearest point of LOD0 on the SAME part that faces the same way, so no part takes another's paint."""
import copy, json, sys
from pathlib import Path
import numpy as np, pymeshlab, xatlas
from PIL import Image
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
from build_actor_lods import append_accessor, read_glb, write_glb
from splice_lods import compact
from transfer_textures import closest_on_triangles, frame, image, material_maps, normalize, rasterize, sample
g = np.load(P / 'work/rig.npz'); V, F, CN, W = g['v'] + np.load(P / 'work/tuck.npy'), g['f'], g['cn'].copy(), g['w']; fl = np.linalg.norm(CN, axis=2).min(1) < .99; q = np.cross(V[F[fl, 1]] - V[F[fl, 0]], V[F[fl, 2]] - V[F[fl, 0]]); CN[fl] = (q / np.linalg.norm(q, axis=1)[:, None])[:, None]  # a mail sliver of .35 mm2 whose two sides cancel
NM = [str(x) for x in g['parts']]; PT = g['part']; FP = PT[F[:, 0]]; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); FN = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); base = lambda n: n.split('.')[0] + n.split('.')[1][1:] if '.' in n else n
# rings: part -> columns of LOD0's grid, closed at the first / last row, then LOD2 and LOD3 as (columns kept: every n-th or a list, rows)
GRID = {'Belt': (18, 0, 0, (2, (0, 1, 2, 3)), (2, (0, 1, 2))), 'Boot': (10, 0, 0, (1, (0, 2, 7, 8)), (2, (0, 2, 7, 8))), 'Boot_rim': (14, 0, 1, (2, (0, 1, 2, 4)), (2, (0, 2, 4))), 'Bracer': (12, 0, 0, (2, (2, 3)), (2, (2, 3))), 'Bracer_low': (12, 0, 1, (2, (0, 1, 2, 3)), (2, (1, 2, 3))), 'Bracer_top': (12, 0, 1, (2, (0, 1, 2, 3)), (2, (1, 2, 3))),
        'Helm_rim': (20, 1, 0, (2, (0, 3, 4, 6)), (2, (0, 3, 4, 6))), 'Horn_ring': (10, 0, 0, (2, (0, 1, 2, 3)), (2, (1, 2))), 'Spike_ring': (10, 0, 0, (2, (0, 1, 3)), (2, (0, 3))), 'Bead': (7, 0, 1, ((0, 2, 3, 5), (0, 1, 3, 4)), ((0, 2, 4), (1, 3))), 'Collar': (22, 1, 0, (2, (0, 3, 5, 7, 9, 10)), (2, (0, 4, 7, 9))), 'Mailskirt': (36, 0, 0, (3, (0, 2, 3, 4)), (3, (0, 3, 4))),
        'Horn': (8, 0, 1, (2, (0, 2, 4, 6, 8)), (2, (0, 3, 6, 8))), 'Helm': (20, 0, 1, (2, (0, 1, 2, 3, 4, 6)), (2, (0, 2, 3, 5))), 'Pauldron': (16, 1, 0, (2, (0, 1, 2, 3, 5, 8)), (2, (0, 2, 5, 8))), 'Spike': (8, 0, 1, (2, (0, 1, 2)), (2, (0, 2))), 'Moustache': (7, 1, 1, ((0, 2, 4, 5), (0, 3, 6, 8)), ((0, 2, 4), (0, 3, 6, 8))), 'Boot_sole': (16, 1, 1, (2, (0, 1, 2)), ((0, 3, 5, 8, 11, 13), (0, 1, 2)))}
BUD = dict(Skin=(170, 140), Eye=(10, 6), Beard=(154, 93), Moustache=(36, 22), Braid=(40, 26), Tuft=(14, 8), Hair=(58, 32), Helm=(80, 50), Horn=(46, 30), Spike=(12, 8), Pauldron=(80, 50), Plate_front=(110, 62), Plate_back=(60, 36), Mail=(184, 110), Breeches=(24, 14), Legs=(80, 46), Arm=(32, 18), Hand=(66, 36), Boot_foot=(80, 48), Boot_sole=(26, 16), Strap0=(10, 0), Strap1=(10, 0), Buckle=(16, 8), Buckle_pin=(0, 0), Belt_loop=(0, 0))
BUD.update(json.loads((P / 'scripts/far.json').read_text()).get('budget', {}) if (P / 'scripts/far.json').exists() else {}); TWIN = json.loads((P / 'scripts/far.json').read_text()).get('twins', [[], []]) if (P / 'scripts/far.json').exists() else [[], []]
strip = lambda a, b: [t for i in range(len(a)) for t in ((a[i], a[(i + 1) % len(a)], b[i]), (a[(i + 1) % len(a)], b[(i + 1) % len(a)], b[i]))]
def sense(v0, S, r):
    """Winding of LOD0's own faces between rows r and r + 1. (Guessing it from the nearest faces turned whole bands over: outside and lining lie 5 mm apart.)"""
    q = F[(F >= v0 + r * S).all(1) & (F < v0 + (r + 2) * S).all(1)] - v0 - r * S; q = q[(q // S).min(1) != (q // S).max(1)]; n = 0  # without the caps, which run the other way
    for t in q.tolist():
        for a, b in zip(t, t[1:] + t[:1]): n += (a < S and b < S) * ((b - a) % S == 1) - (a < S and b < S) * ((a - b) % S == 1)
    assert n, (v0, S, r); return n > 0
def rings(pid, S, lo, hi, plan):
    v0 = np.flatnonzero(PT == pid)[0]; cols, rows = plan; cols = range(0, S, cols) if isinstance(cols, int) else cols; R = [[v0 + r * S + i for i in cols] for r in rows]; out = []
    for k in range(len(rows) - 1): f = np.array(strip(R[k], R[k + 1])); out.append(f if sense(v0, S, rows[k]) else f[:, ::-1])
    fan = lambda x: np.array([(x[0], x[i], x[i + 1]) for i in range(1, len(x) - 1)])
    if lo: f = fan(R[0]); out.append(f[:, ::-1] if sense(v0, S, rows[0]) else f)
    if hi: f = fan(R[-1]); out.append(f if sense(v0, S, rows[-2]) else f[:, ::-1])
    return np.vstack(out)
def rags(pid, lv):
    """The torn hem keeps its tips and notches: 48 columns, even ones are tips, on a coarser upper edge."""
    v0 = np.flatnonzero(PT == pid)[0]; at = lambda r, i: v0 + r * 48 + i % 48; st = 2 if lv == 0 else 4; out = []
    for up, ok in ((0, sense(v0, 48, 0)), (4, not sense(v0, 48, 3))):
        f = []
        for i in range(0, 48, st): a, b, a1, b1, m = at(up, i), at(2, i), at(up, i + st), at(2, i + st), at(2, i + st // 2 + (1 if lv else 0)); f += [(a, m, b), (a, a1, m), (a1, b1, m)]
        out.append(np.array(f) if ok else np.array(f)[:, ::-1])
    f = np.array(strip([at(4, i) for i in range(0, 48, 4)], [at(5, i) for i in range(0, 48, 4)])); out += [f if sense(v0, 48, 4) else f[:, ::-1]]; return np.vstack(out)
def buckle(pid, lv):
    """A frame of eight stations with five vertices each: its front band (LOD3) or front, outer and inner band (LOD2)."""
    v = np.flatnonzero(PT == pid).reshape(8, 5); X = V[v]; c = X.reshape(-1, 3).mean(0); r = np.linalg.norm((X - c)[..., [0, 2]], axis=2); o, i, b = r.argmax(1), r.argmin(1), X[..., 1].argmax(1); k = np.arange(8); O, I, B = v[k, o].tolist(), v[k, i].tolist(), v[k, b].tolist(); f = np.array(strip(O, I) + (strip(B, O) if lv == 0 else [])); q = strip(O, I)[0]; n = np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]]); return f if n[1] < 0 else f[:, ::-1]
def quality(pts, fm, n):
    """Where triangles must stay: the front of the face and the eyes' surroundings, finger ends, the tips of locks and horns."""
    q = np.ones(len(pts))
    if n == 'Skin': q += 9 * ((pts[:, 1] < -.055) & (pts[:, 2] > 1.10)) + 8 * ((np.abs(np.abs(pts[:, 0]) - .034) < .024) & (np.abs(pts[:, 2] - 1.16) < .016) & (pts[:, 1] < -.08))
    if n == 'Hand': q += 5 * (pts[:, 2] < .55)
    if n == 'Boot_foot': q += 4 * (pts[:, 1] < -.06) + 8 * ((pts[:, 1] > -.06) & (pts[:, 2] > .088))      # toes, and the throat and heel that stand up into the shaft
    if n in ('Beard', 'Hair', 'Tuft'): e = np.bincount(fm.ravel(), minlength=len(pts)); q += 6 * (e <= 4)
    return q
FREE = ('Skin', 'Mail', 'Legs')                             # hidden faces were cut out of these: hundreds of open edges that no view shows, not worth holding
def outer(own, name):
    """Outer shell only of the steel plates (the reduced plates get reversed twins as their inside)."""
    n = base(name)
    if n not in ('Plate_front', 'Plate_back'): return own
    c = V[F[own]].mean(1); d = c * [1, 1, 0] if n != 'Pauldron' else c - [.2 if name.endswith('L') else -.2, .01, .90]; f = FN[own] / np.linalg.norm(FN[own], axis=1)[:, None]; return own[(f * d / np.linalg.norm(d, axis=1)[:, None]).sum(1) > -.1]
def collapse(own, t, n):
    if t >= len(own): return F[own]
    X = np.unique(V[F[own]].reshape(-1, 3).round(6), axis=0); tr = cKDTree(X); fm = tr.query(V[F[own]].reshape(-1, 3))[1].reshape(-1, 3); ok = (fm[:, 0] != fm[:, 1]) & (fm[:, 1] != fm[:, 2]) & (fm[:, 0] != fm[:, 2]); m = pymeshlab.MeshSet(); m.add_mesh(pymeshlab.Mesh(vertex_matrix=X, face_matrix=fm[ok].astype(np.int32), v_scalar_array=quality(X, fm, n)))
    m.meshing_decimation_quadric_edge_collapse(targetfacenum=int(t), qualitythr=.3, preserveboundary=n not in FREE, boundaryweight=.3 if n in FREE else 3., optimalplacement=False, preservenormal=True, planarquadric=True, qualityweight=True); r = m.current_mesh(); vv = np.unique(F[own]); d, i = cKDTree(V[vv]).query(r.vertex_matrix()); assert d.max() < 1e-5, d.max(); return vv[i][r.face_matrix().astype(int)]
# ---- lofts: cuirass, shirt, sleeves and upper arms as new closed bands. Their points are hits of rays from outside on LOD0 (or its nearest point), with the weights of that place.
NV, NW, NP = [], [], []; HULL = {}
def surf(*names):
    k = names
    if k not in HULL: own = np.concatenate([outer(np.flatnonzero(FP == NM.index(n)), n) for n in names]); HULL[k] = own
    return HULL[k]
def cast(own, c, d, reach=.45):
    """c: point on the axis, d: unit direction outwards -> outermost hit (point, face, weights of its corners, True) or the nearest place (.., False)"""
    A, B, D = V[F[own, 0]], V[F[own, 1]], V[F[own, 2]]; o = c + d * reach; e1, e2 = B - A, D - A; h = np.cross(-d, e2); q = (e1 * h).sum(1); ok = np.abs(q) > 1e-12; q = np.where(ok, q, 1); t = o - A; u = (t * h).sum(1) / q; w = np.cross(t, e1); v = (w @ -d) / q; l = (e2 * w).sum(1) / q; ok &= (u >= -1e-4) & (v >= -1e-4) & (u + v <= 1.0001) & (l > 0) & (l < reach)
    if ok.any(): i = np.flatnonzero(ok)[l[ok].argmin()]; b = np.array([1 - u[i] - v[i], u[i], v[i]]); return own[i], b, True
    return None
def near(own, x): D, b = closest_on_triangles(x[None], V[F[own, 0]][None], V[F[own, 1]][None], V[F[own, 2]][None]); i = D[0].argmin(); return own[i], b[0, i], False
def put(pid, face, b, inset, d): NV.append((b[:, None] * V[F[face]]).sum(0) - d * inset); NW.append((b[:, None] * W[F[face]]).sum(0)); NP.append(pid); return len(V) + len(NV) - 1
def band(rows, closed, outside=True):
    f = []
    for a, b in zip(rows, rows[1:]):
        n = len(a); m = n if closed else n - 1
        for i in range(m): j = (i + 1) % n; f += [(a[i], b[j], b[i]), (a[i], a[j], b[j])] if (i % 2) else [(a[i], a[j], b[i]), (a[j], b[j], b[i])]
    f = np.array(f); return f if outside else f[:, ::-1]
def plate(name, cols, zs):
    """angles run along each height's real width, so the bands follow neck and arm holes; the last row sits on the upper edge"""
    pid = NM.index(name); own = surf(name); X = V[np.unique(F[own])]; sg = -1 if 'front' in name else 1; ang = np.arctan2(X[:, 0], sg * X[:, 1]); rows = []
    for z in zs:
        m = np.abs(X[:, 2] - z) < .022; lo, hi = ang[m].min(), ang[m].max(); row = []
        for j, a in enumerate(np.linspace(lo * .985, hi * .985, cols)): d = np.array([np.sin(a), sg * np.cos(a), 0]); c = np.array([0, 0, z]); h = cast(own, c, d) or near(own, c + d * np.median(np.linalg.norm(X[m][:, :2], axis=1))); row.append(put(pid, h[0], h[1], .015 if z == zs[0] or j in (0, cols - 1) else 0, d))      # hem and side edges close on the shirt: from below one looked into the plate
        rows.append(row)
    q = band(rows, False); Q = np.array(NV)[q - len(V)]; return q if (np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]) * Q.mean(1) * [1, 1, 0]).sum() > 0 else q[:, ::-1]
def shirt(cols, zs):
    pid = NM.index('Mail'); own = surf('Mail'); hard = surf('Plate_front', 'Plate_back'); own = own[np.abs(V[F[own]].mean(1)[:, 0]) < .20]; rows = []
    for z in zs:
        row = []
        for a in np.arange(cols) / cols * 2 * np.pi: d = np.array([np.sin(a), -np.cos(a), 0]); c = np.array([0, 0, z]); h = cast(own, c, d); k = cast(hard, c, d); at = lambda q: float(((q[1][:, None] * V[F[q[0]]]).sum(0) - c) @ d); q, inset = (k, .016) if k and (not h or at(h) > at(k) - .016) else (h, .003) if h else (near(own, c + d * .17), .003); row.append(put(pid, q[0], q[1], inset, d))
        rows.append(row)
    f = band(rows, True); t = rows[-1]; return np.vstack([f, [(t[0], t[i], t[i + 1]) for i in range(1, cols - 1)]])
JN = [str(x) for x in g['names']]; JP = lambda n: g['pos'][JN.index(n)]
def tube(name, side, cols, ts, lining=False):
    """sleeve (part Mail) or upper arm: rows along shoulder - elbow; the last row of a sleeve is its real hem"""
    pid = NM.index(name if name == 'Mail' else f'Arm.{side}'); sh, el = JP(f'B_{side}_UpperArm'), JP(f'B_{side}_Forearm'); ax = (el - sh) / np.linalg.norm(el - sh); own = surf(NM[pid]); cen = V[F[own]].mean(1)
    if name == 'Mail': t = (cen - sh) @ ax; own = own[(cen[:, 0] * (1 if side == 'L' else -1) > .155) & (t > -.03) & (((cen - sh - np.outer(t, ax)) * FN[own]).sum(1) > 0)]
    X = V[np.unique(F[own])]; t = (X - sh) @ ax; f_ = np.cross(ax, [0, 1, 0]); f_ /= np.linalg.norm(f_); g_ = np.cross(ax, f_); r = X - sh - np.outer(t, ax); ang = np.arctan2(r @ g_, r @ f_); lo, hi = np.percentile(t, 1), t.max(); rows = []; mid = lambda y: r[np.abs(t - y) < .03].mean(0) if (np.abs(t - y) < .03).sum() > 4 else r.mean(0)
    for k, u in enumerate(ts):
        row = []
        for a in np.arange(cols) / cols * 2 * np.pi:
            d = np.cos(a) * f_ + np.sin(a) * g_; top = t[np.abs((ang - a + np.pi) % (2 * np.pi) - np.pi) < .5].max() if name == 'Mail' else hi; y = lo + u * (top - .003 - lo); c = sh + ax * y + mid(y) * .8; h = cast(own, c, d, .2) or near(own, c + d * .09); row.append(put(pid, h[0], h[1], 0, d))
        rows.append(row)
    if lining: rows.append([put(pid, *near(own, NV[i - len(V)])[:2], .014, normalize(np.array(NV[i - len(V)]) - sh - ax * ((NV[i - len(V)] - sh) @ ax))) for i in rows[-1]])
    q = band(rows, True); P_ = lambda i: NV[i - len(V)]; n = sum(np.cross(np.array(P_(q[i, 1])) - P_(q[i, 0]), np.array(P_(q[i, 2])) - P_(q[i, 0])) @ (np.array(P_(q[i, 0])) - sh - ax * ((np.array(P_(q[i, 0])) - sh) @ ax)) for i in range(cols * 2)); return q if n > 0 else q[:, ::-1]
def legs(cols, zs):
    pid = NM.index('Legs'); al = surf('Legs'); out = []
    for sg in (-1, 1):
        lab = np.concatenate([own_leg(al)[sg]]); X = V[np.unique(F[lab])]; rows = []
        for z in zs:
            m = np.abs(X[:, 2] - z) < .03; q = X[m]; c = np.r_[(q[:, :2].min(0) + q[:, :2].max(0)) / 2, z]; rad = np.median(np.linalg.norm(q[:, :2] - c[:2], axis=1)); row = []
            for a in np.arange(cols) / cols * 2 * np.pi: d = np.array([np.sin(a), -np.cos(a), 0]); h = cast(lab, c, d, .2) or near(lab, c + d * rad); row.append(put(pid, h[0], h[1], 0, d))
            rows.append(row)
        out.append(band(rows, True))
    return np.vstack(out)
def own_leg(al):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    q = np.unique(V[F[al]].reshape(-1, 3).round(6), axis=0, return_inverse=True)[1].reshape(-1, 3); k = connected_components(coo_matrix((np.ones(2 * len(q)), (np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 2]])), shape=(q.max() + 1,) * 2), directed=False)[1][q[:, 0]]; side = np.zeros(len(al), int)
    for j in np.unique(k): side[k == j] = np.sign(V[F[al[k == j]]][..., 0].mean())
    return {-1: al[side < 0], 1: al[side > 0]}
LOFT = [dict(Plate_front=lambda: plate('Plate_front', 9, (.746, .785, .825, .88, .945, 1.008)), Plate_back=lambda: plate('Plate_back', 8, (.745, .80, .87, .94, 1.01)), Mail=lambda: np.vstack([shirt(12, (.690, .755, .84, .925, .985, 1.035))] + [tube('Mail', s, 8, (0, .55, 1), True) for s in 'LR']), Arm=lambda s: tube('Arm', s, 7, (0, .4, .7, 1)), Legs=lambda: legs(7, (.315, .37, .43, .48, .515))),
        dict(Plate_front=lambda: plate('Plate_front', 7, (.746, .815, .90, 1.008)), Plate_back=lambda: plate('Plate_back', 7, (.745, .84, .94, 1.01)), Mail=lambda: np.vstack([shirt(10, (.690, .80, .92, 1.035))] + [tube('Mail', s, 6, (0, 1), True) for s in 'LR']), Arm=lambda s: tube('Arm', s, 6, (0, .5, 1)), Legs=lambda: legs(6, (.315, .42, .515)))]
def strand(pid, lv):
    """Plait, bead and tuft as closed pieces with four (LOD2) or three sides (LOD3) that reach into each other (a free collapse left torn scraps beside the beard)."""
    n = base(NM[pid]); v = np.flatnonzero(PT == pid); X = V[v]; K = 4 - lv; k_ = 1 if lv else .87
    if n == 'Tuft': top, tip = X[:, 2].max(), v[X[:, 2].argmin()]; rows = [v[X[:, 2] > top - .012], v[np.abs(X[:, 2] - (top - .036)) < .009]]; grow = (1.1, 1.25)
    else: k = {'Braid': 5, 'Bead': 7}[n]; G = v.reshape(-1, k); rows = [G[i] for i in (((0, 5, 10, 15, 20, 26) if lv else (0, 4, 8, 12, 16, 19, 23, 26)) if n == 'Braid' else (0, 4))]; grow = (1.35,) * len(rows) if n == 'Braid' else (1.3,) * 2
    c = np.array([V[x].mean(0) for x in rows]); rad = np.array([np.linalg.norm(V[x] - c_, axis=1).mean() for x, c_ in zip(rows, c)]); rad = np.maximum(rad, np.median(rad)) if n == 'Braid' else rad; ax = normalize(np.gradient(c, axis=0)); R = []
    if n == 'Braid': c[-1] += normalize((c[-1] - c[-2])[None])[0] * .004                      # its end lies inside the bead
    if n == 'Tuft': c[0, 2] += .006                                                            # and the tuft's upper end too
    for x, c_, r_, a_, g_ in zip(rows, c, rad, ax, grow):
        f_ = np.array([.25 * np.sign(c_[0]), -1., 0]); f_ = normalize((f_ - a_ * (f_ @ a_))[None])[0]; q = np.cross(a_, f_); R.append([len(V) + len(NV) + i for i in range(K)])
        for t in np.arange(K) * 2 * np.pi / K: NV.append(c_ + (f_ * np.cos(t) + q * np.sin(t)) * r_ * g_ * k_); NW.append(W[x].mean(0)); NP.append(pid)
    out = [np.array(strip(a, b)) for a, b in zip(R, R[1:])]
    if n == 'Tuft': NV.append(V[tip].copy()); NW.append(W[tip]); NP.append(pid); t = len(V) + len(NV) - 1; out.append(np.array([(R[-1][i], R[-1][(i + 1) % K], t) for i in range(K)]))
    if n == 'Bead': out += [np.array([(x[0], x[i], x[i + 1]) for i in range(1, K - 1)]) for x in (R[0], R[-1])]
    f = np.vstack(out); A = np.vstack([V, *NV]); T = A[f]; m = T.mean(1); ctr = c[np.linalg.norm(m[:, None] - c[None], axis=2).argmin(1)] if n != 'Bead' else c.mean(0); o = (np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) * (m - ctr)).sum(1) > 0; f[~o] = f[~o][:, ::-1]; return f
def shape(lv):
    out, own_, n_ = [], [], {}
    for pid, name in enumerate(NM):
        n = base(name); own = np.flatnonzero(FP == pid)
        f = (LOFT[lv][n](name[-1]) if n == 'Arm' else LOFT[lv][n]()) if n in LOFT[lv] else strand(pid, lv) if n in ('Braid', 'Bead', 'Tuft') else rags(pid, lv) if n == 'Rags' else buckle(pid, lv) if n == 'Buckle' else rings(pid, *GRID[n][:3], GRID[n][3 + lv]) if n in GRID else collapse(outer(own, name), BUD[n][lv], n) if BUD[n][lv] else np.zeros((0, 3), int)
        f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; n_[name] = len(f); out.append(f); own_.append(np.full(len(f), pid))
    return np.vstack(out), np.concatenate(own_), n_
def unwrap(f, pid, size):
    """Parts laid apart and scaled by how much one looks at them, then one atlas."""
    pos, idx = [], []; k = 0
    for i, p in enumerate(np.unique(pid)): t = f[pid == p]; u, inv = np.unique(V[t].reshape(-1, 3).round(6), axis=0, return_inverse=True); n = base(NM[p]); s = dict(Skin=1.9, Eye=2.2, Beard=1.25, Moustache=1.5, Helm=1.25, Helm_rim=1.25, Hand=1.2, Legs=.8, Breeches=.6, Boot_sole=.6).get(n, 1.); pos.append(u * s + [i * 4., 0, 0]); idx.append(inv.reshape(-1, 3) + k); k += len(u)
    order = np.concatenate([np.flatnonzero(pid == p) for p in np.unique(pid)]); a = xatlas.Atlas(); a.add_mesh(np.vstack(pos).astype('f4'), np.vstack(idx).astype('u4')); c = xatlas.ChartOptions(); c.max_cost = 8.; c.normal_deviation_weight = 1.; o = xatlas.PackOptions(); o.resolution = size; o.padding = 3; o.bilinear = True; o.rotate_charts = True; a.generate(chart_options=c, pack_options=o); _, ind, uv = a[0]; r = np.zeros((len(f), 3, 2)); r[order] = uv[ind.reshape(-1, 3)]; print('  charts', a.chart_count, 'atlas', a.width, a.height); return r
src, out = map(Path, sys.argv[1:3]); doc, binary = read_glb(src); binary = bytearray(binary); MESH = {m['name']: i for i, m in enumerate(doc['meshes'])}; L0 = doc['meshes'][MESH['M190']]; SETS = []
for s, p in zip(('Body', 'Head'), L0['primitives']):
    m = doc['materials'][p['material']]; i = material_maps(m); q = np.load(P / f'work/geo_{s}.npz'); SETS.append(dict(maps={k: image(doc, binary, x, 'RGBA' if k == 'mask' else 'RGB') for k, x in i.items()}, fid=q['fid'], uv=q['uv'] * [1, -1] + [0, 1]))
UV0 = np.zeros((len(F), 3, 2)); SET = np.zeros(len(F), int)
for k, s in enumerate(SETS): UV0[s['fid']] = s['uv']; SET[s['fid']] = k
unit = normalize(FN)
def bake(f, pid, uv, nrm, size):
    S = size * 2; t, tx, ty, w = rasterize(uv, S); A = {n: np.zeros((S, S, 4 if n == 'mask' else 3), 'f4') for n in SETS[0]['maps']}; full = np.zeros((S, S), bool); X = V[f]; far_ = []
    for p in np.unique(pid):
        ok = np.flatnonzero(FP == p); nr = cKDTree(V[F[ok]].mean(1)); at = np.flatnonzero(pid[t] == p); k = SET[ok[0]]; M = SETS[k]['maps']
        for s in range(0, len(at), 20000):
            r = at[s:s + 20000]; tt, x, y, wb = t[r], tx[r], ty[r], w[r]; pt = (wb[:, :, None] * X[tt]).sum(1); nl = normalize((wb[:, :, None] * nrm[tt]).sum(1)); j = ok[nr.query(pt, k=min(24, len(ok)))[1].reshape(len(pt), -1)]; D, B = closest_on_triangles(pt, V[F[j, 0]], V[F[j, 1]], V[F[j, 2]]); D = D + np.where((unit[j] * nl[:, None]).sum(-1) < 0, .05, 0); h = D.argmin(1); z = np.arange(len(pt)); j, wo = j[z, h], B[z, h]; far_.append(D[z, h]); uo = (wo[:, :, None] * UV0[j]).sum(1); full[y, x] = 1
            for n, m in M.items():
                if n != 'normal': A[n][y, x] = sample(m, uo, nearest=n == 'mask')
            sh = normalize((wo[:, :, None] * CN[j]).sum(1)); v = V[F[j]]; u = UV0[j]; t0, b0 = frame(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0], u[:, 1] - u[:, 0], u[:, 2] - u[:, 0], sh); xy = sample(M['normal'], uo)[:, :2] / 127.5 - 1; want = normalize(t0 * xy[:, :1] - b0 * xy[:, 1:] + sh * np.sqrt(np.maximum(1 - (xy ** 2).sum(-1), 0))[:, None])
            T = X[tt]; lu = uv[tt]; t1, b1 = frame(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0], lu[:, 1] - lu[:, 0], lu[:, 2] - lu[:, 0], nl); e = np.linalg.solve(np.stack([t1, -b1, nl], -1) + np.eye(3) * 1e-9, want[:, :, None])[:, :, 0]; e[:, 2] = np.maximum(e[:, 2], .35); A['normal'][y, x] = normalize(e) * 127.5 + 127.5
    iy, ix = distance_transform_edt(~full, return_distances=False, return_indices=True); e = np.concatenate(far_) * 1000; print('  read from', round(float(np.median(e)), 1), 'mm away, 95 %', round(float(np.percentile(e, 95)), 1), '| wrong side %.1f %%' % (100 * (e > 50).mean()), '| used %.2f' % full.mean()); R = {}
    for n, m in A.items(): m = m[iy, ix]; m = m[1::2, 1::2] if n == 'mask' else m.reshape(size, 2, size, 2, -1).mean((1, 3)); m = normalize(m / 127.5 - 1) * 127.5 + 127.5 if n == 'normal' else m; R[n] = np.clip(np.round(m), 0, 255).astype('u1')
    return R
def acc(x, comp, typ, mm=False):
    x = np.ascontiguousarray(x); a = dict(componentType=comp, count=len(x), type=typ); a.update(dict(min=x.min(0).tolist(), max=x.max(0).tolist()) if mm else {}); return append_accessor(doc, binary, a, x.tobytes())
CF = [[] for _ in range(len(V))]; [CF[v].append((i, k)) for i, t in enumerate(F) for k, v in enumerate(t)]
# ---- LOD1, the head only, on LOD0's own UVs: a collapse that knows the UV seams (the shared builder moved UVs over them and tore brows and moustache). Body and shadow stay the shared builder's.
OWN1 = ('Belt', 'Bracer', 'Boot')                          # body parts that take the own collapse too: the shared one slid their UVs out of the charts (dark smears)
def lod1():
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    tri = [[], []]; full = {'Skin': .66, 'Eye': 1., 'Moustache': 1., 'Beard': 1., 'Hair': .60, 'Braid': .54, 'Bead': 1., 'Tuft': 1., 'Belt': 1., 'Bracer': 1., 'Boot': .47}
    for pid, name in enumerate(NM):
        own = np.flatnonzero(FP == pid); k = SET[own[0]]; n = base(name)
        if k == 0 and n not in OWN1: continue
        X, inv = np.unique(V[F[own]].reshape(-1, 3).round(6), axis=0, return_inverse=True); fm = inv.reshape(-1, 3); ok = (fm[:, 0] != fm[:, 1]) & (fm[:, 1] != fm[:, 2]) & (fm[:, 0] != fm[:, 2]); own, fm = own[ok], fm[ok]; tgt = int(len(own) * full.get(n, .43))
        if tgt < len(own) and len(own) > 16:
            o = P / 'work/tmp/lod1part.obj'; Image.new('RGB', (8, 8)).save(P / 'work/tmp/lod1part.png'); (P / 'work/tmp/lod1part.mtl').write_text('newmtl a\nmap_Kd lod1part.png\n'); u_ = UV0[own].reshape(-1, 2); o.write_text('mtllib lod1part.mtl\n' + ''.join('v %.9g %.9g %.9g\n' % tuple(x) for x in X) + ''.join('vt %.9g %.9g\n' % tuple(x) for x in u_) + 'usemtl a\n' + ''.join('f %d/%d %d/%d %d/%d\n' % (x[0] + 1, 3 * i + 1, x[1] + 1, 3 * i + 2, x[2] + 1, 3 * i + 3) for i, x in enumerate(fm))); m = pymeshlab.MeshSet(); m.load_new_mesh(str(o)); m.meshing_decimation_quadric_edge_collapse_with_texture(targetfacenum=tgt, qualitythr=.3, extratcoordw=1., preserveboundary=True, boundaryweight=2., optimalplacement=False, preservenormal=True, planarquadric=True); r = m.current_mesh(); vv, ff, uu = r.vertex_matrix(), r.face_matrix(), r.wedge_tex_coord_matrix().reshape(-1, 3, 2)
        else: vv, ff, uu = X, fm, UV0[own]
        # LOD0's corners at each point, with their chart; a triangle takes the chart its three corners share, else the collapse's own UVs stay
        key = np.unique(np.c_[fm.ravel(), np.round(UV0[own].reshape(-1, 2), 6)], axis=0, return_inverse=True)[1].reshape(-1, 3); lab = connected_components(coo_matrix((np.ones(2 * len(key)), (np.r_[key[:, 0], key[:, 1]], np.r_[key[:, 1], key[:, 2]])), shape=(key.max() + 1,) * 2), directed=False)[1][key[:, 0]]; at_ = [[] for _ in X]; [at_[v].append((f, e)) for f, x in enumerate(fm.tolist()) for e, v in enumerate(x)]
        pid_ = cKDTree(X).query(vv[ff].reshape(-1, 3))[1].reshape(-1, 3); fn = normalize(np.cross(X[pid_[:, 1]] - X[pid_[:, 0]], X[pid_[:, 2]] - X[pid_[:, 0]])); rows = []
        for f, (x, u3) in enumerate(zip(pid_.tolist(), uu)):
            if len(set(x)) < 3: continue
            com = set.intersection(*[{lab[g_] for g_, _ in at_[v]} for v in x]); pick = []; best = None
            for l in com:
                one = [min(((np.abs(UV0[own[g_], e] - u3[k_]).sum(), g_, e) for g_, e in at_[v] if lab[g_] == l)) for k_, v in enumerate(x)]; tot_ = sum(o_[0] for o_ in one)
                if best is None or tot_ < best[0]: best = (tot_, one)
            seam[n] = seam.get(n, 0) + (best is None)
            for k_, v in enumerate(x):
                g_, e = max(at_[v], key=lambda y: CN[own[y[0]], y[1]] @ fn[f] - (0 if best is None else 3 * (y[0] != best[1][k_][1]) * (CN[own[y[0]], y[1]] @ CN[own[best[1][k_][1]], best[1][k_][2]] < .9))); uv_ = u3[k_] if best is None else UV0[own[best[1][k_][1]], best[1][k_][2]]; rows.append([F[own[g_], e], *CN[own[g_], e], *uv_])
        tri[k].append(np.array(rows))
    return np.vstack(tri[1]), np.vstack(tri[0])
def body1(own):
    """The shared builder's LOD1 of the body: OWN1's pieces out and ours in; every other corner takes LOD0's normal from its place in the atlas (the collapse had mixed the normals of front, edge and lining: dark belt, rims, mail hem)."""
    pr = doc['meshes'][MESH['M190_LOD1']]['primitives'][0]; dt = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}; wd = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
    def rd(i): a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; k_, t = wd[a['type']], np.dtype(dt[a['componentType']]); return np.ndarray((a['count'], k_), t, bytes(binary), v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k_), t.itemsize)).copy()
    A = {k_: rd(i) for k_, i in pr['attributes'].items()}; J_, Q_ = (np.hstack([A[n_ + str(e)] for e in (0, 1) if n_ + str(e) in A]) for n_ in ('JOINTS_', 'WEIGHTS_')); t_ = np.argsort(-Q_, 1)[:, :4]; A['JOINTS_0'], Q_ = np.take_along_axis(J_, t_, 1), np.take_along_axis(Q_, t_, 1); A['WEIGHTS_0'] = Q_ / Q_.sum(1, keepdims=True); f = rd(pr['indices']).reshape(-1, 3).astype(int); x = A['POSITION'].astype(float) @ C; u = A['TEXCOORD_0'].astype(float); o = np.flatnonzero(np.array(SET)[np.arange(len(F))] == 0); S = 12; b_ = np.array([(i, j, S - i - j) for i in range(S + 1) for j in range(S + 1 - i)]) / S
    pu, px, pn = (np.einsum('gk,fkc->fgc', b_, q_[o]).reshape(-1, q_.shape[2]) for q_ in (UV0, V[F], CN)); pn = normalize(pn); po = np.repeat(FP[o], len(b_)); tr = cKDTree(pu)
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    wl = np.unique(x.round(5), axis=0, return_inverse=True)[1].reshape(-1)[f]; m = wl.max() + 1; piece = connected_components(coo_matrix((np.ones(2 * len(f)), (np.r_[wl[:, 0], wl[:, 1]], np.r_[wl[:, 1], wl[:, 2]])), shape=(m, m)), directed=False)[1][wl[:, 0]]; vote = po[tr.query(u[f].mean(1))[1]]; lab = np.zeros(len(f), int)
    for q_ in np.unique(piece): m_ = piece == q_; lab[m_] = np.bincount(vote[m_]).argmax()
    keep = ~np.isin([base(NM[q_]) for q_ in lab], OWN1); f, lab = f[keep], lab[keep]; X = x[f]; fn = normalize(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])); cu = u[f] * .96 + u[f].mean(1, keepdims=True) * .04; d_, i = tr.query(cu.reshape(-1, 2), k=32); fr = np.repeat(fn, 3, 0); dot = (pn[i] * fr[:, None]).sum(-1)
    sc = d_ * 4 + np.linalg.norm(px[i] - X.reshape(-1, 1, 3), axis=2) + .03 * (dot < .15) + .002 * (1 - dot) + (po[i] != np.repeat(lab, 3)[:, None]) * .05; j = i[np.arange(len(i)), sc.argmin(1)]; new = pn[j]; bad = (new * fr).sum(1) < 0; new[bad] = fr[bad]; old = normalize((A['NORMAL'].astype(float) @ C)[f].reshape(-1, 3)); print('LOD1 body: corners', len(new), 'normals turned by more than 45 deg', int(((new * old).sum(1) < .7).sum()), 'own face normal', int(bad.sum()), 'pieces out', int((~keep).sum()), 'in', len(own) // 3)
    vi = own[:, 0].astype(int); return np.r_[X.reshape(-1, 3), V[vi]], np.r_[new, own[:, 1:4]], np.r_[u[f].reshape(-1, 2), own[:, 4:]], np.r_[A['JOINTS_0'][f].reshape(-1, 4), W4_[vi]], np.r_[A['WEIGHTS_0'][f].reshape(-1, 4), WV_[vi]]
OUTD = P / 'work/lod'; variants = doc['extensions']['KHR_materials_variants']['variants']; BODY = [m['material'] for m in L0['primitives'][0]['extensions']['KHR_materials_variants']['mappings']]
seam = {}; W4_ = np.argsort(-W, 1)[:, :4]; WV_ = np.take_along_axis(W, W4_, 1).astype('f4'); WV_[WV_ < .004] = 0; WV_ /= WV_.sum(1)[:, None]; W4_ = np.where(WV_ > 0, W4_, 0); n1 = 0
head1, own1 = lod1(); b1 = body1(own1); q = np.unique(np.c_[b1[0].round(6), b1[1].round(3), b1[2].round(6), b1[3], b1[4].round(4)], axis=0, return_index=True, return_inverse=True); i, inv = q[1], q[2].reshape(-1); at = dict(POSITION=acc((b1[0][i] @ C.T).astype('f4'), 5126, 'VEC3', True), NORMAL=acc((normalize(b1[1][i]) @ C.T).astype('f4'), 5126, 'VEC3'), TEXCOORD_0=acc(b1[2][i].astype('f4'), 5126, 'VEC2'), JOINTS_0=acc(b1[3][i].astype('u1'), 5121, 'VEC4'), WEIGHTS_0=acc((b1[4][i] / b1[4][i].sum(1, keepdims=True)).astype('f4'), 5126, 'VEC4')); idx = acc(inv.astype('<u2'), 5123, 'SCALAR'); pr = L0['primitives'][0]; doc['meshes'][MESH['M190_LOD1']]['primitives'][0] = dict(attributes=at, indices=idx, material=pr['material'], extensions=copy.deepcopy(pr['extensions']))
for k, c in ((1, head1),):
    key, inv = np.unique(np.c_[c[:, 0], c[:, 1:4].round(4), c[:, 4:].round(6)], axis=0, return_inverse=True); vi = key[:, 0].astype(int); at = dict(POSITION=acc((V[vi] @ C.T).astype('f4'), 5126, 'VEC3', True), NORMAL=acc((normalize(key[:, 1:4]) @ C.T).astype('f4'), 5126, 'VEC3'), TEXCOORD_0=acc(key[:, 4:].astype('f4'), 5126, 'VEC2'), JOINTS_0=acc(W4_[vi].astype('u1'), 5121, 'VEC4'), WEIGHTS_0=acc(WV_[vi], 5126, 'VEC4')); idx = acc(inv.reshape(-1).astype('<u2'), 5123, 'SCALAR'); n1 += len(c) // 3
    pr = L0['primitives'][k]; doc['meshes'][MESH['M190_LOD1']]['primitives'][k] = dict(attributes=at, indices=idx, material=pr['material'], extensions=copy.deepcopy(pr['extensions']))
n1 += doc['accessors'][doc['meshes'][MESH['M190_LOD1']]['primitives'][0]['indices']]['count'] // 3
print('LOD1', n1, 'triangles over a chart seam', {a_: b_ for a_, b_ in seam.items() if b_}); assert n1 <= 7000
for lv, size in ((0, 1024), (1, 512)):
    if lv == 0:                                            # what coarse rings open in motion and LOD0 closes (the see-through count misses it):
        for x in 'LR':                                     # the rim's lower inner ring goes into the boot shaft
            v = np.flatnonzero(PT == NM.index('Boot.' + x)); V[v[:10], 2] -= .010; v = np.flatnonzero(PT == NM.index(f'Boot.{x}_rim'))[:14]; c = V[v].mean(0); V[v] = c + (V[v] - c) * [.68, .68, 1]
        v = np.flatnonzero(PT == NM.index('Rags')); row = np.arange(len(v)) // 48; e = v[(row != 2) & (row < 5)]; V[e, :2] -= normalize(V[e, :2]) * .013      # the rags' upper edge lies deeper under the mail
        for n_ in ('Mailskirt',): v = np.flatnonzero(PT == NM.index(n_)); low = np.clip((.66 - V[v, 2]) / .06, 0, 1); V[v, :2] += normalize(V[v, :2]) * .004 * low[:, None]
    else:                                                  # the bracer rims close towards the bracer
        for x in 'LR': v = np.flatnonzero(PT == NM.index(f'Boot.{x}_rim'))[:14]; V[v, 2] -= .012; v = np.flatnonzero(PT == NM.index('Boot.' + x)); c = V[v[:10]].mean(0); V[v[:10]] = c + (V[v[:10]] - c) * [.93, .93, 1]      # five corners only: they came through the rim
        for x in ('Bracer_top.L', 'Bracer_top.R', 'Bracer_low.L', 'Bracer_low.R'): v = np.flatnonzero(PT == NM.index(x)); V[v[12:24]] = .3 * V[v[12:24]] + .7 * V[v[:12]]
    f, pid, n = shape(lv); V, W = np.vstack([V, *NV]), np.vstack([W, *NW]); NV.clear(); NW.clear(); W4 = np.argsort(-W, 1)[:, :4]; WV = np.take_along_axis(W, W4, 1).astype('f4'); WV[WV < .004] = 0; WV /= WV.sum(1)[:, None]; W4 = np.where(WV > 0, W4, 0); CF += [[] for _ in range(len(V) - len(CF))]
    print(f'LOD{lv + 2}', len(f), n); X = V[f]; fn = normalize(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])); nrm = np.zeros((len(f), 3, 3))
    for i, t in enumerate(f):                              # LOD0's own soft normals at that point, only from faces that look the same way
        for k, v in enumerate(t):
            if not CF[v]: q = np.flatnonzero((f == v).any(1)); m = np.cross(X[q, 1] - X[q, 0], X[q, 2] - X[q, 0]).sum(0); nrm[i, k] = m / max(np.linalg.norm(m), 1e-12); continue
            c = np.array([CN[a, b] for a, b in CF[v]]); c = c[c @ fn[i] > .25]; m = c.sum(0) if len(c) else fn[i]; nrm[i, k] = m / np.linalg.norm(m)
    uv = unwrap(f, pid, size); tex = bake(f, pid, uv, nrm, size); tw = np.isin([base(NM[p]) for p in pid], TWIN[lv])
    if tw.any(): f2 = np.vstack([f, f[tw][:, ::-1]]); N2 = np.concatenate([nrm, -nrm[tw][:, ::-1]]); U2 = np.concatenate([uv, uv[tw][:, ::-1]]); off = np.r_[np.zeros(len(f)), np.ones(tw.sum())]; print('  twins', int(tw.sum()), 'total', len(f2))
    else: f2, N2, U2, off = f, nrm, uv, np.zeros(len(f))
    key, inv = np.unique(np.c_[f2.ravel(), np.round(N2.reshape(-1, 3), 4), np.round(U2.reshape(-1, 2), 6), np.repeat(off, 3)], axis=0, return_inverse=True); vi = key[:, 0].astype(int); nk = normalize(key[:, 1:4]); pos = V[vi] + nk * key[:, 6:7] * .001; at = dict(POSITION=acc((pos @ C.T).astype('f4'), 5126, 'VEC3', True), NORMAL=acc((nk @ C.T).astype('f4'), 5126, 'VEC3'), TEXCOORD_0=acc(key[:, 4:6].astype('f4'), 5126, 'VEC2'), JOINTS_0=acc(W4[vi].astype('u1'), 5121, 'VEC4'), WEIGHTS_0=acc(WV[vi], 5126, 'VEC4')); idx = acc(inv.reshape(-1).astype('<u2'), 5123, 'SCALAR'); ti = {}
    for k, m in tex.items():
        q = OUTD / f'lod{lv + 2}_{k}.png'; Image.fromarray(m, 'RGBA' if k == 'mask' else 'RGB').save(q); b = q.read_bytes(); binary.extend(b'\0' * (-len(binary) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(binary), byteLength=len(b))); binary.extend(b); doc['images'].append(dict(name=f'm190_lod{lv + 2}_{k}', mimeType='image/png', bufferView=len(doc['bufferViews']) - 1)); doc['textures'].append(dict(sampler=0, source=len(doc['images']) - 1)); ti[k] = dict(index=len(doc['textures']) - 1)
    mid = []
    for b in BODY: m = copy.deepcopy(doc['materials'][b]); m['name'] += f'_LOD{lv + 2}'; m['pbrMetallicRoughness'].update(baseColorTexture=ti['basecolor'], metallicRoughnessTexture=ti['mr']); m['normalTexture'] = ti['normal']; m['extras']['openyamm_region_mask'] = ti['mask']; doc['materials'].append(m); mid.append(len(doc['materials']) - 1)
    ext = dict(KHR_materials_variants=dict(mappings=[dict(material=m, variants=[i]) for i, m in enumerate(mid)])); doc['meshes'][MESH[f'M190_LOD{lv + 2}']]['primitives'] = [dict(attributes=at, indices=idx, material=mid[0], extensions=ext)]; sh = doc['meshes'][MESH[f'M190_LOD{lv + 2}_Shadow']]; sh['primitives'] = [dict(attributes=dict(at), indices=idx, material=mid[0], extensions=copy.deepcopy(ext))]
write_glb(out, doc, bytearray(compact(doc, bytes(binary)))); print('WROTE', out, out.stat().st_size)
