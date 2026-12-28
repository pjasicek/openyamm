"""Quick grey pictures of plain meshes (posed or bind), CPU raster. pic.show([(v_mm, tris, rgb or None)], views, path)"""
from common import *
import ctypes
from PIL import Image, ImageDraw
_r = ctypes.CDLL(str(W / 'raster.so')).projectFaces; _r.argtypes = [ctypes.c_int, ctypes.c_int] + [ctypes.c_void_p] * 5 + [ctypes.c_bool]; _r.restype = None
def rot(az, el):
    a, e = np.radians([az, el]); Z = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); X = np.array([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]]); return (X @ Z)
def one(meshes, az, el, c, span, size, w=None, aa=2, dist=None, cull=True):
    w = w or size; from scipy.spatial.transform import Rotation; B = Rotation.from_euler('ZX', [az, el], degrees=True).as_matrix()[:, [0, 2, 1]]
    V = []; F = []; NN = []; K = []; o = 0
    for m in meshes:
        v, f = m[0], m[1]; n = m[3] if len(m) > 3 else vnormals(v, f); V.append(v); F.append(f + o); NN.append(n); k = m[2] if len(m) > 2 and m[2] is not None else (.42, .42, .42); K.append(np.broadcast_to(k, v.shape)); o += len(v)
    V = (np.vstack(V) - c) @ B; NN = np.vstack(NN) @ B; K = np.vstack(K); F = np.ascontiguousarray(np.vstack(F), 'i4'); S = max(size, w) * aa; p = V.copy(); p[:, 2] += dist or 32000
    if dist: p[:, :2] *= dist / p[:, 2:]
    p[:, :2] = p[:, :2] * [size * aa / span, -size * aa / span] + S / 2; p = np.ascontiguousarray(p, 'f8'); ids = np.full((S, S), -1, 'i4'); bc = np.zeros((S, S, 2), 'f4'); z = np.zeros((S, S), 'f4'); _r(S, len(F), *[x.ctypes.data for x in (F, p, ids, bc, z)], not cull)
    s = ids >= 0; img = np.full((S, S, 3), (41, 50, 62), 'u1'); T = F[ids[s]]; q = np.c_[bc[s], 1 - bc[s].sum(1)]; n = unit(np.einsum('ij,ijk->ik', q, NN[T])); co = np.einsum('ij,ijk->ik', q, K[T])
    li = .20 + np.maximum(0, n @ unit(np.array([.55, .70, -.60]))) * 1.10 + np.maximum(0, n @ unit(np.array([-.83, .26, -.5]))) * .34 + np.maximum(0, n @ unit(np.array([-.65, .4, .76]))) ** 3 * .7
    img[s] = np.clip((co * li[:, None]) ** (1 / 2.2) * 255, 0, 255); l = (S - w * aa) // 2; t = (S - size * aa) // 2; im = Image.fromarray(img[t:t + size * aa, l:l + w * aa]); return im.resize((w, size), Image.LANCZOS)
def show(meshes, views, path, size=800, w=None, cols=None, **k):
    w = w or size; ims = [one(meshes, *v, size, w, **k) for v in views]; cols = cols or len(ims); im = Image.new('RGB', (cols * w, -(-len(ims) // cols) * size))
    for i, x in enumerate(ims): im.paste(x, (i % cols * w, i // cols * size))
    im.save(path, quality=93)
def tris(q): f = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); return f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
