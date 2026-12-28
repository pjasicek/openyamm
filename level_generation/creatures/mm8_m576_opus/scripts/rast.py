"""Quick pictures without Blender: shaded views of a triangle mesh by a small C z-buffer (rast.c). Used by every check of this project."""
import ctypes, math, subprocess
from pathlib import Path
import numpy as np
try: from PIL import Image
except ModuleNotFoundError: Image = None      # Blender's Python has none; only the meshes are used there
D = Path(__file__).resolve().parent; SO = D.parent / 'work/rast.so'
if not SO.exists() or SO.stat().st_mtime < (D / 'rast.c').stat().st_mtime: subprocess.run(['gcc', '-O3', '-shared', '-fPIC', '-o', str(SO), str(D / 'rast.c'), '-lm'], check=True)
_l = ctypes.CDLL(str(SO)); ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)
def tri(f):
    """Triangles of a list of polygons (or an array)."""
    if isinstance(f, np.ndarray) and f.ndim == 2 and f.shape[1] == 3: return f
    if isinstance(f, np.ndarray) and f.ndim == 2 and f.shape[1] == 4 and f.min() >= 0: t = f[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3).astype('i4'); return t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 2] != t[:, 0])]
    return np.array([(p[0], p[i], p[i + 1]) for p in f for i in range(1, len(p) - 1) if len({p[0], p[i], p[i + 1]}) == 3], 'i4')
def vnorm(v, f):
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); o = np.zeros_like(v)
    for c in range(3): o[:, c] = sum(np.bincount(f[:, k], n[:, c], len(v)) for k in range(3))
    return o / (np.linalg.norm(o, axis=1)[:, None] + 1e-20)
VIEW = {'front': (0, 0), 'back': (180, 0), 'left': (90, 0), 'right': (-90, 0), 'tq': (35, 5), 'tqr': (-35, 5), 'top': (20, 40), 'btq': (145, 5), 'btqr': (-145, 5), 'low': (-25, -20)}
def view(v, f, col=(.62, .60, .57), az=0, el=0, at=(0, 0, .9), size=1.9, res=700, n=None, persp=0, ss=2, bg=(.17, .185, .21), cull=False, wh=None, buffers=False, light=(.45, .75, .5), paint=None, rest=None):
    """col: one colour, per vertex or per triangle (n,3). az +90 looks at her left side. persp: camera distance in metres (0 = orthographic). wh: width factor."""
    if isinstance(az, str): az, el = VIEW[az]
    a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); u = np.cross(d, r)
    v = np.asarray(v, 'f8'); f = np.asarray(f, 'i4'); n = vnorm(v, f) if n is None else n; R = res * ss; Wd = int(R * (wh or 1)); q = v - np.asarray(at, float); z = -(q @ d)
    s = R / size * (persp / np.maximum(persp + z, 1e-3) if persp else 1); p = np.stack([Wd / 2 + (q @ r) * s, R / 2 - (q @ u) * s, z], 1).astype('f4')
    if persp: p[persp + z < .05, 2] = -1e30
    p = np.ascontiguousarray(p); f = np.ascontiguousarray(f); zb = np.empty(R * Wd, 'f4'); idx = np.empty(R * Wd, 'i4'); bc = np.zeros((R * Wd, 3), 'f4'); _l.rast(ptr(p), ptr(f), len(f), Wd, R, ptr(zb), ptr(idx), ptr(bc))
    hole = np.zeros(R * Wd, bool)
    if cull:                                                       # as the game: back faces are left out; `hole`: a back face lies clearly in front of what is then seen
        ff_ = f.astype('i8'); fn_ = np.cross(v[ff_[:, 1]] - v[ff_[:, 0]], v[ff_[:, 2]] - v[ff_[:, 0]]); fr_ = ((fn_ * (np.asarray(at, float) + d * persp - v[ff_].mean(1))).sum(1) if persp else fn_ @ d) >= 0; z0, i0 = zb.copy(), idx.copy(); keep_ = np.flatnonzero(fr_); fk_ = np.ascontiguousarray(f[keep_]); zb = np.empty(R * Wd, 'f4'); idx = np.empty(R * Wd, 'i4'); bc = np.zeros((R * Wd, 3), 'f4'); _l.rast(ptr(p), ptr(fk_), len(fk_), Wd, R, ptr(zb), ptr(idx), ptr(bc)); idx = np.where(idx >= 0, keep_[np.maximum(idx, 0)], -1).astype('i4'); hole = (i0 >= 0) & ~fr_[np.maximum(i0, 0)] & ((idx < 0) | (np.abs(zb - z0) > .0015))
    h = idx >= 0; t = f[idx[h]]; nn = (n[t] * bc[h][..., None]).sum(1); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; gn = nn @ d; back = gn < 0
    fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); back = ((fn * (np.asarray(at, float) + d * persp - v[t].mean(1))).sum(1) if persp else fn @ d) < 0; nn[back] *= -1
    L = lambda x, y, zz: (lambda w: w / np.linalg.norm(w))(r * x + u * y + d * zz)
    sh = .30 + .62 * np.clip(nn @ L(-light[0], light[1], light[2]), 0, 1) + .16 * np.clip(nn @ L(.8, .1, .4), 0, 1) + .10 * np.clip(nn @ u, 0, 1)
    c = np.asarray(col, float); c = np.broadcast_to(c, (h.sum(), 3)) if c.ndim == 1 else c[idx[h]] if len(c) == len(f) and len(c) != len(v) else (c[t] * bc[h][..., None]).sum(1)
    if paint is not None: c = paint(((v if rest is None else rest)[t] * bc[h][..., None]).sum(1), idx[h], c)
    im = np.empty((R * Wd, 3)); im[:] = bg; im[h] = c * sh[:, None]; im[hole] = [1, 0, 1]; im = im.reshape(R, Wd, 3)
    N = np.zeros((R * Wd, 3)); N[h] = nn; N = N.reshape(R, Wd, 3); Z = np.where(h, zb, np.nan).reshape(R, Wd)      # cavity from the normals, a dark line at depth steps
    g = max(1, ss); cv = np.zeros((R, Wd)); cv[:, g:-g] += (N[:, 2 * g:] - N[:, :-2 * g]) @ r; cv[g:-g] -= (N[2 * g:] - N[:-2 * g]) @ u; zz = np.nan_to_num(Z, nan=9.); st = np.zeros((R, Wd)); st[:, g:-g] = np.abs(zz[:, 2 * g:] - zz[:, :-2 * g]); st[g:-g] = np.maximum(st[g:-g], np.abs(zz[2 * g:] - zz[:-2 * g])); lim = size * .02
    im *= (1 + np.clip(cv, -.5, .4) * .55 * (st < lim))[..., None]; im = np.clip(im, 0, 1) ** (1 / 1.1)
    o = im.reshape(res, ss, Wd // ss, ss, 3).mean((1, 3)) if ss > 1 else im
    return (o, idx.reshape(R, Wd), bc.reshape(R, Wd, 3), zb.reshape(R, Wd)) if buffers else o
def sheet(cells, cols, out, pad=0):
    h, w = cells[0].shape[:2]; o = np.zeros(((len(cells) + cols - 1) // cols * h, cols * w, 3))
    for i, c in enumerate(cells): o[i // cols * h:i // cols * h + h, i % cols * w:i % cols * w + w] = c
    Image.fromarray((np.clip(o, 0, 1) * 255).astype('u1')).save(out)
def portrait(v, f, col, az=0, el=0, at=(0, 0, 1.5), size=.2, res=900, light=None, ss=2, bg=(.43, .43, .43), persp=1.6, paint=None, n=None):
    """a face as in a portrait: large soft key from above, wrapped fill, small sheen; no cavity lines. col per triangle."""
    a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); u = np.cross(d, r); v = np.asarray(v, 'f8'); f = np.asarray(f, 'i4'); n = vnorm(v, f) if n is None else n
    _, idx, bc, zb = view(v, f, (1, 1, 1), az, el, at, size, res, persp=persp, ss=ss, buffers=True); R = res * ss; idx = idx.ravel(); h = idx >= 0; bc = bc.reshape(-1, 3)[h]; t = f[idx[h]]; nn = (n[t] * bc[..., None]).sum(1); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); nn[(fn @ d) < 0] *= -1
    L = lambda x, y, z: (lambda w: w / np.linalg.norm(w))(r * x + u * y + d * z); w = lambda l, k: np.clip((nn @ l + k) / (1 + k), 0, 1); c = np.asarray(col, float)[idx[h]]; c = (c if paint is None else paint((v[t] * bc[..., None]).sum(1), idx[h], c)) ** 2.2
    s = .95 * w(L(-.25, .85, .75), .25)[:, None] * [1, .98, .95] + .28 * w(L(.9, .1, .5), .4)[:, None] * [.95, .97, 1] + .13 * (.5 + .5 * nn[:, 2:]); hv = (lambda x: x / np.linalg.norm(x))(L(-.25, .85, .75) + d); sp = .05 * np.clip(nn @ hv, 0, 1) ** 28
    from scipy.ndimage import gaussian_filter                     # contact shade: what lies deeper than its surroundings, at two widths
    Z = np.where(h, zb.ravel(), np.nan).reshape(R, R); H_ = np.isfinite(Z).astype('f4'); Zf = np.nan_to_num(Z); oc = np.ones((R, R))
    for w_, k_ in ((size * .006, .22), (size * .020, .28)): g = w_ / size * R; m_ = gaussian_filter(Zf * H_, g) / np.maximum(gaussian_filter(H_, g), 1e-3); oc *= 1 - k_ * np.clip((m_ - Zf) * -1 / (w_ * .5), 0, 1)
    s = s * oc.ravel()[h][:, None]
    im = np.empty((R * R, 3)); im[:] = np.array(bg) ** 2.2; im[h] = c * s + sp[:, None]; return np.clip(im.reshape(res, ss, res, ss, 3).mean((1, 3)), 0, 1) ** (1 / 2.2)
