"""Fast pictures and mesh tests without Blender (so they need no heavy-job slot): Scene.view() draws posed triangles, nearest() gives
signed distances, pierce() finds crossing edges. Compiles fast.c on first use."""
import ctypes, subprocess
from pathlib import Path
import numpy as np
from PIL import Image
H_ = Path(__file__).resolve().parent; SO = H_.parents[1] / 'work/cr/fast.so'
if not SO.exists() or SO.stat().st_mtime < (H_ / 'fast.c').stat().st_mtime: subprocess.run(['gcc', '-O3', '-ffast-math', '-march=native', '-shared', '-fPIC', '-o', str(SO), str(H_ / 'fast.c'), '-lm'], check=True)
C = ctypes.CDLL(str(SO)); pf = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_float)); pi = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_int))
BG = np.array([.10, .115, .135], 'f4')
def view_axes(az, el):
    """Camera at azimuth az (0 front, 90 his left side) and elevation el, degrees: right, up, towards-camera."""
    a, e = np.radians(az), np.radians(el); d = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]); r = np.array([np.cos(a), np.sin(a), 0]); return r, np.cross(d, r), d
class Faces(np.ndarray):
    """Triangles that bring the normals of their points along (N), for draw()."""
def vnormals(v, f, group=None):
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); N = np.zeros_like(v); [np.add.at(N, f[:, i], n) for i in range(3)]; return N / (np.linalg.norm(N, axis=1)[:, None] + 1e-12)
def draw(v, f, col, az, el, at, size, res=400, ss=2, cull=True, N=None, bg=BG, persp=None):
    """Orthographic (or perspective from distance `persp`) picture, height `size` metres at the target. col: per face."""
    r, u, d = view_axes(az, el); R = res * ss; q = v - np.asarray(at, float); x, y, z = q @ r, q @ u, -(q @ d)
    if persp: k = persp / np.maximum(persp + z, .05); x, y = x * k, y * k
    s = R / size; P = np.c_[R / 2 + x * s, R / 2 - y * s, z].astype('f4'); N = getattr(f, 'N', None) if N is None else N; N = vnormals(v, f) if N is None else N; L = np.array([*(-.45 * r + .55 * u + .70 * d), *(.8 * r + .1 * u + .3 * d), *(-.25 * r + .35 * u + .90 * d)], 'f4'); 
    for i in range(3): L[3 * i:3 * i + 3] /= np.linalg.norm(L[3 * i:3 * i + 3])
    t = P[f[:, [0, 2, 1]]].reshape(-1, 9).copy(order='C'); n = N[f[:, [0, 2, 1]]].reshape(-1, 9).astype('f4').copy(order='C'); c = np.ascontiguousarray(col, 'f4'); zb = np.full(R * R, 1e9, 'f4'); im = np.tile(bg, (R * R, 1)).astype('f4'); idb = np.full(R * R, -1, 'i4')
    C.raster(len(f), pf(t), pf(n), pf(c), R, R, pf(zb), pf(im), pi(idb), pf(L), int(cull)); im = im.reshape(R, R, 3); Z = zb.reshape(R, R); e = np.zeros((R, R)); e[1:, :] += np.clip((Z[1:] - Z[:-1]) - .012, 0, .05); e[:-1, :] += np.clip((Z[:-1] - Z[1:]) - .012, 0, .05); e[:, 1:] += np.clip((Z[:, 1:] - Z[:, :-1]) - .012, 0, .05); e[:, :-1] += np.clip((Z[:, :-1] - Z[:, 1:]) - .012, 0, .05)
    im = im * (1 - np.clip(e * 9, 0, .45))[..., None] if (Z < 1e8).any() else im; im = im.reshape(res, ss, res, ss, 3).mean((1, 3)); return np.clip(im, 0, 1) ** (1 / 2.2)
def nearest(P, v, f, R=.05):
    P = np.ascontiguousarray(P, 'f4'); t = np.ascontiguousarray(v[f].reshape(-1, 9), 'f4'); d = np.empty(len(P), 'f4'); h = np.empty(len(P), 'i4'); C.nearest(len(P), pf(P), len(t), pf(t), ctypes.c_float(R), pf(d), pi(h)); return d, h
def pierce(v1, e1, v2, f2):
    E = np.ascontiguousarray(v1[e1].reshape(-1, 6), 'f4'); t = np.ascontiguousarray(v2[f2].reshape(-1, 9), 'f4'); fl = np.zeros(len(E), 'u1'); C.pierce(len(E), pf(E), len(t), pf(t), fl.ctypes.data_as(ctypes.POINTER(ctypes.c_ubyte))); return fl.astype(bool)
def cast(O, D, v, f, far=True):
    D = np.asarray(D, 'f8'); r = np.ascontiguousarray(np.concatenate([np.broadcast_to(np.asarray(O, 'f8'), D.shape), D], -1).reshape(-1, 6)); t = np.ascontiguousarray(v[f].reshape(-1, 9), 'f8'); o = np.empty(len(r)); q = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_double)); C.cast(len(r), q(r), len(t), q(t), int(far), q(o)); return np.where(o < 0, np.nan, o).reshape(D.shape[:-1])
def edges(f): e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); return np.unique(e, axis=0)
def save(rows, out):
    w = max(sum(x.shape[1] for x in r) for r in rows); im = np.concatenate([np.concatenate([*r, np.zeros((r[0].shape[0], w - sum(x.shape[1] for x in r), 3))], 1) for r in rows]); Image.fromarray((im * 255).astype('u1')).save(out); print('PICTURE', out, im.shape[1], 'x', im.shape[0])

def winding(p, V, F):
    """How often the surface goes round each point (1 inside, 0 outside; open edges give parts of it)."""
    a = V[F] [None] - np.asarray(p, float)[:, None, None]; l = np.linalg.norm(a, axis=-1); x, y, z = a[:, :, 0], a[:, :, 1], a[:, :, 2]; d = (x * np.cross(y, z)).sum(-1); e = l.prod(-1) + (x * y).sum(-1) * l[..., 2] + (y * z).sum(-1) * l[..., 0] + (z * x).sum(-1) * l[..., 1]; return np.abs(np.arctan2(d, e).sum(1) / (2 * np.pi))
def inside(p, V, F, ALL, lim):
    """nearest() against the faces F, but a point counts as inside (negative) only if the whole surface ALL goes round it: beside a cut edge the sign of the nearest face says nothing."""
    d, h = nearest(p, V, F, lim); d = d.copy(); b = np.flatnonzero(d < 0)
    if len(b): w = winding(np.asarray(p)[b], V, ALL); d[b[w < .5]] = np.abs(d[b[w < .5]])
    return d, h
