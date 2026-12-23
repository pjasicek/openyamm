"""bend.py <glb> [LOD1,LOD2,LOD3] [clip ...]: cloth that tears when it bends. Front faces only, as in the game: where LOD0 shows cloth in a whole 5 x 5 neighbourhood (4 mm grid) and the coarse mesh shows
skin, closing sheet, the inside of the skirt or nothing. Per clip: share of LOD0's cloth pixels, the worst moments. After the sorcerer's dash.py (mm7_m274_opus), with this body's parts."""
import sys, ctypes, math; from pathlib import Path; import numpy as np; from scipy.spatial import cKDTree; from scipy import ndimage
P = Path(__file__).resolve().parents[1]; L = ctypes.CDLL(str(P / 'work/bend/ras.so')); A = sys.argv[1:]
src = (P / '../opus_wave/see_through.py').read_text().replace('from mathutils.bvhtree import BVHTree', '').replace('from mathutils import Vector', ''); sys.argv = ['x', '--', A[0]]; exec(src[src.index('import sys'):src.index('g = [(r, e)')])
An = {x['name']: x for x in d['animations']}; LV = (A[1] if len(A) > 1 else 'LOD1,LOD2,LOD3').split(','); CL = A[2:] or ['Standing', 'Walk', 'Run', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death']
g = np.load(P / 'work/rig.npz'); vi = np.load(P / 'work/vis.npz') if (P / 'work/vis.npz').exists() else None; N = np.array([str(x).split('.')[0] for x in g['parts']]); fp = N[g['part'][g['f'][:, 0]]].astype('U14'); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); T3 = (g['v'] @ C.T)[g['f']]
if vi is not None and 'side' in vi: fp[(vi['side'] < 0) & (fp == 'Skirt')] = 'Lining'
unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12); nor = lambda t: unit(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]))
rng = np.random.default_rng(1); b_ = np.r_[[[1/3, 1/3, 1/3]], rng.dirichlet([1, 1, 1], 11)]; SP = np.einsum('kc,tcd->ktd', b_, T3).reshape(-1, 3); SI = np.tile(np.arange(len(T3)), len(b_)); SN = nor(T3)[SI]; tree = cKDTree(SP)
OUT = ['Tunic', 'Skirt', 'Apron', 'Belt', 'Bind_arm', 'Bind_neck', 'Scarf', 'Rings']; IN = ['Skin', 'Lining', 'PlugSkirt', 'Plug_arm', 'Plug_neck']
def mesh(l):
    m = next(x for x in d['meshes'] if x['name'] == 'Lizardman' + ('' if l == 'LOD0' else '_' + l)); V, F, J, W, o = [], [], [], [], 0
    for p in m['primitives']:
        q = p['attributes']; v = acc(q['POSITION']); a = acc(q['WEIGHTS_0']).astype(float) / {5121: 255, 5123: 65535, 5126: 1}[d['accessors'][q['WEIGHTS_0']]['componentType']]; V.append(v); J.append(acc(q['JOINTS_0']).astype(int)); W.append(a); F.append(acc(p['indices']).reshape(-1, 3).astype(np.int32) + o); o += len(v)
    V, F, J, W = map(np.concatenate, (V, F, J, W)); t = V[F].astype(float); n = nor(t); vote = [{} for _ in F]
    for b in ((1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)):
        D, i = tree.query(np.einsum('c,tcd->td', b, t), k=40); s = D + np.where((SN[i] * n[:, None]).sum(-1) < .3, .06, 0); k = s.argmin(1)
        for f, (x, y) in enumerate(zip(fp[SI[i[np.arange(len(F)), k]]], s.min(1))): vote[f][x] = vote[f].get(x, 0) + 1 / (y + .002)
    return V, np.ascontiguousarray(F.astype(np.int32)), J, W, np.array([max(x, key=x.get) for x in vote])
R, H = 250., 560; PT = lambda x: x.ctypes.data_as(ctypes.c_void_p)
def shot(M, q, az, el, cx):
    V, F, J, W, _ = M; X = np.einsum('vk,vkab,vb->va', W, q[J][:, :, :3], np.c_[V, np.ones(len(V))]); z, e = math.radians(az), math.radians(el); D = -np.array([math.sin(z) * math.cos(e), math.sin(e), math.cos(z) * math.cos(e)]); u = unit(np.cross(D, [0, 1, 0])); w = np.cross(u, D)
    S = np.ascontiguousarray(np.c_[(X - cx) @ u * R + H / 2, (X - cx) @ w * R + H / 2, X @ D]); zb = np.empty((H, H), 'f4'); i = np.empty((H, H), 'i4'); L.ras(PT(S), PT(F), len(F), H, H, PT(zb), PT(i)); return i
M0 = mesh('LOD0'); E = np.ones((5, 5)); VIEW = [(a, e) for e in (0, 30) for a in range(0, 360, 45)]
for l in LV:
    M = mesh(l); print('==', l, len(M[1]), 'triangles')
    for c in CL:
        an = An[c]; e = max(acc(s['input'])[-1, 0] for s in an['samplers']); s = n = h = 0; W_, by = [], {}
        for t in np.linspace(0, e, 13):
            q = pose(an, t); V = M0[0]; X = np.einsum('vk,vkab,vb->va', M0[3], q[M0[2]][:, :, :3], np.c_[V, np.ones(len(V))]); cx = (X.min(0) + X.max(0)) / 2; mt = 0
            for az, el in VIEW:
                i0, i1 = shot(M0, q, az, el, cx), shot(M, q, az, el, cx); a0 = np.where(i0 < 0, '-', M0[4][i0]); a1 = np.where(i1 < 0, 'hole', M[4][i1]); o = np.isin(a0, OUT); k = ndimage.binary_erosion(o, E) & ~np.isin(a1, OUT) & np.isin(a1, IN + ['hole']); s += k.sum(); n += o.sum(); mt += k.sum(); W_.append((int(k.sum()), round(float(t), 3), az, el))
                for x, m in zip(*np.unique(np.char.add(np.char.add(a0[k].astype('U12'), '<'), a1[k].astype('U12')), return_counts=True)): by[str(x)] = by.get(str(x), 0) + int(m)
        print(f'{l} {c:9s} marks {s / n * 100:6.3f} % worst', sorted(W_)[::-1][:3], dict(sorted(by.items(), key=lambda x: -x[1])[:5]), flush=True)
