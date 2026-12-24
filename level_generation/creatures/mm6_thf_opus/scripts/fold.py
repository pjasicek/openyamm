"""fold.py <out.png> <frames a,b,c> [clip=Death] [clips=<npz>] [sim=<npy>] [az=160:55,200:55,20:55]: the cloak alone against the body, outer cloth green, lining red, body grey, shaded; one row per view. sim=: the
simulated sheet instead of the skinned one. Prints per frame how much lining shows above the shoulders (cm2, from above; the open front below the mantle does not count)."""
import ctypes, sys; from pathlib import Path; import numpy as np; from PIL import Image
P = Path(__file__).resolve().parents[1]; kw = dict(a.split('=') for a in sys.argv[3:]); CL = kw.get('clip', 'Death'); g = np.load(P / 'work/frozen/rig.npz'); c = np.load(kw.get('clips', P / 'work/frozen/clips.npz')); RAS = ctypes.CDLL(str(P / 'work/ras.so'))      # gcc -O2 -shared -fPIC -o work/ras.so scripts/reduce/ras.c -lm
NM = [str(x) for x in g['names']]; PT = [str(x) for x in g['parts']]; V, W, F = g['v'].astype(float), g['w'], g['f']; R, p = c[CL + '|R'], c[CL + '|p']; part = g['part'][F[:, 0]]; ck = np.nonzero(g['part'] == PT.index('Cloak'))[0]; nO = int(g['src'].max()) + 1; CLO = part == PT.index('Cloak'); LIN = CLO & (F.min(1) >= ck[0] + nO)
if 'sim' in kw: sys.path.insert(0, str(P / 'scripts')); import clothlib as cl; Q = np.load(kw['sim']); ST = cl.build()['tri'][:, ::-1]
def pose(f):
    A = R[f] @ g['R'].transpose(0, 2, 1); X = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ (p[f] - np.einsum('jab,jb->ja', A, g['pos']))
    if 'sim' not in kw: return X[F[~LIN]], np.where(CLO[~LIN], 1, 0), p[f][NM.index('Bip01 Neck')]
    return np.r_[X[F[~CLO]], Q[f][ST]], np.r_[np.zeros((~CLO).sum(), int), np.ones(len(ST), int)], p[f][NM.index('Bip01 Neck')]
def look(T, k, c0, az, el, px=300, size=1.0):
    a, e = np.radians(az), np.radians(el); d = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]); r = np.array([np.cos(a), np.sin(a), 0]); u = np.cross(d, r); Y = T - c0; xy = np.stack([Y @ r / size * px + px / 2, -(Y @ u) / size * px + px / 2], -1); z = Y @ d; D = np.full((px, px), -9., 'f4'); I = np.full((px, px), -1, 'i4'); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; q = n @ d
    e_ = (xy[:, 1, 0] - xy[:, 0, 0]) * (xy[:, 2, 1] - xy[:, 0, 1]) - (xy[:, 2, 0] - xy[:, 0, 0]) * (xy[:, 1, 1] - xy[:, 0, 1]); s = e_ < 0; xy[s], z[s] = xy[s][:, ::-1], z[s][:, ::-1]; ad = lambda x, t: np.ascontiguousarray(x).ctypes.data_as(ctypes.POINTER(t)); xy, z = np.ascontiguousarray(xy, 'f8'), np.ascontiguousarray(z, 'f8'); RAS.ras(len(xy), ad(xy, ctypes.c_double), ad(z, ctypes.c_double), px, px, D.ctypes.data_as(ctypes.POINTER(ctypes.c_float)), I.ctypes.data_as(ctypes.POINTER(ctypes.c_int)))
    h = I >= 0; K, q = k[I], q[I]; col = np.where((K == 0)[..., None], [150, 150, 150], np.where((q > 0)[..., None], [90, 170, 90], [220, 60, 50])); im = np.where(h[..., None], col * (.35 + .65 * np.abs(q))[..., None], 60); g_ = (np.arange(px) + .5 - px / 2) / px * size; X = c0 + r * g_[None, :, None] - u * g_[:, None, None] + d * D[..., None]
    return im.astype('u1'), h & (K == 1) & (q < 0), X
C_ = np.load(P / 'work/cloak_low.npz'); DV_ = np.load(P / 'work/drape.npz')
def score(f):
    """Lining of the mantle (cloth less than .62 m below the collar) seen from outside: worst and mean cm2 over 8 sides at 55 degrees."""
    T, k, c0 = pose(f); m = (VC < .62) & (VC > .10); k = k.copy(); k[(k == 1)] = np.where(m, 1, 2); out = [float(look(T, k, c0, az, el, px=200)[1].sum()) / 4 for el, azs in ((55, range(0, 360, 45)),) for az in azs]; return max(out), sum(out) / len(out)
FL = F[~LIN]; VC = DV_['v'][ST].mean(1) if 'sim' in kw else C_['UV'][:nO, 1][FL[CLO[~LIN]] - ck[0]].mean(1)
if sys.argv[2] == 'score':
    s = np.array([score(f) for f in range(0, len(R))]); print(Path(kw.get('sim', kw.get('clips', 'frozen'))).stem, CL, 'mantle lining seen cm2: worst per frame', ' '.join(f'{x:.0f}' for x in s[:, 0]), '| sum', round(s[:, 0].sum()), 'mean', round(s[:, 1].sum())); sys.exit(0)
FR = [int(x) for x in sys.argv[2].split(',')]; views = [tuple(map(float, v.split(':'))) for v in kw.get('az', '160:55,200:55,20:55').split(',')]; rows = [[] for _ in views]
for f in FR:
    T, k, c0 = pose(f); out = []
    for r, (az, el) in enumerate(views): im, red, X = look(T, k, c0, az, el); rows[r].append(im); m = red & (np.linalg.norm((X - c0)[..., :2], axis=-1) < .42) & (X[..., 2] > c0[2] - .16); out.append(round(float(m.sum()) / 9))
    print(CL, f, 'lining near the shoulders cm2', out)
Image.fromarray(np.concatenate([np.concatenate(r, 1) for r in rows], 0)).save(sys.argv[1])
