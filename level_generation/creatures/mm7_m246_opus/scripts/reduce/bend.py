"""bend.py <glb> [LOD1,LOD2,LOD3] [clip ...]: layers that drift apart when the body bends. Every clip frame by frame (8 moments), 16 views, front faces only as the game: pixels where LOD0 shows ONE part
in the whole 5 x 5 neighbourhood (4 mm grid) and the reduced mesh shows another part or nothing. Standing is the measure for what the reduction alone does. After dash.py of mm7_m274."""
import sys, ctypes, math; from pathlib import Path; import numpy as np; from scipy.spatial import cKDTree; from scipy import ndimage
P = Path(__file__).resolve().parents[2]; L = ctypes.CDLL(str(P / 'work/bend/ras.so')); A = sys.argv[1:]
src = (P / '../opus_wave/see_through.py').read_text().replace('from mathutils.bvhtree import BVHTree', '').replace('from mathutils import Vector', ''); sys.argv = ['x', '--', A[0]]; exec(src[src.index('import sys'):src.index('g = [(r, e)')])
An = {x['name']: x for x in d['animations']}; LV = (A[1] if len(A) > 1 else 'LOD1,LOD2,LOD3').split(','); CL = A[2:] or ['Standing', 'Walking', 'Jog', 'Sprint', 'Attack', 'Hit', 'Hit2', 'Fidget', 'Death']
g = np.load(P / 'work/rig.npz'); N = np.array([str(x) for x in g['parts']])
def grp(s):      # small trims count with the garment they sit on
    s = s.split('.')[0]
    for a, b in (('Baldric', 'Baldric'), ('Boot', 'Boot'), ('Sole', 'Boot'), ('Bracer', 'Bracer'), ('Belt', 'Belt'), ('Buckle', 'Belt'), ('Frog', 'Belt'), ('Greave', 'Greave'), ('Helmet', 'Helmet'), ('Brow', 'Helmet'), ('Cheek', 'Helmet'), ('Lame', 'Plate'), ('Pauldron', 'Plate'), ('Vambrace', 'Vambrace'), ('Eye', 'Skin'), ('Tusk', 'Skin'), ('Hand', 'Skin'), ('Trim', 'Trim'), ('Goatee', 'Hair'), ('Knob', 'Helmet')):
        if s.startswith(a): return b
    return s
G = np.array([grp(x) for x in N]); fp = G[g['part'][g['f'][:, 0]]].astype('U12'); unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12); nor = lambda t: unit(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]))
def raw(l):
    m = next(x for x in d['meshes'] if x['name'] == 'M246' + ('' if l == 'LOD0' else '_' + l)); V, F, J, W, o = [], [], [], [], 0
    for p in m['primitives']: q = p['attributes']; v = acc(q['POSITION']); V.append(v); F.append(acc(p['indices']).reshape(-1, 3).astype(np.int32) + o); J.append(acc(q['JOINTS_0']).astype(int)); W.append(acc(q['WEIGHTS_0']) / (255 if d['accessors'][q['WEIGHTS_0']]['componentType'] == 5121 else 1)); o += len(v)
    return [np.concatenate(x) for x in (V, F, J, W)]
v0 = raw('LOD0')[0]; rv = g['v'][g['f']]
best = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float) * (np.ptp(v0[:, 1]) / np.ptp(g['v'][:, 2])); e_ = cKDTree(g['v'] @ best.T).query(v0)[0]; print('fit, worst vertex', e_.max()); assert np.percentile(e_, 99) < .004, 'rig and GLB do not lie on each other'      # the GLB is in game size
T3 = rv @ best.T; rng = np.random.default_rng(1); b_ = np.r_[[[1/3, 1/3, 1/3]], rng.dirichlet([1, 1, 1], 11)]; SP = np.einsum('kc,tcd->ktd', b_, T3).reshape(-1, 3); SI = np.tile(np.arange(len(T3)), len(b_)); SN = nor(T3)[SI]; tree = cKDTree(SP)
VV = g['v'] @ best.T; VP = G[g['part']].astype('U12'); VT = cKDTree(VV); CL_ = np.flatnonzero(np.isin(VP, ['Vest', 'Trousers']))
import os; sys.path.insert(0, str(Path(__file__).resolve().parent)); import glb as _g; _LAB = {}
def moved_part(l, X):      # a vertex that fit.py or tuck.py moved: where it was before (BEND_FROM = folder with lined.glb and fitted.glb, same vertex order)
    f = os.environ.get('BEND_FROM')
    if not f: return VP[CL_][cKDTree(VV[CL_]).query(X)[1]]
    if l not in _LAB:
        q = []
        for n in ('fitted', 'lined'): e, E = _g.load(f'{f}/{n}.glb'); m = next(m for m in e['meshes'] if m['name'].endswith('_' + l) or (l == 'LOD0' and m['name'] == 'M246')); q.append(np.concatenate([_g.acc(e, E, p['attributes']['POSITION']) for p in m['primitives']]))
        _LAB[l] = cKDTree(q[0]), VP[VT.query(q[1])[1]]
    t, n = _LAB[l]; D, i = t.query(X); assert D.max() < 1e-4, D.max(); return n[i]
def mesh(l):
    V, F, J, W = raw(l); t = V[F].astype(float); n = nor(t); vote = [{} for _ in F]
    for b in ((1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)):
        D, i = tree.query(np.einsum('c,tcd->td', b, t), k=40); s = D + np.where(np.abs((SN[i] * n[:, None]).sum(-1)) < .3, .06, 0); k = s.argmin(1)
        for f, (x, y) in enumerate(zip(fp[SI[i[np.arange(len(F)), k]]], s.min(1))): vote[f][x] = vote[f].get(x, 0) + 1 / (y + .002)
    D, i = VT.query(V); v = VP[i]; mv = D > 1e-4; v[mv] = moved_part(l, V[mv]) if mv.any() else v[mv]; c = v[F]; lab = np.array([max(x, key=x.get) for x in vote]); two = (c[:, 0] == c[:, 1]) | (c[:, 0] == c[:, 2]); lab = np.where(two, c[:, 0], np.where(c[:, 1] == c[:, 2], c[:, 1], lab))      # the corners decide; only vest and trousers have moved ones (tuck.py)
    return V, F.astype(np.int32).copy(), J, W, lab
R, H = 250., 640
def shot(M, q, az, el, cx):
    V, F, J, W, lab = M; X = np.einsum('vk,vkab,vb->va', W, q[J][:, :, :3], np.c_[V, np.ones(len(V))]); z, e = math.radians(az), math.radians(el); D = -np.array([math.sin(z) * math.cos(e), math.sin(e), math.cos(z) * math.cos(e)]); u = unit(np.cross(D, [0, 1, 0])); w = np.cross(u, D)
    S = np.ascontiguousarray(np.c_[(X - cx) @ u * R + H / 2, (X - cx) @ w * R + H / 2, X @ D]); zb = np.empty((H, H), 'f4'); i = np.empty((H, H), 'i4'); L.ras(S.ctypes.data_as(ctypes.c_void_p), F.ctypes.data_as(ctypes.c_void_p), len(F), H, H, zb.ctypes.data_as(ctypes.c_void_p), i.ctypes.data_as(ctypes.c_void_p)); return i
VIEW = [(a, e) for e in (-5, 25) for a in range(0, 360, 45)]; M0 = mesh('LOD0'); u, code0 = np.unique(np.r_[M0[4], ['-']], return_inverse=True); CO = {x: i for i, x in enumerate(u)}
def img(M, q, az, el, X): i = shot(M, q, az, el, X); c = np.array([CO[x] for x in M[4]]); return np.where(i < 0, CO['-'], c[i])
for l in LV:
    M = mesh(l); print('==', l, len(M[1]))
    for c in CL:
        an = An[c]; e = max(acc(s['input'])[-1, 0] for s in an['samplers']); s = n = h = 0; worst = {}; by = {}
        for t in np.linspace(0, e, 8, endpoint=c in ('Death', 'Attack')):
            q = pose(an, t); X = q[1][:3] @ np.array([0, 1., 0, 1]); X[1] = max(X[1], .7); fr = 0
            for az, el in VIEW:
                a, b = img(M0, q, az, el, X), img(M, q, az, el, X); k = (ndimage.minimum_filter(a, 5) == ndimage.maximum_filter(a, 5)) & (a != CO['-']) & (a != b); s += k.sum(); n += (a != CO['-']).sum(); h += (k & (b == CO['-'])).sum(); fr += k.sum()
                for x, y in zip(*np.unique(a[k] * 100 + b[k], return_counts=True)): w = f'{u[x // 100]}<{u[x % 100]}'; by[w] = by.get(w, 0) + int(y); worst[w] = max(worst.get(w, (0,)), (int(y), round(float(t), 2), az, el))
        print(f'{l} {c:9s} {s / n * 100:6.3f} % holes {h / n * 100:.3f} %', [(w, y, worst[w]) for w, y in sorted(by.items(), key=lambda x: -x[1])[:6]], flush=True)
