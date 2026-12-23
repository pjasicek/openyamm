"""bend_gaps.py <glb> [LOD1,LOD2,LOD3] [--pic clip:sec:az:el out.png]: over all clips, what the game shows of each reduced mesh against LOD0 (front faces only, 4 mm grid, 16 views).
gap = LOD0 closed in the 7 x 7 pixels around, the reduced mesh shows the world there. layer = LOD0 shows vest or trousers there, the reduced mesh another part. Sees clean gaps that see_through.py misses (it counts back faces only)."""
import sys, json, struct, ctypes, math; from pathlib import Path; import numpy as np; from scipy.spatial import cKDTree; from scipy import ndimage
P = Path(__file__).resolve().parents[1]; L = ctypes.CDLL(str(P / 'work/dash/ras.so')); A = sys.argv[1:]; pic = None
if '--pic' in A: i = A.index('--pic'); pic = A[i + 1:i + 3]; del A[i:i + 3]
s = (P / '../opus_wave/see_through.py').read_text().replace('from mathutils.bvhtree import BVHTree', '').replace('from mathutils import Vector', ''); sys.argv = ['x', '--', A[0]]; exec(s[s.index('import sys'):s.index('g = [(r, e)')])
An = {x['name']: x for x in d['animations'] if x['name'] != 'Dead' and not x['name'].startswith('Fz')}; LV = (A[1] if len(A) > 1 else 'LOD1,LOD2,LOD3').split(',')
G = np.load(P / 'work/rig_split.npz'); FA = np.array([('Cloth_' + x) if x in ('Vest', 'Trousers') else x for x in (str(q).split('_')[0].split('.')[0] for q in G['parts'])])[G['part'][G['f'][:, 0]]]; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); T3 = (G['v'] @ C.T)[G['f']]
unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12); nor = lambda t: unit(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])); rng = np.random.default_rng(1); b_ = np.r_[[[1/3, 1/3, 1/3]], rng.dirichlet([1, 1, 1], 7)]
SP = np.einsum('kc,tcd->ktd', b_, T3).reshape(-1, 3); SI = np.tile(np.arange(len(T3)), len(b_)); SN = nor(T3)[SI]; tree = cKDTree(SP); print(sorted(set(FA)))
def mesh(l):
    m = next(x for x in d['meshes'] if x['name'] == 'Peasant' + ('' if l == 'LOD0' else '_' + l)); V, F, J, W, o = [], [], [], [], 0
    for p in m['primitives']:
        q = p['attributes']; v = acc(q['POSITION']); w = acc(q['WEIGHTS_0']).astype(float); V.append(v); F.append(acc(p['indices']).reshape(-1, 3).astype(np.int32) + o); J.append(acc(q['JOINTS_0']).astype(int)); W.append(w / w.sum(1)[:, None]); o += len(v)
    V, F, J, W = map(np.concatenate, (V, F, J, W)); t = V[F].astype(float); D, i = tree.query(t.mean(1), k=40); s = D + np.where((SN[i] * nor(t)[:, None]).sum(-1) < .3, .06, 0); return V, F.astype(np.int32).copy(), J, W, FA[SI[i[np.arange(len(F)), s.argmin(1)]]]
R, H = 250., 640; VIEW = [(a_, e) for e in (-5, 25) for a_ in range(0, 360, 45)]
def shot(M, q, az, el, cx):
    V, F, J, W, lab = M; X = np.einsum('vk,vkab,vb->va', W, q[J][:, :, :3], np.c_[V, np.ones(len(V))]); z, e = math.radians(az), math.radians(el); D = -np.array([math.sin(z) * math.cos(e), math.sin(e), math.cos(z) * math.cos(e)]); u = unit(np.cross(D, [0, 1, 0])); w = np.cross(u, D)
    S = np.ascontiguousarray(np.c_[(X - cx) @ u * R + H / 2, (X - cx) @ w * R + H / 2, X @ D]); zb = np.empty((H, H), 'f4'); i = np.empty((H, H), 'i4'); v = ctypes.c_void_p; L.ras(S.ctypes.data_as(v), F.ctypes.data_as(v), len(F), H, H, zb.ctypes.data_as(v), i.ctypes.data_as(v)); return i[::-1]
M0 = mesh('LOD0'); E7, E5 = np.ones((7, 7)), np.ones((5, 5))
def marks(M, q, az, el):
    X = np.einsum('jab,b->ja', q[:, :3], np.array([0, 1., 0, 1]))[1]; X[1] = max(X[1], .8); i0, i1 = shot(M0, q, az, el, X), shot(M, q, az, el, X); lab = np.where(i0 < 0, '', M0[4][i0]); la1 = np.where(i1 < 0, '', M[4][i1]); gap = ndimage.binary_erosion(i0 >= 0, E7) & (i1 < 0)
    layer = np.zeros_like(gap)
    for c in ('Cloth_Vest', 'Cloth_Trousers'): layer |= ndimage.binary_erosion(lab == c, E5) & (la1 != c) & (i1 >= 0)
    return i0, i1, gap, layer, lab, la1
if pic:
    from PIL import Image; c, t, az, el = pic[0].split(':'); q = pose(An[c], float(t)); COL = {x: tuple(int(v) for v in np.random.default_rng(k + 3).integers(70, 230, 3)) for k, x in enumerate(sorted(set(FA)))}; im = []
    for l in LV:
        M = mesh(l); i0, i1, gap, layer, lab, la1 = marks(M, q, float(az), float(el))
        for la in ([lab] if not im else []) + [la1]:
            o = np.full((H, H, 3), 30, 'u1')
            for x, col in COL.items(): o[la == x] = col
            if la is la1: o[gap] = (255, 0, 0); o[layer] = (255, 255, 0)
            im.append(o)
    Image.fromarray(np.concatenate(im, 1)).save(pic[1]); sys.exit()
for l in LV:
    M = mesh(l); print('==', l, len(M[1]), 'triangles')
    for c, an in An.items():
        e = max(acc(x['input'])[-1, 0] for x in an['samplers']); n = g_ = y = 0; wg = wl = (0,); by = {}
        for t in np.linspace(0, e, 9 if c == 'Death' else 6, endpoint=c == 'Death'):
            q = pose(an, t)
            for az, el in VIEW:
                i0, i1, gap, layer, lab, la1 = marks(M, q, az, el); n += (i0 >= 0).sum(); g_ += gap.sum(); y += layer.sum(); wg = max(wg, (int(gap.sum()), round(float(t), 2), az, el)); wl = max(wl, (int(layer.sum()), round(float(t), 2), az, el))
                for x, k in zip(*np.unique(np.r_[np.char.add('gap in ', lab[gap].astype(str)), np.char.add(np.char.add(lab[layer].astype(str), ' < '), la1[layer].astype(str))], return_counts=True)): by[str(x)] = by.get(str(x), 0) + int(k)
        print(f'{l} {c:9s} gap {g_ / n * 1e3:5.2f} layer {y / n * 1e3:5.2f} per mille | worst gap {wg} layer {wl}', dict(sorted(by.items(), key=lambda x: -x[1])[:5]), flush=True)
