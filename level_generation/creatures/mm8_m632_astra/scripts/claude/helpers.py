"""From the accepted mm6_dwa1_opus/scripts/helpers.py. Shared by head.py and gear.py: opens the body and holds the loft helpers and the outline of the trunk under the tunic."""
import bpy, bmesh, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[2]
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/claude/body.blend')); body = bpy.data.objects['Body']; sc = bpy.context.scene
J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((P / 'work/claude/body_joints.json').read_text()).items()}
BV = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
COL = {'steel': (.36, .38, .42), 'gold': (.62, .40, .10), 'cloth': (.10, .26, .07), 'trimL': (.72, .64, .55), 'trimD': (.10, .06, .045), 'lace': (.035, .05, .035), 'leather': (.27, .085, .045), 'boot': (.25, .085, .045), 'cuff': (.46, .28, .10), 'sole': (.10, .05, .03),
       'hose': (.055, .16, .16), 'hair': (.62, .61, .58), 'skin': (.40, .17, .085), 'eye': (.8, .8, .78), 'iris': (.09, .055, .03), 'pupil': (.01, .01, .01)}
def mat(n):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color = (*COL[n], 1); return m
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
def outward(o, c):
    """An open shell that surrounds c must show its outer side: recalc_face_normals guesses wrong when one end is open (hair cap and rings were inside out, so the game would not have drawn them)."""
    me = o.data; s = sum(p.area * (p.center - Vector(c)).dot(p.normal) for p in me.polygons)
    if s < 0: me.flip_normals(); print('TURNED outward', o.name)
    return o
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

import warnings; warnings.filterwarnings('ignore')
YC = -.030                                                 # axis of the trunk
_z = [.40, .60, .66, .715, .76, .80, .86, .92, .97, 1.01, 1.04, 1.08]; _a = [.20, .184, .179, .178, .187, .193, .197, .195, .178, .140, .102, .080]; _f = [.17, .154, .156, .162, .175, .180, .176, .160, .130, .100, .082, .068]; _b = [.16, .152, .146, .144, .152, .158, .166, .168, .160, .138, .112, .090]
_g = np.linspace(.40, 1.08, 681)
def _sm(t):                                                # the table without its corners
    y = np.interp(_g, _z, t); k = np.exp(-.5 * (np.arange(-45, 46) / 15) ** 2); return np.convolve(np.pad(y, 45, 'reflect', reflect_type='odd'), k / k.sum(), 'valid')
_A, _F, _B = _sm(_a), _sm(_f), _sm(_b)
def trunk(z, off=0.0, phi=None, S=160):
    """Outline of the armour at height z, pushed out by off: points for the angles phi (0 = his left, -90 degrees = front)."""
    phi = np.linspace(0, 2 * math.pi, S, endpoint=False) if phi is None else np.asarray(phi, float); z = np.broadcast_to(z, phi.shape); a = np.interp(z, _g, _A) + off; c, s = np.cos(phi), np.sin(phi); d = np.where(s < 0, np.interp(z, _g, _F), np.interp(z, _g, _B)) + off
    n = 2.35; r = (np.abs(c / a) ** n + np.abs(s / d) ** n) ** (-1 / n); return np.c_[c * r, YC + s * r, z]
def bump(x, y, cx, cy, rx, ry): return np.exp(-((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2)
def dome(name, p, n, r, m, h=.6, S=14, T=5):
    """A rivet: half a flattened ball."""
    n = np.asarray(n, float) / np.linalg.norm(n); x = np.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0)); x /= np.linalg.norm(x); y = np.cross(n, x); a = np.linspace(0, 2 * math.pi, S, endpoint=False)
    rows = [p - n * r * .4 + np.outer(np.cos(a) * r, x) + np.outer(np.sin(a) * r, y)] + [p + n * r * h * math.sin(t) + math.cos(t) * r * (np.outer(np.cos(a), x) + np.outer(np.sin(a), y)) for t in np.linspace(0, math.pi / 2 * .88, T)]
    v, f = grid(np.array(rows), cap1=True); return fix(obj(name, v, f, m))
def join(name, os_):
    bpy.ops.object.select_all(action='DESELECT')
    for o in os_: o.select_set(True)
    bpy.context.view_layer.objects.active = os_[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name
    if 'grid' in o: del o['grid']
    return o

HT_S = np.array([1.11, 1.07, 1.09]); HT_A, HT_B = np.array([0, -.06, 1.16]), np.array([0, -.075, 1.205])      # as in body.py: from the frame of mm7_m190's head, in which the face is sculpted, to this dwarf and back
def fw(p): return (np.asarray(p, float) - HT_A) * HT_S + HT_B
def fi(p): return (np.asarray(p, float) - HT_B) / HT_S + HT_A
