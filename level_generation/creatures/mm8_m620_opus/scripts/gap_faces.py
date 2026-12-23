"""gap_faces.py <glb with the shapes> <glb with the clips> <LOD2,LOD3> [out folder] [lods.glb with the part codes]: where LOD0 is closed and the reduced mesh shows the world (front faces only, 4 mm pixels, all clips, 32 views),
which culled back face lies there (a turned copy of it closes the pixel) or that nothing lies there. Also: skin where LOD0 shows vest, the same at the shoulder (rest height over 1.25 m). Prints both by part and place, writes <out>/gaps.<LOD>.json: [[face, pixels], ..]."""
import sys, json, struct, ctypes, math, collections; from pathlib import Path; import numpy as np; from scipy import ndimage
from multiprocessing import Pool
P = Path(__file__).resolve().parents[1]; A = sys.argv[1:]; T = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
s = (P / '../opus_wave/see_through.py').read_text().replace('from mathutils.bvhtree import BVHTree', '').replace('from mathutils import Vector', ''); i0, i1 = s.index('import sys'), s.index('g = [(r, e)')
def read(f): ns = {'__name__': 'x'}; o = sys.argv; sys.argv = ['x', '--', f]; exec(s[i0:i1], ns); sys.argv = o; return ns
S, Cn = read(A[0]), read(A[1]); L = ctypes.CDLL(str(P / 'work/dash/ras.so')); names = [S['d']['nodes'][j]['name'] for j in S['sk']['joints']]; assert names == [Cn['d']['nodes'][j]['name'] for j in Cn['sk']['joints']]
def mesh(l):
    d, acc = S['d'], S['acc']; m = next(x for x in d['meshes'] if x['name'] == 'Peasant' + ('' if l == 'LOD0' else '_' + l)); V, F, J, W, o = [], [], [], [], 0
    for p in m['primitives']: q = p['attributes']; v = acc(q['POSITION']); w = acc(q['WEIGHTS_0']).astype(float); V.append(v); F.append(acc(p['indices']).reshape(-1, 3).astype(np.int32) + o); J.append(acc(q['JOINTS_0']).astype(int)); W.append(w / w.sum(1)[:, None]); o += len(v)
    V, F, J, W = map(np.concatenate, (V, F, J, W)); return V.astype(float), F.astype(np.int32), J, W
M = {l: mesh(l) for l in ['LOD0'] + A[2].split(',')}; R, H = 250., 640; ptr = lambda x: x.ctypes.data_as(ctypes.c_void_p); E7 = np.ones((7, 7))
def pts(m, q): V, F, J, W = m; return np.einsum('vk,vkab,vb->va', W, q[J][:, :, :3], np.c_[V, np.ones(len(V))])
def ras(X, F, az, el, cx):
    z, e = math.radians(az), math.radians(el); D = -np.array([math.sin(z) * math.cos(e), math.sin(e), math.cos(z) * math.cos(e)]); u = np.cross(D, [0, 1, 0]); u /= np.linalg.norm(u); w = np.cross(u, D); Q = np.ascontiguousarray(np.c_[(X - cx) @ u * R + H / 2, (X - cx) @ w * R + H / 2, X @ D]); F = np.ascontiguousarray(F); zb = np.empty((H, H), 'f4'); i = np.empty((H, H), 'i4'); L.ras(ptr(Q), ptr(F), len(F), H, H, ptr(zb), ptr(i)); return i
from scipy.spatial import cKDTree
G = np.load(P / 'work/rig_split.npz'); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); PN = np.array([str(x).split('_')[0].split('.')[0] for x in G['parts']])[G['part'][G['f'][:, 0]]]; LAB = {}
code = read(A[4] if len(A) > 4 else str(P / 'work/lod/lods.glb'))
for l in M:
    x = M[l][0][M[l][1]].mean(1)
    if l == 'LOD0': LAB[l] = PN[cKDTree((G['v'] @ C.T)[G['f']].mean(1)).query(x)[1]]; continue
    cc, uu = [], []
    for p in next(m for m in code['d']['meshes'] if m['name'] == 'Peasant_' + l)['primitives']: q = p['attributes']; f = code['acc'](p['indices']).reshape(-1, 3).astype(int); cc.append(code['acc'](q['POSITION'])[f].mean(1)); uu.append(code['acc'](q['TEXCOORD_0'])[f].mean(1)[:, 0])
    dd, i = cKDTree(np.concatenate(cc)).query(x); assert dd.max() < float(__import__('os').environ.get('GAP_TOL', 1e-3)), dd.max(); LAB[l] = np.array(['Vest', 'Trousers', 'Skin', 'Boot', 'Cuff', 'Cord', 'Face', 'Hair', 'Eye'])[np.floor(np.concatenate(uu)[i] * 32).astype(int)]
HIGH = M['LOD0'][0][M['LOD0'][1]].mean(1); HIGH = (HIGH[:, 1] > 1.25) & np.isin(LAB['LOD0'], ('Vest', 'Skin'))
VIEW = [(a, e) for e in (-25, -5, 15, 35) for a in range(0, 360, 45)]
def one(a):
    name, t = a; q = Cn['pose'](next(x for x in Cn['d']['animations'] if x['name'] == name), t); X0 = pts(M['LOD0'], q); cx = (X0.min(0) + X0.max(0)) / 2; out = {}
    for l in list(M)[1:]:
        X = pts(M[l], q); F = M[l][1]; n = len(F); c = collections.Counter(); miss = []; worst = (0,); st = np.zeros(4, int); wh = (0,)
        for v in VIEW:
            i0 = ras(X0, M['LOD0'][1], *v, cx); f = ras(X, F, *v, cx); g = ndimage.binary_erosion(i0 >= 0, E7) & (f < 0)
            y = ndimage.binary_erosion((i0 >= 0) & (LAB['LOD0'][i0] == 'Vest'), np.ones((5, 5))) & (f >= 0) & (LAB[l][f] == 'Skin'); h = HIGH[i0] & (i0 >= 0); st += [(g & h).sum(), y.sum(), (y & h).sum(), (i0 >= 0).sum()]; wh = max(wh, (int((g & h).sum()), name, round(t, 2), *v))
            if not g.any(): continue
            k = ras(X, F[:, ::-1], *v, cx)[g]; c.update(k[k >= 0].tolist()); miss += i0[g][k < 0].tolist(); worst = max(worst, (int(g.sum()), name, round(t, 2), *v))
        out[l] = (c, collections.Counter(miss), worst, st, wh)
    return a, out
if __name__ == '__main__':
    jobs = [(x['name'], float(t)) for x in Cn['d']['animations'] if x['name'] != 'Dead' for e in [max(Cn['acc'](y['input'])[-1, 0] for y in x['samplers'])] for t in np.linspace(0, e, 16 if x['name'] in ('Running', 'Walking', 'Death', 'Attack') else 8, endpoint=x['name'] in ('Death', 'Attack'))]
    with Pool(8) as p: res = p.map(one, jobs, chunksize=2)
    G = np.load(P / 'work/rig_split.npz'); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); from scipy.spatial import cKDTree; tr = cKDTree((G['v'] @ C.T)[G['f']].mean(1)); pn = np.array([str(x).split('_')[0].split('.')[0] for x in G['parts']])[G['part'][G['f'][:, 0]]]
    def place(x, r=.1): return tuple(np.round(np.round(x / r) * r, 1) + 0.)
    for l in list(M)[1:]:
        c, m = collections.Counter(), collections.Counter(); by = collections.Counter()
        for (n, t), o in res: c.update(o[l][0]); m.update(o[l][1]); by[n] += sum(o[l][0].values()) + sum(o[l][1].values())
        print(f'== {l}: gap pixels {sum(c.values()) + sum(m.values())}: a back face lies there {sum(c.values())} ({len(c)} faces), nothing there {sum(m.values())}', dict(by)); print('  worst', sorted((o[l][2] for _, o in res), reverse=True)[:6])
        z = sum(o[l][3] for _, o in res); print(f'  SHOULDER gap {z[0]}, skin for vest {z[1]}, of these at the shoulder {z[2]}; worst', sorted((o[l][4] for _, o in res), reverse=True)[:5])
        for tag, cc, (V, F) in (('back face', c, M[l][:2]), ('nothing', m, M['LOD0'][:2])):
            z = collections.Counter()
            for f, k in cc.items(): x = V[F[f]].mean(0); z[(str(pn[tr.query(x)[1]]), place(x))] += k
            print('  ', tag, [(a[0], [float(q) for q in a[1]], k) for a, k in z.most_common(14)])
        if len(A) > 3: (Path(A[3]) / f'gaps.{l}.json').write_text(json.dumps([[int(f), int(k)] for f, k in c.most_common()]))
