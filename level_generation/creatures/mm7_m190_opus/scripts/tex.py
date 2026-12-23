"""Shared by detail.py, bake.py, sheets_render.py, project_paint.py and compose.py (numpy only): texel raster of a texture set, the picture sheets (which parts,
from where, how laid out) and the exact camera of every cell, so that render and projection agree to the pixel."""
import json, math
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; SIZE = dict(Body=2048, Head=1024); CANVAS = 1254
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
    q = geo(s); return np.array(PARTS)[q['part'][q['f'][:, 0]]]
def mats(s): q = geo(s); return np.array([str(x) for x in RIG['mats']])[RIG['mat'][q['fid']]]      # material per face, as modelled
base = lambda a: np.array([x.split('.')[0] for x in a])
# ---- sheets: set, which faces, views (azimuth, elevation) in cells, columns; shift moves faces apart so that nothing hides anything
STRAIGHT = [(0, 0), (90, 0), (180, 0), (-90, 0)]
SHEETS = ['armour', 'pauldrons', 'helmet', 'boots', 'bracers', 'belt', 'collar', 'rags', 'arms', 'hands', 'face', 'head', 'beard', 'braidL', 'braidR', 'moustache', 'hair']; HEADSET = ('face', 'head', 'beard', 'braidL', 'braidR', 'moustache', 'hair')
def pick(name):
    """(set, faces, shift per face, views, columns)"""
    s = 'Head' if name in HEADSET else 'Body'; q = geo(s); n = names(s); b = base(n); ce = q['v'][q['f']].mean(1); sh = np.zeros((len(n), 3)); V, C = STRAIGHT, 2; right = ce[:, 0] < 0
    if name == 'armour': k = np.isin(b, ['Plate_front', 'Plate_back'])
    elif name == 'pauldrons': k = b == 'Pauldron'; V = [(0, 25), (90, 20), (180, 25), (-90, 20)]
    elif name == 'helmet': k = np.isin(b, ['Helm', 'Helm_rim', 'Horn', 'Horn_ring', 'Spike', 'Spike_ring']); V = [(0, 12), (90, 15), (180, 15), (-90, 15)]
    elif name == 'boots': k = b == 'Boot'; sh[right] = [0, .42, 0]
    elif name == 'bracers': k = np.isin(b, ['Bracer', 'Bracer_low', 'Bracer_top']); sh[right] = [.32, .30, 0]; sh[~right] = [-.10, 0, 0]
    elif name == 'belt': k = np.isin(b, ['Belt', 'Buckle', 'Buckle_pin', 'Belt_loop', 'Strap0', 'Strap1']); sh[np.isin(b, ['Strap0', 'Strap1'])] = [0, 0, .06]
    elif name == 'collar': k = b == 'Collar'; V = [(0, 35), (90, 30), (180, 35), (-90, 30)]
    elif name == 'rags': k = np.isin(b, ['Rags', 'Breeches']); sh[b == 'Breeches'] = [0, 0, .30]
    elif name == 'arms': k = np.isin(b, ['Arm', 'Legs']); sh[b == 'Legs'] = [0, 0, .05]; sh[right] += [0, .38, 0]
    elif name == 'hands': k = b == 'Hand'; sh[right] = [.42, .40, 0]; sh[~right] = [-.12, 0, 0]
    elif name in ('face', 'head'): k = np.isin(b, ['Skin', 'Eye']); V, C = ([(0, 0)], 1) if name == 'face' else ([(42, 0), (-42, 0), (90, 0), (-90, 0)], 2)
    elif name == 'beard': k = np.isin(b, ['Beard'])
    elif name in ('braidL', 'braidR'): k = np.isin(b, ['Braid', 'Bead', 'Tuft']) & (right == (name == 'braidR')); C = 4
    elif name == 'moustache': k = b == 'Moustache'; sh[right] = [-.02, .16, 0]; sh[~right] = [.02, 0, 0]
    elif name == 'hair': k = b == 'Hair'
    return s, np.flatnonzero(k), sh[k], V, C
def axes(az, el):
    a, e = math.radians(az), math.radians(el)
    d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); return r, np.cross(d, r), d      # right, up, towards the camera
def layout(name):
    """dict: set, faces, X (moved triangle corners F,3,3), cells [(x0, y0, w, h, right, up, d, centre u, centre v)], scale px per metre"""
    s, k, sh, V, C = pick(name); q = geo(s); X = q['v'][q['f'][k]] + sh[:, None]; rows = -(-len(V) // C); w, h = CANVAS // C, CANVAS // rows; ax = [axes(*v) for v in V]; ext = [((X @ r).min(), (X @ r).max(), (X @ u).min(), (X @ u).max()) for r, u, d in ax]; sc = min(min(w * .92 / (e[1] - e[0]), h * .92 / (e[3] - e[2])) for e in ext)
    return dict(set=s, k=k, X=X, scale=sc, cells=[(i % C * w, i // C * h, w, h, *a, (e[0] + e[1]) / 2, (e[2] + e[3]) / 2) for i, (a, e) in enumerate(zip(ax, ext))])
def project(X, cell, sc): x0, y0, w, h, r, u, d, cu, cv = cell; return np.stack([x0 + w / 2 + (X @ r - cu) * sc, y0 + h / 2 - (X @ u - cv) * sc], -1), X @ d      # picture pixels (x, y), depth
if __name__ == '__main__':
    for n in SHEETS: L = layout(n); print(n, L['set'], len(L['k']), 'faces', round(L['scale']), 'px/m')
