"""Texture step, shared: frozen meshes, texel lookup, raster, material numbers. Metres, bind space; image row = v * size (glTF)."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from common import *
import ctypes
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree
from bvh import Tree
import os; BEFORE = bool(os.environ.get('BEFORE'))          # BEFORE=1 makes the faulty state again for the fix log: no neck set, no matching of the skin tone, blood inside the recolour mask
F2 = W / 'f2'; PT = W / 'paint'; RP = P / 'references_repaint'; Image.MAX_IMAGE_PIXELS = None; G_ = ndimage.gaussian_filter
_r = ctypes.CDLL(str(W / 'raster.so')).projectFaces; _r.argtypes = [ctypes.c_int, ctypes.c_int] + [ctypes.c_void_p] * 5 + [ctypes.c_bool]; _r.restype = None
MAT = ['flesh', 'tendon', 'clot', 'skin', 'bone', 'cloth', 'cord', 'marrow', 'teeth', 'eye']; L = np.array([.2126, .7152, .0722])
def raster(p, f, S, two=False):
    """p in pixels (x, y, depth > 0). Returns triangle per pixel, barycentrics (3), 1/depth."""
    p = np.ascontiguousarray(p, 'f8'); f = np.ascontiguousarray(f, 'i4'); ids = np.full((S, S), -1, 'i4'); bc = np.zeros((S, S, 2), 'f4'); z = np.zeros((S, S), 'f4'); _r(S, len(f), *[x.ctypes.data for x in (f, p, ids, bc, z)], two); return ids, np.dstack([bc, 1 - bc.sum(2)]), z
OLDGEO = [False]          # True: the shape the pictures were painted on (before softplaces.py); neck and blind were painted on the final one
def mesh(name): return dict(np.load(F2 / ('club.npz' if name == 'Club' else 'body_paint.npz' if OLDGEO[0] and (F2 / 'body_paint.npz').exists() else 'body.npz')))
GROUPS = dict(Trousers=(('Seat', 'L trouser', 'R trouser'), .012), Wounds=(('Wounds',), .012), ShinFlesh=(('Knee', 'Shreds', 'Ankle'), .010), Stump=(('Stump',), .008), Shins=(('Shins',), .005), Tendons=(('Tendons',), .003), Splinters=(('Stump splinters',), .005), Ribs=(('Ribs',), .006), Flank=(('Flank',), .012), Rope=(('Rope',), .010), Knot=(('Knot',), .006), Band=(('Band',), .006),
              Hand=(('Palm', 'Thumb', 'Digit1', 'Digit2', 'Digit3', 'Digit4'), .0022), Skin=(('Skull', 'Torso', 'L arm', 'R arm', 'L foot', 'R foot', 'L heel', 'R heel', 'L toes', 'R toes'), .005), ElbowSkin=(('Club',), .005), LooseHand=(('Loose digits',), .002), Elbow=(('Elbow',), .010), **{'Elbow splinters': (('Elbow splinters',), .005)})
class Sheet:
    """All texels of one UV sheet at a given size: y, x, triangle, barycentrics, position, smooth normal, part of the nearest corner."""
    def __init__(s, name, size):
        m = mesh(name); u = np.load(F2 / f'uv_{name}.npz'); s.name, s.S, s.m = name, size, m; s.uv = u['uv'].astype(float); s.fid = u['fid']; s.f = m['f'].astype(int)[s.fid]; q = np.c_[s.uv.reshape(-1, 2) * size, np.ones(s.uv.size // 2)]; ids, bc, _ = raster(q, np.arange(len(q)).reshape(-1, 3), size, True); s.y, s.x = np.nonzero(ids >= 0); s.i = ids[s.y, s.x]; s.b = bc[s.y, s.x].astype(float); s.vi = s.f[s.i]
        s.p = s.mix(m['v']); s.n = unit(s.mix(m['n'])); s.part = m['part'][s.vi[np.arange(len(s.i)), s.b.argmax(1)]]; s.own = ids >= 0; s.lin = (np.load(F2 / 'lining.npy') if name != 'Club' else np.zeros(len(m['f']), bool))[s.fid][s.i]
    def mix(s, a): return np.einsum('ij,ijk->ik', s.b, np.asarray(a, float)[s.vi])
    def image(s, a, fill=True):
        a = np.asarray(a); im = np.zeros((s.S, s.S) + a.shape[1:], a.dtype); im[s.y, s.x] = a
        if fill: im = im[tuple(ndimage.distance_transform_edt(~s.own, return_distances=False, return_indices=True))]
        return im
    def frame(s):
        """tangent along +u, bitangent UP the image (against +v): the glTF rule and that of fs_model.sc"""
        d = s.m['v'][s.f][:, 1:] - s.m['v'][s.f][:, :1]; e = s.uv[:, 1:] - s.uv[:, :1]; TB = np.linalg.inv(e) @ d; T, B = TB[s.i, 0], -TB[s.i, 1]; T = unit(T - s.n * (T * s.n).sum(1)[:, None]); B2 = np.cross(s.n, T); B2 *= np.sign((B2 * B).sum(1))[:, None]; return T, B2
