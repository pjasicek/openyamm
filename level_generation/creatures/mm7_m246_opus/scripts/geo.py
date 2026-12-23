"""Mesh on every frame: skinning, a small renderer, and mesh against mesh. Shared by clips.py, film.py and gate.py (no Blender needed)."""
import ctypes, subprocess
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; so = P / 'work/geo.so'; src = P / 'scripts/geo.c'
if not so.exists() or so.stat().st_mtime < src.stat().st_mtime: subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', str(src), '-o', str(so), '-lm'], check=True)
L = ctypes.CDLL(str(so)); fp = np.ctypeslib.ndpointer(np.float32, flags='C'); ip = np.ctypeslib.ndpointer(np.int32, flags='C'); bp_ = np.ctypeslib.ndpointer(np.uint8, flags='C'); I = ctypes.c_int
L.raster.argtypes = [fp, fp, ip, fp, I, fp, fp, I, I]; L.raster.restype = None; L.cross.argtypes = [fp, ip, I, fp, ip, I, bp_, bp_]; L.cross.restype = I; L.sdist.argtypes = [fp, I, fp, ip, I, ctypes.c_float, fp, ip]; L.sdist.restype = None
F32, I32 = (lambda a: np.ascontiguousarray(a, np.float32)), (lambda a: np.ascontiguousarray(a, np.int32))
g = np.load(P / 'work/rig.npz'); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; PARTS = [str(x) for x in g['parts']]; PV = np.array(PARTS)[g['part']]; V, W, T, BR, Bp = g['v'], g['w'], g['f'], g['R'], g['pos']; PF = PV[T[:, 0]]; SV, SF, SCOL = g['sv'], g['sf'], g['scol']
def skin(R, p):
    """R (n,J,3,3), p (n,J,3) -> body (n,V,3) and sword (n,S,3) vertices."""
    R, p = np.asarray(R), np.asarray(p); one = R.ndim == 3
    if one: R, p = R[None], p[None]
    A = R @ BR.transpose(0, 2, 1); t = p - np.einsum('njab,jb->nja', A, Bp); b = np.einsum('vj,njab,vb->nva', W, A, V, optimize=True) + np.einsum('vj,nja->nva', W, t, optimize=True); s = np.einsum('nab,vb->nva', R[:, ix['Sword']], SV) + p[:, ix['Sword']][:, None]; return (b[0], s[0]) if one else (b, s)
def vnormals(X, F):
    n = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); o = np.zeros_like(X); [np.add.at(o, F[:, k], n) for k in range(3)]; return o / (np.linalg.norm(o, axis=1)[:, None] + 1e-12)
def overlap(XA, FA, XB, FB):
    ma, mb = np.zeros(len(FA), np.uint8), np.zeros(len(FB), np.uint8); n = L.cross(F32(XA), I32(FA), len(FA), F32(XB), I32(FB), len(FB), ma, mb); return n, ma.astype(bool), mb.astype(bool)
def sdist(p, X, F, limit=.12): o = np.zeros(len(p), np.float32); k = np.zeros(len(p), np.int32); L.sdist(F32(p), len(p), F32(X), I32(F), len(F), limit, o, k); return o, k
_h = np.char.startswith(PF, 'Hair'); _n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); _c = V[T].mean(1); _ax = V[np.unique(T[_h])].mean(0) * [0, 1, 0] - [0, .06, 0]
HAIR_OUT = np.unique(T[_h & (((_c - _ax) * [1, 1, 0] * _n).sum(1) > 0)]); HAIR_ON = np.char.startswith(PF, 'Vest') | np.char.startswith(PF, 'Trim_neck') | np.char.startswith(PF, 'Trim_arm.R') | np.char.startswith(PF, 'Baldric')
def hair_depth(x):
    """How deep (m) the outer side of the hair lies under the vest, its rims or the strap."""
    F = T[HAIR_ON]; p = x[HAIR_OUT]; d, j = sdist(p, x, F, .05); q = x[F[np.clip(j, 0, None)]]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; u = p - q.mean(1); s = np.linalg.norm(u - (u * n).sum(1)[:, None] * n, axis=1); return max(0., -float(np.where((j >= 0) & (s < .03), d, 1).min()))
LF_ = P / 'work/lining.npz'; LT = np.load(LF_) if LF_.exists() else None; LT = LT['tri'] if LT is not None and 'n' in LT and int(LT['n']) == len(T) else np.zeros(0, int)      # triangles with a reversed twin
FACES = np.concatenate([T, SF + len(V), T[LT][:, ::-1]]); COLS = np.clip(np.concatenate([g['col'], SCOL, g['col'][LT] * .55]).astype(float) ** (1 / 2.2), 0, 1)
def render(body, sword, az, el, at, size, S=300, floor=True, ss_=2, bg=(.17, .19, .215)):
    """Orthographic picture (S,S,3): az 0 = front, 90 = his left, -90 = his right."""
    K = S * ss_; X = np.concatenate([body, sword]); N = np.concatenate([vnormals(body, T), vnormals(sword, SF)]); z, e = np.radians(az), np.radians(el); d = np.array([np.sin(z) * np.cos(e), -np.cos(z) * np.cos(e), np.sin(e)]); r = np.array([np.cos(z), np.sin(z), 0]); u = np.cross(d, r) * -1; u = u if u[2] >= 0 else -u; q = X - np.asarray(at)
    s = np.c_[K / 2 + q @ r * K / size, K / 2 - q @ u * K / size, -(q @ d)]; n = np.c_[N @ r, N @ u, N @ d]; img = np.empty((K, K, 3), np.float32); img[:] = bg; zb = np.full((K, K), 1e9, np.float32)
    if floor:
        c = np.array([[a, b, 0] for a in (-2.5, 2.5) for b in (-2.5, 2.5)]) + [at[0], at[1], 0]; q = c - np.asarray(at); fs = np.c_[K / 2 + q @ r * K / size, K / 2 - q @ u * K / size, -(q @ d)]; L.raster(F32(fs), F32(np.tile([0, .5, .8], (4, 1))), I32([[0, 1, 2], [1, 3, 2]]), F32([[.20, .20, .19]] * 2), 2, img, zb, K, K)
    fr = np.cross(X[FACES[:, 1]] - X[FACES[:, 0]], X[FACES[:, 2]] - X[FACES[:, 0]]) @ d > 0      # front faces only, as the game draws
    L.raster(F32(s), F32(n), I32(FACES[fr]), F32(COLS[fr]), int(fr.sum()), img, zb, K, K); return np.clip(img.reshape(S, ss_, S, ss_, 3).mean((1, 3)), 0, 1)
