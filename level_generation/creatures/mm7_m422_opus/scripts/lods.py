"""Step 6: lods.py [shape]: LOD1, LOD2 and LOD3 made here, part by part. Run with lod_repair_claude/venv/bin/python. Reads work/rig.npz, clips.npz, geo_*.npz, maps/. Writes work/lod/lod<N>.npz
(v = rig vertex or own position, corners' uv and normals, part) and, for LOD2 and LOD3, one set of maps of their own (work/lod/far<N>_*.png: body and head share one material and one region mask).
Every part has its own triangle budget (BUDGET). A collapse is judged over poses of all clips (posed.py), so knees, elbows and the coat's hem keep their rows. LOD1 keeps LOD0's texture coordinates:
vertices on a cut of the layout only move along the cut. `shape` stops before the texture transfer."""
import json, os, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import posed
from transfer_textures import closest_on_triangles, frame, normalize, rasterize, sample
g = dict(np.load(P / 'work/rig.npz')); c = dict(np.load(P / 'work/clips.npz')); NM = [str(x) for x in g['parts']]; V, F, W, PT = g['v'].astype(float), g['f'], g['w'], g['part']; OUT = Path(os.environ.get('LOD_DIR', P / 'work/lod')); OUT.mkdir(exist_ok=True)
EZ = 1.540
# part: triangles in LOD1, LOD2, LOD3 (0: left out)
BUDGET = {'Skin': (1020, 420, 206), 'Hair': (410, 150, 88), 'Eye': (34, 12, 8), 'Teeth': (72, 0, 0), 'Cavity': (44, 16, 8), 'Hand': (286, 106, 56), 'Nails': (60, 20, 14), 'Top': (570, 250, 158), 'SleeveIn': (72, 36, 20), 'Skirt': (400, 210, 130),
          'SkirtIn': (150, 80, 46), 'Cape': (298, 122, 66), 'CapeIn': (120, 66, 40), 'Collar': (150, 70, 40), 'Collar_rim': (96, 44, 26), 'Neck_rim': (100, 0, 0), 'Band': (40, 20, 12), 'Belt': (120, 48, 46), 'Buckle': (190, 70, 44), 'Brooch': (62, 28, 16), 'Clasps': (168, 14, 14),
          'Front': (44, 22, 10), 'Cuff': (40, 24, 14), 'Shirt': (60, 26, 12), 'Shirt_rim': (60, 24, 0), 'Leg': (20, 12, 8), 'Shoe': (130, 56, 34), 'Shoe_sole': (26, 14, 8)}
LINED = {'SkirtIn': 'Skirt', 'SleeveIn': 'Top'}
HOLD = {'Skirt': 6., 'SkirtIn': 4., 'Cape': 6., 'CapeIn': 3., 'Top': 3., 'Skin': 1.5, 'Collar': 4., 'Shoe': 2., 'Hand': .5}      # weight of the open borders
fam = lambda n: n.split('.')[0] + ('_sole' if n.endswith('_sole') else '') if n not in BUDGET else n
for k_, v_ in json.loads(next((a[7:] for a in sys.argv if a.startswith('budget=')), '{}')).items(): BUDGET[k_] = tuple(v_)
FROM = os.environ.get('LOD_FROM'); GIVE = set(json.loads(next((a[7:] for a in sys.argv if a.startswith('budget=')), '{}')))      # LOD_FROM=<folder>: parts without an own budget keep the triangles of that folder (scripts/reduce/)
def cross2(a, b): return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


G = {}
for s in ('Body', 'Head'):
    q = np.load(P / f'work/geo_{s}.npz')
    for p in np.unique(q['part']): k = q['part'] == p; G[NM[p]] = dict(ri=q['ri'][k], uv=q['uv'][k] * [1, -1] + [0, 1], n=q['n'][k], set=s)


def poses(v, w):
    """positions of the vertices in poses of every clip, the rest pose first"""
    X = [v]
    for n, k in (('Standing', 1), ('Walking', 4), ('Jog', 4), ('Sprint', 4), ('Attack', 6), ('Hit', 2), ('Fidget', 2), ('Death', 5)):
        R, p = c[n + '|R'], c[n + '|p']
        for f in np.linspace(0, len(R) - 1, k, endpoint=n in ('Death',)).astype(int): A = R[f] @ g['R'].transpose(0, 2, 1); t = p[f] - np.einsum('jab,jb->ja', A, g['pos']); X.append(np.einsum('vj,jab,vb->va', w, A, v) + w @ t)
    return np.array(X)


LIPS = {1: 8, 2: 6}                                        # points of the lips kept at LOD2 and LOD3
def mouth(v, fw, n):
    """The mouth's opening in the skin: all its rim vertices, and n of them that keep its shape (both corners, the rest on upper and lower lip)."""
    e = np.sort(np.concatenate([fw[:, [0, 1]], fw[:, [1, 2]], fw[:, [2, 0]]]), 1); ue, ct = np.unique(e, axis=0, return_counts=True); b = ue[ct == 1]; lab = comp(np.c_[b, b[:, :1]], len(v)); z = EZ - .075
    L = min((np.unique(b[lab[b[:, 0]] == l]) for l in np.unique(lab[b[:, 0]])), key=lambda q: np.linalg.norm(v[q].mean(0) - [0, v[q][:, 1].min(), z]) + (9 if len(q) < 6 or v[q][:, 1].mean() > -.08 else 0)); x = v[L]; lo, hi = L[x[:, 0].argmin()], L[x[:, 0].argmax()]; mid = np.interp(x[:, 0], [v[lo][0], v[hi][0]], [v[lo][2], v[hi][2]]); keep = [lo, hi]; k = (n - 2) // 2
    for side in (1, -1):
        m = L[(x[:, 2] - mid) * side > 1e-5]
        for w in {3: (.13, .5, .87), 2: (.2, .8)}[k]:      # close to the corners: the lips run straight between them
            c = [i for i in m if i not in keep]
            if c: keep.append(c[int(np.abs(v[c][:, 0] - (v[lo][0] + w * (v[hi][0] - v[lo][0]))).argmin())])
    return L, np.array(keep)


def build(a):
    """one part of one level: corner table of the kept triangles"""
    name, lv = a; q = G[name]; f0 = q['ri']; f = fam(name); want = BUDGET[f][lv]
    if FROM and f not in GIVE:
        z = np.load(f'{FROM}/lod{lv + 1}.npz'); k = z['part'] == NM.index(name); u, i = np.unique(z['f'][k], return_inverse=True); return name, dict(X=z['X'][u], W=z['W'][u], f=i.reshape(-1, 3), uv=z['uv'][k], n=z['n'][k]) if k.any() else None
    if not want: return name, None
    u, inv = np.unique(f0, return_inverse=True); v = V[u]; w = W[u].astype(float); weld, at = np.unique(np.round(v, 5), axis=0, return_inverse=True)[1:] if 0 else (None, None)
    key, idx, at = np.unique(np.round(v, 5), axis=0, return_index=True, return_inverse=True); at = at.reshape(-1); v, w = v[idx], w[idx]; fw = at[inv.reshape(-1, 3)]; ok = (fw[:, 0] != fw[:, 1]) & (fw[:, 1] != fw[:, 2]) & (fw[:, 0] != fw[:, 2]); fw = fw[ok]; uv, nn = q['uv'][ok], q['n'][ok]
    if name == 'CapeIn' and lv: o = build(('Cape', lv))[1]; r = o['f'][:, ::-1]; return name, dict(X=o['X'], W=o['W'], f=r, uv=None, n=smooth(o['X'], r, 62))      # far away the cape's lining is its own sheet turned over: no gap along the edge
    if name == 'Clasps' and lv:                            # a loop becomes one small plate that faces forward
        import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
        lab = cc(sp.coo_matrix((np.ones(fw.size), (fw.ravel(), np.roll(fw, 1, 1).ravel())), shape=(len(v),) * 2), directed=False)[1]; vs, fs, ws = [], [], []
        for l in range(lab.max() + 1):
            m = lab == l; y = v[m]; lo, hi = y.min(0), y.max(0); yf = lo[1] - .001; e = .06 * (hi - lo); b = len(vs) * 4; vs.append([[lo[0] + e[0], yf, lo[2] + e[2]], [hi[0] - e[0], yf, lo[2] + e[2]], [hi[0] - e[0], yf, hi[2] - e[2]], [lo[0] + e[0], yf, hi[2] - e[2]]]); ws += [w[m].mean(0)] * 4; fs += [[b, b + 1, b + 2], [b, b + 2, b + 3]]
        return name, dict(X=np.concatenate(vs), W=np.array(ws), f=np.array(fs), uv=None, n=np.tile([0, -1., 0], (len(fs), 3, 1)))
    if f == 'Hair' and lv:                                 # far away the locks are only their outline: the cap, raised to the locks' height
        nc = np.bincount(comp(fw, len(v))[fw[:, 0]]).argmax(); fw = fw[comp(fw, len(v))[fw[:, 0]] == nc]; fn = np.zeros_like(v); [np.add.at(fn, fw[:, k], np.cross(v[fw[:, 1]] - v[fw[:, 0]], v[fw[:, 2]] - v[fw[:, 0]])) for k in range(3)]; e = np.zeros(len(v), bool); ed = np.sort(np.concatenate([fw[:, [0, 1]], fw[:, [1, 2]], fw[:, [2, 0]]]), 1); ue, ct = np.unique(ed, axis=0, return_counts=True); e[ue[ct == 1]] = True; v = v + normalize(fn) * .0030 * ~e[:, None]
    wt = np.ones(len(v))
    if f == 'Skin': wt += 5. * ((v[:, 1] < -.055) & (v[:, 2] > EZ - .125)) + 6. * ((np.abs(v[:, 2] - EZ) < .035) & (v[:, 1] < -.09)) + 5. * ((np.abs(v[:, 2] - EZ + .075) < .022) & (v[:, 1] < -.10)); wt *= np.where(v[:, 2] < 1.40, .3, 1.)
    if f == 'Buckle': wt += 2. * (v[:, 2] > .935)
    X = poses(v, w); seams = []
    if lv == 0:
        e = {}
        for t in range(len(fw)):
            for k in range(3): a_, b_ = (k, (k + 1) % 3); s = sorted(((fw[t, a_], a_), (fw[t, b_], b_))); e.setdefault((int(s[0][0]), int(s[1][0])), []).append((uv[t, s[0][1]], uv[t, s[1][1]], nn[t, s[0][1]], nn[t, s[1][1]]))
        seams = [k for k, z in e.items() if len(z) != 2 or np.abs(z[0][0] - z[1][0]).max() > 1e-5 or np.abs(z[0][1] - z[1][1]).max() > 1e-5 or z[0][2] @ z[1][2] < .9 or z[0][3] @ z[1][3] < .9]; seams = [k for k in seams if len(e[k]) == 2]
    if name == 'Cavity' and lv:                            # far away the mouth is one patch between the lips; its picture is painted by height: teeth above, muted dark below (bake)
        k = G['Skin']['ri']; _, ix = np.unique(np.round(V[np.unique(k)], 5), axis=0, return_index=True); vs = V[np.unique(k)][ix]; ws = W[np.unique(k)][ix].astype(float); at2 = {tuple(x): i for i, x in enumerate(np.round(vs, 5))}; fs = np.array([[at2[tuple(np.round(V[y], 5))] for y in t] for t in k]); _, kp = mouth(vs, fs[(fs[:, 0] != fs[:, 1]) & (fs[:, 1] != fs[:, 2]) & (fs[:, 0] != fs[:, 2])], LIPS[lv]); y = vs[kp]; lo, hi = kp[0], kp[1]
        md = np.interp(y[:, 0], [vs[lo][0], vs[hi][0]], [vs[lo][2], vs[hi][2]]); up = [i for i in kp[2:][y[2:, 2] > md[2:]]]; dn = [i for i in kp[2:][y[2:, 2] <= md[2:]]]; up = sorted(up, key=lambda i: vs[i][0]); dn = sorted(dn, key=lambda i: vs[i][0]); A, B = [lo, *up, hi], [lo, *dn, hi]; T = []; i = j = 0
        while i < len(A) - 1 or j < len(B) - 1:             # strip between upper and lower lip
            if j == len(B) - 1 or (i < len(A) - 1 and vs[A[i + 1]][0] <= vs[B[j + 1]][0]): T.append((A[i], A[i + 1], B[j])); i += 1
            else: T.append((A[i], B[j + 1], B[j])); j += 1
        T = np.array([t for t in T if len(set(t)) == 3]); n = np.cross(vs[T[:, 1]] - vs[T[:, 0]], vs[T[:, 2]] - vs[T[:, 0]]); T[n[:, 1] > 0] = T[n[:, 1] > 0][:, ::-1]; return name, dict(X=vs, W=ws, f=T, uv=None, n=np.tile([0, -1., 0], (len(T), 3, 1)))
    if name == 'Skin' and lv:                              # the lips keep a few fixed points, else the opening becomes a crooked hole
        L, h = mouth(v, fw, LIPS[lv]); up = lambda i: v[i, 2] > np.interp(v[i, 0], [v[h[0]][0], v[h[1]][0]], [v[h[0]][2], v[h[1]][2]]); to = np.arange(len(v))
        for i in L:
            if i not in h: c = [y for y in h if y in h[:2] or up(y) == up(i)]; to[i] = c[int(np.linalg.norm(v[c] - v[i], axis=1).argmin())]
        fw = to[fw]; m = (fw[:, 0] != fw[:, 1]) & (fw[:, 1] != fw[:, 2]) & (fw[:, 0] != fw[:, 2]); fw, uv, nn = fw[m], uv[m], nn[m]; seams = [(int(x), int(y)) for i, x in enumerate(h) for y in h[i + 1:]]
    if name in LINED:                                      # a lining keeps exactly the hem points its outer cloth kept, else a gap opens between the two
        o = build((LINED[name], lv))[1]; hem = {tuple(x) for x in np.round(V[PT == NM.index(LINED[name])], 5)}; left = {tuple(x) for x in np.round(o['X'][np.unique(o['f'])], 5)}; me = [tuple(x) for x in np.round(v, 5)]; sh = np.array([x in hem for x in me]); ok = np.array([x in left for x in me]) & sh; to = np.arange(len(v)); k = np.flatnonzero(sh & ~ok); h = np.flatnonzero(ok)
        if len(h) > 3:
            to[k] = h[cKDTree(v[h]).query(v[k])[1]]; fw = to[fw]; m = (fw[:, 0] != fw[:, 1]) & (fw[:, 1] != fw[:, 2]) & (fw[:, 0] != fw[:, 2]); fw, uv, nn = fw[m], uv[m], nn[m]; seams = [(int(x), int(y)) for x in h for y in h[:5] if x != y] + [(int(h[0]), int(y)) for y in h[1:6]]
    kept = fw if len(fw) <= want else posed.collapse(X, fw, want, HOLD.get(f, 1.), weight=wt, seams=seams); T = v[kept]; fn = normalize(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]))
    if lv and f == 'Skin':                                 # the kept vertices are LOD0's: so are their normals; those of the coarse faces drew bright lines over cheek and chin
        N0 = np.zeros_like(v); [np.add.at(N0, fw[:, k_], nn[:, k_]) for k_ in range(3)]; n = normalize(N0)[kept]; bad = (n * fn[:, None]).sum(2) < .05; n[bad] = np.repeat(fn[:, None], 3, 1)[bad]; return name, dict(X=v, W=w, f=kept, uv=None, n=n)
    if lv: return name, dict(X=v, W=w, f=kept, uv=None, n=smooth(v, kept, 62 if f in ('Belt', 'Collar', 'Cuff', 'Shoe_sole', 'Skirt', 'Cape', 'Top') else 80))
    # texture coordinates and normals: from LOD0's corners at the same vertex, all three out of one chart
    lab = charts(uv, fw); at_ = {}
    for t in range(len(fw)):
        for k in range(3): at_.setdefault(int(fw[t, k]), {}).setdefault(int(lab[t]), []).append((uv[t, k], nn[t, k]))
    dens = np.sqrt(np.abs(cross2(uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0])).sum() / np.linalg.norm(np.cross(v[fw[:, 1]] - v[fw[:, 0]], v[fw[:, 2]] - v[fw[:, 0]]), axis=1).sum()); U, N, lost = np.zeros((len(kept), 3, 2)), np.zeros((len(kept), 3, 3)), 0; cen = cKDTree(v[fw].mean(1))
    for i, t in enumerate(kept):
        com = set.intersection(*[set(at_[int(x)]) for x in t]); best = None; L3 = np.linalg.norm(v[t] - v[np.roll(t, -1)], axis=1)
        for l in com:
            for z0 in at_[int(t[0])][l]:
                for z1 in at_[int(t[1])][l]:
                    for z2 in at_[int(t[2])][l]:
                        u3 = np.array([z0[0], z1[0], z2[0]]); a3 = cross2(u3[1] - u3[0], u3[2] - u3[0]); e = np.abs(np.linalg.norm(u3 - np.roll(u3, -1, 0), axis=1) / dens - L3).sum() / L3.sum() + (1. if a3 * SGN[q['set']] < 0 else 0) + .2 * sum(1 - z[1] @ fn[i] for z in (z0, z1, z2))
                        if best is None or e < best[0]: best = (e, u3, np.array([z0[1], z1[1], z2[1]]))
        if best is None or best[0] > 1.2:                  # no chart holds all three: the chart of the nearest triangle, stretched to the corners
            lost += 1; j = cen.query(v[t].mean(0), k=12)[1]; j = max(j, key=lambda y: fn[i] @ normalize(np.cross(v[fw[y, 1]] - v[fw[y, 0]], v[fw[y, 2]] - v[fw[y, 0]])) - .0 * y); m = np.flatnonzero(lab == lab[j]); d, b = closest_on_triangles(v[t], *(np.repeat(v[fw[m]][None, :, k], 3, 0) for k in range(3))); y = d.argmin(1); b = b[np.arange(3), y]; best = (0, (b[:, :, None] * uv[m[y]]).sum(1), normalize((b[:, :, None] * nn[m[y]]).sum(1)))
        U[i], N[i] = best[1], best[2]
    flip = (N * fn[:, None]).sum(2) < .15; N[flip] = np.repeat(fn[:, None], 3, 1)[flip]
    return name, dict(X=v, W=w, f=kept, uv=U, n=N, lost=lost)


SGN = {}
for s in ('Body', 'Head'): SGN[s] = np.sign(np.median(np.concatenate([cross2(q['uv'][:, 1] - q['uv'][:, 0], q['uv'][:, 2] - q['uv'][:, 0]) for q in G.values() if q['set'] == s])))


def comp(f, n):
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
    return cc(sp.coo_matrix((np.ones(f.size), (f.ravel(), np.roll(f, 1, 1).ravel())), shape=(n, n)), directed=False)[1]


def charts(uv, f): k = np.unique(np.c_[f.ravel(), np.round(uv.reshape(-1, 2), 6)], axis=0, return_inverse=True)[1].reshape(-1, 3); return comp(k, k.max() + 1)[k[:, 0]]


def smooth(v, f, lim):
    T = v[f]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); u = normalize(fn); at = {}; n = np.zeros((len(f), 3, 3)); co = np.cos(np.radians(lim))
    for i, t in enumerate(f):
        for x in t: at.setdefault(int(x), []).append(i)
    for i, t in enumerate(f):
        for k, x in enumerate(t): s = sum(fn[j] for j in at[int(x)] if u[j] @ u[i] > co); l = np.linalg.norm(s); n[i, k] = s / l if l > 1e-12 else u[i]
    return n


def unwrap(X, f, pid, size):
    import xatlas
    pos, idx, k = [], [], 0
    order = np.concatenate([np.flatnonzero(pid == p) for p in np.unique(pid)])
    for p in np.unique(pid): m = f[pid == p]; u, i = np.unique(m, return_inverse=True); s = 1.7 if NM[p] in ('Skin', 'Eye.L', 'Eye.R', 'Teeth') else 1.35 if NM[p] in ('Buckle', 'Belt', 'Front', 'Brooch', 'Clasps') else .6 if NM[p] in ('CapeIn', 'SkirtIn', 'SleeveIn', 'Leg.L', 'Leg.R', 'Cavity') else 1.; y = X[u] * s; pos.append(y); idx.append(i.reshape(-1, 3) + k); k += len(u)
    a = xatlas.Atlas(); a.add_mesh(np.vstack(pos).astype('f4'), np.vstack(idx).astype('u4')); o = xatlas.PackOptions(); o.resolution = size; o.padding = 3; o.bilinear = True; o.create_image = False; co = xatlas.ChartOptions(); co.max_iterations = 4; a.generate(co, o); vm, ix, uv = a[0]; r = np.zeros((len(f), 3, 2)); r[order] = uv[ix]
    print('  atlas', a.width, a.height, 'charts', a.chart_count, 'use', round(float(a.utilization), 3)); return r


def median_colour(n): im = np.asarray(Image.open(P / 'work/maps/m422_head_basecolor.png').convert('RGB'), 'f4'); q = sample(im, G[n]['uv'].mean(1)); return np.percentile(q, 65, axis=0)
raster_mid = {'Teeth': median_colour('Teeth')}
def front(pt):
    """LOD0's mouth region from the front: colour of the first thing hit at (x, z) and whether it is skin."""
    im = np.asarray(Image.open(P / 'work/maps/m422_head_basecolor.png').convert('RGB'), 'f4'); best = np.full(len(pt), 9.); col = np.zeros((len(pt), 3), 'f4'); sk = np.zeros(len(pt), bool)
    for n in ('Skin', 'Teeth', 'Cavity'):
        Q = V[G[n]['ri']]; e1, e2 = Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]; D = e1[:, 0] * e2[:, 2] - e2[:, 0] * e1[:, 2]
        for i in np.flatnonzero((np.cross(e1, e2)[:, 1] < -1e-12) & (Q[:, :, 1].min(1) < -.06) & (np.abs(Q[:, :, 2].mean(1) - EZ + .075) < .05)):
            dx, dz = pt[:, 0] - Q[i, 0, 0], pt[:, 2] - Q[i, 0, 2]; b1 = (dx * e2[i, 2] - e2[i, 0] * dz) / D[i]; b2 = (e1[i, 0] * dz - dx * e1[i, 2]) / D[i]; dy = Q[i, 0, 1] + b1 * e1[i, 1] + b2 * e2[i, 1]; h = (b1 >= 0) & (b2 >= 0) & (b1 + b2 <= 1) & (dy < best)
            if h.any(): best[h] = dy[h]; col[h] = sample(im, np.c_[1 - b1 - b2, b1, b2][h] @ G[n]['uv'][i]); sk[h] = n == 'Skin'
    return col, sk


def bake(X, f, pid, uv, nrm, size):
    S = size * 2; t, tx, ty, w = rasterize(uv, S); K = {'basecolor': 3, 'orm': 3, 'mask': 4, 'normal': 3}; A = {k: np.zeros((S, S, n), 'f4') for k, n in K.items()}; full = np.zeros((S, S), bool); far = []; Mp = {}
    for s, stem in (('Body', 'm422'), ('Head', 'm422_head')):
        Mp[s] = {k: np.asarray(Image.open(P / f'work/maps/{stem}_{dict(mask="region_mask").get(k, k)}.png').convert('RGBA' if k == 'mask' else 'RGB'), 'f4') for k in K}
        if s == 'Head': m = Mp[s]['mask']; Mp[s]['mask'] = np.stack([0 * m[..., 0], 0 * m[..., 0], m[..., 0], 0 * m[..., 0]], -1)      # hair is the third region of the joint mask
    for p in np.unique(pid):
        q = G[NM[p]]; T0 = V[q['ri']]; fn0 = normalize(np.cross(T0[:, 1] - T0[:, 0], T0[:, 2] - T0[:, 0])); tr = cKDTree(T0.mean(1)); at = np.flatnonzero(pid[t] == p); M = Mp[q['set']]; kk = min(40, len(T0))
        for b0 in range(0, len(at), 20000):
            r = at[b0:b0 + 20000]; tt, x, y, wb = t[r], tx[r], ty[r], w[r]; pt = (wb[:, :, None] * X[f[tt]]).sum(1); nl = normalize((wb[:, :, None] * nrm[tt]).sum(1)); near = tr.query(pt, k=kk)[1].reshape(len(pt), kk); d, ba = closest_on_triangles(pt, *(T0[near][:, :, e] for e in range(3))); dot = (fn0[near] * nl[:, None]).sum(2); lift = 0
            j = (d + .02 * (dot < .2)).argmin(1); i = near[np.arange(len(pt)), j]; b = ba[np.arange(len(pt)), j]; far.append(d[np.arange(len(pt)), j]); u0 = (b[:, :, None] * q['uv'][i]).sum(1); full[y, x] = True
            A['basecolor'][y, x] = sample(M['basecolor'], u0); A['orm'][y, x] = sample(M['orm'], u0); A['mask'][y, x] = sample(M['mask'], u0)
            m = sample(M['normal'], u0) / 127.5 - 1; n0 = normalize((b[:, :, None] * q['n'][i]).sum(1)); v3, u3 = T0[i], q['uv'][i]; t0, bt0 = frame(v3[:, 1] - v3[:, 0], v3[:, 2] - v3[:, 0], u3[:, 1] - u3[:, 0], u3[:, 2] - u3[:, 0], n0); sh = normalize(t0 * m[:, :1] + bt0 * m[:, 1:2] + n0 * m[:, 2:]); Y = X[f[tt]]; lu = uv[tt]
            t1, bt1 = frame(Y[:, 1] - Y[:, 0], Y[:, 2] - Y[:, 0], lu[:, 1] - lu[:, 0], lu[:, 2] - lu[:, 0], nl); e = np.linalg.solve(np.stack([t1, bt1, nl], -1) + 1e-9 * np.eye(3), sh[:, :, None])[:, :, 0]; e[:, 2] = np.maximum(e[:, 2], .25)
            if q['set'] == 'Head': e = normalize(e); e[:, :2] *= .45; e[:, 2] = np.maximum(e[:, 2], .85)      # coarse faces under a full relief gave blotches round mouth and nose
            if NM[p] in ('Cavity', 'Skin'): e[:] = [0, 0, 1]
            A['normal'][y, x] = (normalize(e) * .5 + .5) * 255
        if NM[p] == 'Skin':                                # lips: only what LOD0 shows from the front; the nearest point was its rolled-in dark inner lip and drew a moustache
            tt, x, y, wb = t[at], tx[at], ty[at], w[at]; pt = (wb[:, :, None] * X[f[tt]]).sum(1); k = np.flatnonzero((np.abs(pt[:, 2] - EZ + .0745) < .016) & (np.abs(pt[:, 0]) < .034) & (pt[:, 1] < -.10)); cl, sk = front(pt[k]); lipc, _ = front(np.array([[0, 0, EZ - .0835]])); lum = cl.mean(1); ok = sk & (lum > .62 * lipc.mean()); bad = ~ok & (np.abs(pt[k][:, 2] - EZ + .0745) < .010) & (np.abs(pt[k][:, 0]) < .027); A['basecolor'][y[k[ok]], x[k[ok]]] = cl[ok]; A['basecolor'][y[k[bad]], x[k[bad]]] = lipc[0] * .92
        if NM[p] == 'Cavity':                              # the patch between the lips, by height: lip shadow, teeth, dark gap. Opened wide in the attack the dark part grows with it
            tt, x, y, wb = t[at], tx[at], ty[at], w[at]; pt = (wb[:, :, None] * X[f[tt]]).sum(1); Q = X[np.unique(f[pid == p])]; lo, hi = Q[Q[:, 0].argmin()], Q[Q[:, 0].argmax()]; md = lambda q: np.interp(q[:, 0], [lo[0], hi[0]], [lo[2], hi[2]]); side = Q[:, 2] - md(Q); o_ = lambda q: q[np.argsort(q[:, 0])]; U_, D_ = o_(np.vstack([lo, hi, Q[side > 1e-5]])), o_(np.vstack([lo, hi, Q[side < -1e-5]])); a, b = np.interp(pt[:, 0], U_[:, 0], U_[:, 2]), np.interp(pt[:, 0], D_[:, 0], D_[:, 2]); h = np.clip((a - pt[:, 2]) / np.maximum(a - b, 1e-5), 0, 1); e = np.abs(pt[:, 0] - (lo[0] + hi[0]) / 2) / ((hi[0] - lo[0]) / 2)
            zt = raster_mid['Teeth']; col = lambda q: np.array(q, 'f4')[None]; ss = lambda q, u, v_: np.clip((q - u) / (v_ - u), 0, 1)[:, None]; T_ = col(zt) * .95; dk, lip = col([58, 32, 29]), col([104, 66, 58]); C_ = lip + (T_ - lip) * ss(h, .04, .14); C_ = C_ + (dk - C_) * ss(h, .56, .68); C_ = C_ + (dk - C_) * ss(e, .82, .97); A['basecolor'][y, x] = C_
            A['orm'][y, x] = np.median(A['orm'][full & (np.arange(S)[:, None] >= 0)], 0); A['mask'][y, x] = 0
        if NM[p] == 'Top':                                 # the gold neck band lies in the coat's picture here
            z = G['Neck_rim']; Z = V[z['ri']]; tt, x, y, wb = t[at], tx[at], ty[at], w[at]; pt = (wb[:, :, None] * X[f[tt]]).sum(1); k = np.flatnonzero(cKDTree(Z.reshape(-1, 3)).query(pt)[0] < .05); d, ba = closest_on_triangles(pt[k], *(np.repeat(Z[None, :, e], len(k), 0) for e in range(3))); j = d.argmin(1); h = d[np.arange(len(k)), j] < .0075; k, j, b = k[h], j[h], ba[np.arange(len(h)), j][h]; u0 = (b[:, :, None] * z['uv'][j]).sum(1)
            for K_ in ('basecolor', 'orm', 'mask'): A[K_][y[k], x[k]] = sample(Mp['Body'][K_], u0)
    iy, ix = distance_transform_edt(~full, return_distances=False, return_indices=True); far = np.concatenate(far) * 1000; print('  read from', far.mean().round(1), 'mm away, worst', far.max().round(1)); return {k: a[iy, ix].reshape(size, 2, size, 2, -1).mean((1, 3)) for k, a in A.items()}


if __name__ == '__main__':
    lv_ = [int(a[2:]) - 1 for a in sys.argv if a.startswith('l=')] or [0, 1, 2]
    with Pool(6) as pool: res = pool.map(build, [(n, l) for l in lv_ for n in G], chunksize=1)
    for z, l in enumerate(lv_):
        R = [(n, r) for n, r in res[z * len(G):(z + 1) * len(G)] if r]; X, WW, f, pid, uv, nr, o = [], [], [], [], [], [], 0
        for n, r in R: X.append(r['X']); WW.append(r['W']); f.append(r['f'] + o); o += len(r['X']); pid.append(np.full(len(r['f']), NM.index(n))); nr.append(r['n']); uv.append(r['uv'] if r['uv'] is not None else np.zeros((len(r['f']), 3, 2)))
        X, WW, f, pid, uv, nr = map(np.concatenate, (X, WW, f, pid, uv, nr)); print(f'LOD{l + 1}', len(f), {n: len(r['f']) for n, r in R}, 'corners off their chart', sum(r.get('lost', 0) for _, r in R), flush=True)
        if l and 'shape' not in sys.argv:
            size = (None, 1024, 512)[l]; uv = unwrap(X, f, pid, size); tex = bake(X, f, pid, uv, nr, size)
            for k, a in tex.items(): Image.fromarray(a.clip(0, 255).round().astype('u1')).save(OUT / f'far{l + 1}_{k}.png')
        np.savez(OUT / f'lod{l + 1}.npz', X=X, W=WW, f=f, part=pid, uv=uv, n=nr)
