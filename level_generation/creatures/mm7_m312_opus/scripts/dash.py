"""dash.py <glb> [LOD1,LOD2,LOD3] [clip ...] [--pic clip:frame:az:el out.png] : where LOD0 shows cloth and the reduced mesh shows its lining, a leg, the skin or nothing, and where one garment comes through
another (skirt through apron, sleeve through bodice). Front faces only, as the game. A mark counts only where LOD0 shows cloth in the whole 5 x 5 neighbourhood (4 mm grid), so that a moved outline does not count.
Per clip: marked share of LOD0's cloth pixels, worst frame and view. After mm7_m274_opus/scripts/dash.py. Build once: gcc -O3 -shared -fPIC -o work/dash/ras.so scripts/ras.c -lm"""
import sys, json, struct, ctypes, math; from pathlib import Path; import numpy as np; from scipy.spatial import cKDTree; from scipy import ndimage
P = Path(__file__).resolve().parents[1]; L = ctypes.CDLL(str(P / 'work/dash/ras.so')); A = [x for x in sys.argv[1:]]; pic = None
if '--pic' in A: i = A.index('--pic'); pic = A[i + 1:i + 3]; del A[i:i + 3]
src = (P / '../opus_wave/see_through.py').read_text().replace('from mathutils.bvhtree import BVHTree', '').replace('from mathutils import Vector', ''); sys.argv = ['x', '--', A[0]]; exec(src[src.index('import sys'):src.index('g = [(r, e)')])
An = {x['name']: x for x in d['animations']}; LV = [x for x in (A[1] if len(A) > 1 else 'LOD1,LOD2,LOD3').split(',')]; CL = A[2:] or ['Standing', 'Walking', 'Jog', 'Hit', 'Attack', 'Fidget3', 'Death']
g = np.load(P / 'work/rig.npz'); N = np.array([str(x) for x in g['parts']]); fp = N[g['part'][g['f'][:, 0]]].astype('U12'); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); T3 = ((g['v'] + np.load(P / 'work/lace_lift.npy')) @ C.T)[g['f']]
# linings: skirt and apron triangles that look at the body's axis
c_ = T3.mean(1); ax_ = c_ * [1, 0, 1] - [0, 0, .5 * (c_[fp == 'Skirt'][:, 2].min() + c_[fp == 'Skirt'][:, 2].max())]; fn_ = np.cross(T3[:, 1] - T3[:, 0], T3[:, 2] - T3[:, 0]); in_ = (ax_ * fn_).sum(1) < -.1 * np.linalg.norm(ax_, axis=1) * np.linalg.norm(fn_, axis=1); fp[in_ & (fp == 'Skirt')] = 'SkirtIn'; fp[(ax_ * fn_).sum(1) + 0 * c_[:, 0] < 0] = np.where(fp[(ax_ * fn_).sum(1) < 0] == 'Apron', 'ApronIn', fp[(ax_ * fn_).sum(1) < 0])
unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12); nor = lambda t: unit(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]))
rng = np.random.default_rng(1); b_ = np.r_[[[1/3, 1/3, 1/3]], rng.dirichlet([1, 1, 1], 11)]; SP = np.einsum('kc,tcd->ktd', b_, T3).reshape(-1, 3); SI = np.tile(np.arange(len(T3)), len(b_)); SN = nor(T3)[SI]; tree = cKDTree(SP)
OUT = {'Skirt', 'Apron', 'Bodice', 'Band', 'Pocket', 'Sleeve.L', 'Sleeve.R', 'Bow'}; IN = {'SkirtIn', 'ApronIn', 'Leg.L', 'Leg.R', 'Shoe.L', 'Shoe.R', 'Skin', 'Gusset.L', 'Gusset.R'}
SWAP = {'Apron': {'Skirt'}, 'Skirt': {'Apron'}, 'Bodice': {'Skirt', 'Band', 'Apron', 'Sleeve.L', 'Sleeve.R'}, 'Band': {'Skirt', 'Apron'}, 'Pocket': {'Skirt'}, 'Sleeve.L': {'Bodice'}, 'Sleeve.R': {'Bodice'}}      # cloth that must not come through this one
EXACT = None      # labels by the corners' LOD0 parts, from the file before tuck_far.py (same triangle order): UNTUCKED=<glb>
def corner_labels(path):
    b2 = Path(path).read_bytes(); n2 = struct.unpack('<I', b2[12:16])[0]; d2 = json.loads(b2[20:20 + n2]); B2 = b2[28 + n2:]; key = lambda p: [tuple(x) for x in np.round(p, 4).tolist()]; at = {}; out = {}
    def acc2(i): global d, B; o = d, B; d, B = d2, B2; r = acc(i); d, B = o; return r
    for t, n in zip(T3, fp):
        for k in key(t): at.setdefault(k, set()).add(str(n))
    ct = cKDTree(T3.mean(1)); fn = nor(T3); TW = {'Skirt': 'SkirtIn', 'Apron': 'ApronIn'}
    for l in ('LOD1', 'LOD2', 'LOD3'):
        q = []
        for p in next(x for x in d2['meshes'] if x['name'] == 'M312_' + l)['primitives']: q.append(acc2(p['attributes']['POSITION']).astype(float)[acc2(p['indices']).reshape(-1, 3).astype(int)])
        q = np.concatenate(q); n = nor(q); i = ct.query(q.mean(1), k=200)[1]; r = []
        for k in range(len(q)):
            s = set.intersection(*[at.get(x, set()) for x in key(q[k])]) or {str(fp[i[k][0]])}; near = [m for m in i[k] if fp[m] in s] or [i[k][0]]; j = [m for m in near if fn[m] @ n[k] > 0]; r.append(TW[fp[near[0]]] if not j and fp[near[0]] in TW else str(fp[(j or near)[0]]))
        out[l] = np.array(r).astype('U12')
    return out
def mesh(l):
    m = next(x for x in d['meshes'] if x['name'] == 'M312' + ('' if l == 'LOD0' else '_' + l)); V, F, J, W, o = [], [], [], [], 0
    for p in m['primitives']:
        q = p['attributes']; v = acc(q['POSITION']); j, w = [], []
        for s in '01':
            if 'JOINTS_' + s in q: a = acc(q['WEIGHTS_' + s]).astype(float); t = d['accessors'][q['WEIGHTS_' + s]]['componentType']; j.append(acc(q['JOINTS_' + s]).astype(int)); w.append(a / {5121: 255, 5123: 65535, 5126: 1}[t])
        j, w = np.hstack(j), np.hstack(w); j = np.pad(j, ((0, 0), (0, 8 - j.shape[1]))); w = np.pad(w, ((0, 0), (0, 8 - w.shape[1]))); V.append(v); F.append(acc(p['indices']).reshape(-1, 3).astype(np.int32) + o); J.append(j); W.append(w); o += len(v)
    V, F, J, W = map(np.concatenate, (V, F, J, W)); t = V[F].astype(float); n = nor(t); vote = [{} for _ in F]
    for b in ((1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)):
        D, i = tree.query(np.einsum('c,tcd->td', b, t), k=40); s = D + np.where((SN[i] * n[:, None]).sum(-1) < .3, .06, 0); k = s.argmin(1)
        for f, (x, y) in enumerate(zip(fp[SI[i[np.arange(len(F)), k]]], s.min(1))): vote[f][x] = vote[f].get(x, 0) + 1 / (y + .002)
    lab = np.array([max(x, key=x.get) for x in vote])
    if EXACT is not None and l != 'LOD0': lab = EXACT[l]; assert len(lab) == len(F)
    return V, F.astype(np.int32).copy(), J, W, lab
R = 250.; H = 640
def shot(M, q, az, el, cx):
    V, F, J, W, lab = M; X = np.einsum('vk,vkab,vb->va', W, q[J][:, :, :3], np.c_[V, np.ones(len(V))]); z, e = math.radians(az), math.radians(el); D = -np.array([math.sin(z) * math.cos(e), math.sin(e), math.cos(z) * math.cos(e)]); u = unit(np.cross(D, [0, 1, 0])); w = np.cross(u, D)
    S = np.ascontiguousarray(np.c_[(X - cx) @ u * R + H / 2, (X - cx) @ w * R + H / 2, X @ D]); zb = np.empty((H, H), 'f4'); i = np.empty((H, H), 'i4'); L.ras(S.ctypes.data_as(ctypes.c_void_p), F.ctypes.data_as(ctypes.c_void_p), len(F), H, H, zb.ctypes.data_as(ctypes.c_void_p), i.ctypes.data_as(ctypes.c_void_p)); return i, X
import os; EXACT = corner_labels(os.environ['UNTUCKED']) if os.environ.get('UNTUCKED') else None
VIEW = [(a, e) for e in (-5, 25) for a in range(0, 360, 45)]; M0 = mesh('LOD0'); isout = lambda M, i: np.where(i < 0, False, np.isin(M[4], list(OUT))[i]); isin = lambda M, i: (i < 0) | np.isin(M[4], list(IN))[i]
def marks(M, q, az, el):
    c = (np.array([0, 1., 0])); X = np.einsum('ab,b->a', q[1][:3], np.r_[c, 1]); X = np.array([X[0], max(X[1], .7), X[2]]); i0, _ = shot(M0, q, az, el, X); i1, _ = shot(M, q, az, el, X); o = isout(M0, i0); E = np.ones((5, 5)); k = ndimage.binary_erosion(o, E) & isin(M, i1)
    l1 = np.where(i1 < 0, '', M[4][i1]); l0 = np.where(i0 < 0, '', M0[4][i0])
    for a, bad in SWAP.items(): k |= ndimage.binary_erosion(l0 == a, E) & np.isin(l1, list(bad))
    k |= ndimage.binary_erosion(i0 >= 0, E) & (i1 < 0)      # a hole anywhere
    return o, k, i0, i1
def seen(M, name=None):
    """Pixels each triangle shows over all clips, 26 views each (front faces only)."""
    n = np.zeros(len(M[1]), int)
    for c in An:
        e = times(An[c])
        for t in np.linspace(0, e, 9 if c == 'Death' else 5, endpoint=c == 'Death'):
            q = pose(An[c], t); X = q[1][:3] @ np.array([0, 1., 0, 1]); X[1] = max(X[1], .7)
            for az, el in [(a, e_) for e_ in (-25, 15, 45) for a in range(0, 360, 45)] + [(0, -60), (0, 80)]: i, _ = shot(M, q, az, el, X); n += np.bincount(i[i >= 0], minlength=len(n))
    return n
def times(an): e = max(acc(s['input'])[-1, 0] for s in an['samplers']); return e
if __name__ == '__main__':
    for l in LV:
        M = mesh(l); tot = {}; print('==', l, len(M[1]), 'triangles', {str(x): int(n) for x, n in zip(*np.unique(M[4], return_counts=True)) if x in OUT | IN})
        for c in CL:
            an = An[c]; e = times(an); s = n = h = 0; worst = (0,); by = {}
            for t in np.linspace(0, e, 12 if c == 'Death' else 8, endpoint=c in ('Death',)):
                q = pose(an, t)
                for az, el in VIEW:
                    o, k, i0, i1 = marks(M, q, az, el); s += k.sum(); n += o.sum(); h += (k & (i1 < 0)).sum(); worst = max(worst, (int(k.sum()), round(float(t), 3), az, el))
                    for y in range(1):
                        ii, jj = np.nonzero(k); a = np.where(i1[ii, jj] < 0, 'hole', M[4][i1[ii, jj]]); b0 = M0[4][i0[ii, jj]]
                        for x, m in zip(*np.unique(np.char.add(np.char.add(b0.astype(str), '<'), a.astype(str)), return_counts=True)): by[str(x)] = by.get(str(x), 0) + int(m)
            print(f'{l} {c:9s} marks {s / n * 100:6.3f} % ({s} px, holes {h}) worst {worst}', dict(sorted(by.items(), key=lambda x: -x[1])[:5]), flush=True)
