"""Shared by detail.py, sheets_render.py, project_paint.py and compose.py (numpy only): texel raster of a texture set, the picture sheets (which parts,
from where, how laid out) and the exact camera of every cell, so that render and projection agree to the pixel."""
import json, math
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; SIZE = dict(Body=2048, Head=1024, Sword=1024); CANVAS = 1254
RIG = np.load(P / 'work/rig.npz'); PARTS = [str(x) for x in RIG['parts']]; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); LUM = np.array([.2126, .7152, .0722]); J = {k: np.array(v) for k, v in json.loads((P / 'work/body_joints.json').read_text()).items()}; j = lambda n: J[n][0] if J[n].ndim > 1 else J[n]
def geo(s): return np.load(P / f'work/geo_{s}.npz')
def raster(s):
    """per texel: face (-1 = empty), position, normal; cached for these UVs"""
    q = geo(s); N = SIZE[s]; c = P / f'work/raster_{s}.npz'; ky = float(q['uv'].sum() + q['v'].sum())
    if c.exists():
        z = np.load(c)
        if float(z['ky']) == ky: return z['face'], z['pos'], z['nor']
    face = np.full((N, N), -1, np.int32); pos = np.zeros((N, N, 3), 'f4'); nor = np.zeros((N, N, 3), 'f4')
    for i, r, k, b in triangles(q['uv'] * [N, -N] + [0, N], N, N, .02): face[r, k] = i; pos[r, k] = b @ q['v'][q['f'][i]]; nor[r, k] = b @ q['n'][i]
    nor /= np.maximum(np.linalg.norm(nor, axis=2), 1e-6)[..., None]; np.savez(c, face=face, pos=pos, nor=nor, ky=ky); return face, pos, nor
def triangles(p, H, W, grow=.0):
    """face, rows, cols, barycentrics of the pixel centres inside 2D triangles p (F,3,2: x, y in pixels)"""
    for i, t in enumerate(p):
        lo = np.maximum(np.floor(t.min(0) - 1).astype(int), 0); hi = np.minimum(np.ceil(t.max(0) + 1).astype(int), [W, H])
        if (hi <= lo).any(): continue
        d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if abs(d) < 1e-9: continue
        y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5; u = ((x - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (y - t[0, 1])) / d; v = ((t[1, 0] - t[0, 0]) * (y - t[0, 1]) - (x - t[0, 0]) * (t[1, 1] - t[0, 1])) / d; m = (u > -grow) & (v > -grow) & (u + v < 1 + grow)
        if m.any(): r, c = np.nonzero(m); yield i, r + lo[1], c + lo[0], np.c_[1 - u[m] - v[m], u[m], v[m]]
def names(s):                                              # part name per face
    q = geo(s); return np.array(PARTS)[q['part'][q['f'][:, 0]]] if s != 'Sword' else np.full(len(q['f']), 'Sword')
base = lambda a: np.array([x.split('.')[0] for x in a])
# ---- sheets: set, which faces, views (azimuth, elevation) in cells, columns; shift moves faces apart so that nothing hides anything
STRAIGHT = [(0, 0), (90, 0), (180, 0), (-90, 0)]
def pick(name):
    """(set, faces, shift per face, views, columns)"""
    s = 'Sword' if name == 'sword' else 'Head' if name in ('face', 'head') else 'Body'; q = geo(s); n = names(s); b = base(n); ce = q['v'][q['f']].mean(1); sh = np.zeros((len(n), 3)); V, C = STRAIGHT, 2; has = lambda *p: np.array([x.startswith(p) for x in b])
    if name == 'vest': k = has('Vest', 'Trim')
    elif name == 'trousers': k = b == 'Trousers'; sh[ce[:, 0] < 0] = [0, .36, 0]
    elif name == 'sleeve': k = has('Sleeve') | (n == 'Bracer.R') | has('Bracer_rim'); r = np.array([x.endswith('.R') for x in n]); sh[r] = [.62, 0, -.10]; sh[n == 'Bracer_rim_low.L'] = [0, 0, -.03]
    elif name == 'armour': k = has('Pauldron', 'Lame', 'Vambrace'); V = [(0, 5), (90, 12), (180, 5), (90, 62)]
    elif name == 'legs': k = has('Boot', 'Sole', 'Greave'); sh[ce[:, 0] < 0] = [0, .40, 0]
    elif name == 'belt': k = has('Belt', 'Buckle', 'Baldric', 'Frog', 'Scabbard'); sh[has('Scabbard', 'Frog')] = [.10, .42, .47]
    elif name == 'helmet': k = has('Helmet', 'Knob', 'Cheek', 'Brow'); V = [(0, 12), (90, 12), (180, 25), (-90, 12)]
    elif name == 'hair': return pick_hair()
    elif name == 'arm': k = (b == 'Skin') & (ce[:, 0] > -.60) & (ce[:, 2] > 1.05)
    elif name == 'hands': k = ((b == 'Skin') & (ce[:, 0] < -.545) & (ce[:, 2] < 1.05)) | (b == 'Hand'); sh[b == 'Hand'] = [-1.05, 0, -.17]; V = [(0, 0), (90, 0), (180, 0), (-90, 0)]
    elif name == 'face': k = np.isin(b, ['Skin', 'Eye', 'Tusk', 'Goatee']); V, C = [(0, 0)], 1
    elif name == 'head': k = np.isin(b, ['Skin', 'Eye', 'Tusk', 'Goatee']); V = [(42, 0), (-42, 0), (90, 0), (-90, 0)]
    elif name == 'sword': k = np.ones(len(n), bool); V, C = STRAIGHT, 4
    return s, np.flatnonzero(k), sh[k], V, C
def pick_hair():                                           # two texture sets: the hair is on the head's, the plume on the body's; painted apart
    raise KeyError
SHEETS = ['vest', 'trousers', 'sleeve', 'armour', 'legs', 'belt', 'helmet', 'plume', 'locks', 'arm', 'hands', 'face', 'head', 'sword']
_pick = pick
def pick(name):
    if name == 'plume': q = geo('Body'); k = names('Body') == 'Plume'; return 'Body', np.flatnonzero(k), np.zeros((k.sum(), 3)), STRAIGHT, 2
    if name == 'locks': k = names('Head') == 'Hair'; return 'Head', np.flatnonzero(k), np.zeros((k.sum(), 3)), STRAIGHT, 2
    return _pick(name)
def axes(az, el, sword=False):
    a, e = math.radians(az), math.radians(el)
    if sword: return np.array([math.cos(a), 0, math.sin(a)]), np.array([0, 1., 0]), np.array([-math.sin(a), 0, math.cos(a)])      # the blade stands up in its cell (local +y)
    d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); return r, np.cross(d, r), d      # right, up, towards the camera
def layout(name):
    """dict: set, faces, X (moved triangle corners F,3,3), cells [(x0, y0, w, h, right, up, d, centre u, centre v)], scale px per metre"""
    s, k, sh, V, C = pick(name); q = geo(s); X = q['v'][q['f'][k]] + sh[:, None]; rows = -(-len(V) // C); w, h = CANVAS // C, CANVAS // rows; ax = [axes(*v, name == 'sword') for v in V]; ext = [((X @ r).min(), (X @ r).max(), (X @ u).min(), (X @ u).max()) for r, u, d in ax]; sc = min(min(w * .92 / (e[1] - e[0]), h * .92 / (e[3] - e[2])) for e in ext)
    return dict(set=s, k=k, X=X, scale=sc, cells=[(i % C * w, i // C * h, w, h, *a, (e[0] + e[1]) / 2, (e[2] + e[3]) / 2) for i, (a, e) in enumerate(zip(ax, ext))])
def project(X, cell, sc): x0, y0, w, h, r, u, d, cu, cv = cell; return np.stack([x0 + w / 2 + (X @ r - cu) * sc, y0 + h / 2 - (X @ u - cv) * sc], -1), X @ d      # picture pixels (x, y), depth
if __name__ == '__main__':
    for n in SHEETS: L = layout(n); print(n, L['set'], len(L['k']), 'faces', round(L['scale']), 'px/m')
