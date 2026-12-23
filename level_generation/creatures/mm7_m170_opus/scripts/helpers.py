"""Shared by parts.py and head.py: opens the body and holds the loft helpers."""
import bpy, bmesh, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/body.blend')); body = bpy.data.objects['Body']; sc = bpy.context.scene
J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((P / 'work/body_joints.json').read_text()).items()}
BV = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
COL = {'skin': (.42, .38, .39), 'nail': (.02, .02, .025), 'eye': (.75, .8, .82), 'hair': (.012, .012, .015), 'robe': (.05, .22, .03), 'banner': (.045, .045, .012), 'gold': (.62, .36, .08), 'cap': (.62, .27, .03),
       'black': (.012, .012, .014), 'rope': (.62, .30, .05), 'teal': (.02, .38, .36), 'shoe': (.03, .025, .02), 'lining': (.02, .06, .015)}
def mat(n):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color = (*COL[n], 1); return m
BELT = 1.020; DB = 1.095 - BELT      # the rope belt sits this much lower than it was first shaped for
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def obj(name, v, f, m, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, x)) for x in v], [], [tuple(map(int, x)) for x in f]); me.validate()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(mat(m))
    if LAST.get('g'): o['grid'] = LAST.pop('g')                 # low.py thins the same grid
    for p in me.polygons: p.use_smooth = smooth
    return o
LAST = {}
def grid(rows, close_u=True, close_v=False, cap0=False, cap1=False):
    """rows: (R, S, 3). Quads between rings; returns verts, faces. Normals point out when u runs counter-clockwise seen from the row direction's tip."""
    R, S = rows.shape[:2]; v = rows.reshape(-1, 3).tolist(); f = []; LAST['g'] = [R, S, int(close_u), int(close_v), int(cap0), int(cap1)]
    for r in range(R if close_v else R - 1):
        r2 = (r + 1) % R
        for s in range(S if close_u else S - 1):
            t = (s + 1) % S; f.append((r * S + s, r * S + t, r2 * S + t, r2 * S + s))
    if cap0: v.append(rows[0].mean(0)); c = len(v) - 1; f += [(c, (s + 1) % S, s) for s in range(S)]
    if cap1: v.append(rows[-1].mean(0)); c = len(v) - 1; k = (R - 1) * S; f += [(c, k + s, k + (s + 1) % S) for s in range(S)]
    return np.array(v), f
def fix(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def spline(pts, n):
    """Catmull-Rom through points."""
    p = np.asarray(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[1:-1], axis=0), axis=1))]
    out = []
    for x in np.linspace(0, d[-1], n):
        i = min(np.searchsorted(d, x, 'right') - 1, len(d) - 2); t = (x - d[i]) / (d[i + 1] - d[i]); a, b, c, e = p[i:i + 4]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    return np.array(out)
def frames(c, up):
    t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.empty_like(t); u = np.asarray(up, float)
    for i in range(len(c)): u = u - t[i] * (u @ t[i]); u /= np.linalg.norm(u); n[i] = u
    return t, n, np.cross(t, n)
def noise(x, y, seed, k=5, lo=1.0, hi=3.0):
    g = np.random.default_rng(seed); o = 0
    for _ in range(k): a, b, p, w = g.uniform(lo, hi), g.uniform(-hi, hi), g.uniform(0, 6.28), g.uniform(.5, 1); o = o + w * np.sin(a * x + b * y + p)
    return o / k

def tube(name, c, rad, m, up=(0, 0, 1), S=14, closed=False, sq=1.0):
    c = np.asarray(c); t, n, b = frames(c, up)
    if closed:
        t = np.roll(c, -1, 0) - np.roll(c, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.tile(np.asarray(up, float), (len(c), 1)); n -= t * (n * t).sum(1)[:, None]; n /= np.linalg.norm(n, axis=1)[:, None]; b = np.cross(t, n)
    a = np.linspace(0, 2 * math.pi, S, endpoint=False); rad = np.broadcast_to(rad, len(c)); rows = np.array([c[i] + np.outer(np.cos(a) * rad[i], n[i]) + np.outer(np.sin(a) * rad[i] * sq, b[i]) for i in range(len(c))])
    v, f = grid(rows, close_v=closed, cap0=not closed, cap1=not closed); return fix(obj(name, v, f, m))

class cKDTree:                                             # Blender has no scipy
    def __init__(self, pts):
        from mathutils.kdtree import KDTree
        pts = np.asarray(pts, float); self.k = KDTree(len(pts)); [self.k.insert((*p, 0)[:3], i) for i, p in enumerate(pts)]; self.k.balance()
    def query(self, q): r = [self.k.find((*p, 0)[:3]) for p in np.asarray(q, float)]; return np.array([x[2] for x in r]), np.array([x[1] for x in r])
