"""Shared by the paint steps: paths, the frozen mesh (work/t/mesh.npz), the picture sets. Blender axes, metres: X = his left, -Y = front, Z = up."""
from pathlib import Path
import json, math
import numpy as np
P = Path(__file__).resolve().parents[2]; WD = P / 'work/t'; REF = P / 'references_repaint'; ATL = dict(Skin=2048, Gear=2048, Head=1024, Club=1024); A = np.array
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def both(*n): return [[f'{x}.{s}' for x in n] for s in 'RL']                    # his right side stands on the left of the front picture
FULL = dict(front=0, left=90, back=180, right=-90); SHEET = dict(front=0, left=48, back=180, right=-48); TOP = dict(FULL, top=(0, 90))      # from above, his face towards the lower edge
THREE = dict(front=0, left=90, right=-90); UNDER = (0, -38)
# items: what stands apart from the others; also: neighbours that are shown (only their strip next to the set) and blended over 45 mm but belong to another set; ctx: shown and hides, but takes no paint
SETS = dict(
    face=dict(items=[['Face', 'Eye.L', 'Eye.R', 'Tusk.L', 'Tusk.R']], also=['Nape'], el=0, views=dict(THREE, under=UNDER)),
    helmet=dict(items=[['Helmet', 'Crest', 'Rim stud', 'Crest stud', 'Cross band', 'Band stud']], el=8),
    horns=dict(items=both('Horn', 'Horn base'), el=0),
    breast=dict(items=[['Breast']], also=['Belly', 'Back', 'Nape', 'Arm.L', 'Arm.R'], ctx=['Vest', 'Vest stud'], el=0, views=dict(THREE, top=(0, 62))),
    belly=dict(items=[['Belly']], also=['Breast', 'Back', 'Hips'], ctx=['Vest', 'Vest stud'], el=0, views=THREE),
    back=dict(items=[['Back', 'Nape']], also=['Breast', 'Belly', 'Hips', 'Arm.L', 'Arm.R', 'Face'], ctx=['Vest'], el=0, views=dict(back=180, left=90, right=-90, top=(180, 62))),
    hips=dict(items=[['Hips']], also=['Leg.L', 'Leg.R', 'Belly', 'Back'], el=0, views=dict(front=0, back=180)),
    arms=dict(items=both('Arm'), also=['Hand.L', 'Hand.R', 'Breast', 'Back'], el=0, views=TOP),
    hands=dict(items=both('Hand'), also=['Arm.L', 'Arm.R'], el=0),
    legs=dict(items=both('Leg'), also=['Hips', 'Foot.L', 'Foot.R'], el=0),
    feet=dict(items=both('Foot', 'Nails'), also=['Leg.L', 'Leg.R'], el=12),
    vest=dict(items=[['Vest', 'Vest stud']], el=0, views=TOP),
    spikes=dict(items=[['Spike', 'Spike base']], el=0),
    belt=dict(items=[['Belt']], el=4),
    buckle=dict(items=[['Buckle']], el=0, views=dict(front=0, left=48, right=-48)),
    skirt=dict(items=[['Skirt']], el=0),
    rag=dict(items=[['Rag']], el=0, views=dict(front=0, left=48, right=-48)),
    inside=dict(items=[['Rag in'], ['Skirt in']], el=0, stack=True, views=dict(front=180, left=135, back=0, right=-135)),
    shins=dict(items=both('Shin pelt', 'Shin cord', 'Shin bone'), el=0),
    biceps=dict(items=both('Bicep pelt', 'Bicep cord', 'Bicep bone'), el=0),
    wraps=dict(items=both('Wrap', 'Wrap cord'), el=0),
    plates=dict(items=[['Cuff.R', 'Cuff stud.R'], ['Greave.R', 'Greave stud.R'], ['Greave.L', 'Greave stud.L'], ['Cuff.L', 'Cuff stud.L']], el=0),
    clubhead=dict(items=[['Club head']], also=['Club handle'], el=0, views=TOP),
    clubgrip=dict(items=[['Club handle']], also=['Club head'], el=0))
STRIP = .07                                                                         # metres of a neighbour that are shown
_items = {}
def items_of(s, m):
    """per face: number of the item it is shown with (-1: not shown), and whether it takes paint"""
    if s not in _items:
        try: from scipy.spatial import cKDTree
        except ImportError:                                                         # inside Blender
            from mathutils.kdtree import KDTree
            class cKDTree:
                def __init__(self, p):
                    self.t = KDTree(len(p)); [self.t.insert(q, i) for i, q in enumerate(p.tolist())]; self.t.balance()
                def query(self, p): r = [self.t.find(q) for q in p.tolist()]; return A([x[2] for x in r]), A([x[1] for x in r])
        D = SETS[s]; lab = m['part'].astype(str); c = m['V'][m['F']].mean(1); it = np.full(len(lab), -1); own = [np.isin(lab, i) for i in D['items']]; T = [cKDTree(np.concatenate([c[o], m['V'][np.unique(m['F'][o])]])) for o in own]; take = np.zeros(len(lab), bool)
        for i, o in enumerate(own): it[o] = i; take |= o
        for part, paint in [(a, True) for a in D.get('also', [])] + [(a, False) for a in D.get('ctx', [])]:
            k = np.flatnonzero((lab == part) & (it < 0)); d = np.stack([t.query(c[k])[0] for t in T], 1) if len(k) else np.zeros((0, 1)); near = d.min(1) < STRIP if len(k) else np.zeros(0, bool); it[k[near]] = d.argmin(1)[near]; take[k[near]] = paint
        _items[s] = it, take
    return _items[s]
def views(s): return SETS[s].get('views', FULL)
def axes(az, el): a, e = math.radians(az), math.radians(el); d = A([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = A([math.cos(a), math.sin(a), 0]); return d, r, np.cross(d, r)
def load(): return dict(np.load(WD / 'mesh.npz'))
def layout(s, m):
    """per view: axes and, for each item, its centre and place in the picture (metres); one scale for all views of the set. The strips of the neighbours are framed too."""
    S = SETS[s]; sh = items_of(s, m)[0]; it = [m['V'][np.unique(m['F'][sh == i])] for i in range(len(S['items']))]; out = {}; need = 0
    for v, az in views(s).items():
        d, r, u = axes(*az) if isinstance(az, tuple) else axes(az, S['el']); w = A([[np.ptp(x @ r), np.ptp(x @ u)] for x in it]); c = [((x @ r).min() + (x @ r).max()) / 2 * r + ((x @ u).min() + (x @ u).max()) / 2 * u for x in it]; ax = 1 if S.get('stack') else 0; gap = .13 * w[:, ax].mean() if len(it) < 4 else .05; tot = w[:, ax].sum() + gap * (len(it) - 1); o = np.zeros((len(it), 2)); p = -tot / 2
        for i in range(len(it)): o[i, ax] = p + w[i, ax] / 2; p += w[i, ax] + gap
        if ax: o[:, 1] *= -1
        out[v] = dict(d=d, r=r, u=u, c=c, o=o); need = max(need, tot, w[:, 1 - ax].max())
    return out, need * 1.09
def tri_raster(p, H, W, grow=.02):
    """yields face, rows, cols, barycentrics of the pixels of 2D triangles p (F,3,2) in pixels"""
    for i, t in enumerate(p):
        lo = np.maximum(np.floor(t.min(0) - 1).astype(int), 0); hi = np.minimum(np.ceil(t.max(0) + 1).astype(int), [W, H])
        if (hi <= lo).any(): continue
        d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if abs(d) < 1e-9: continue
        y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5; u = ((x - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (y - t[0, 1])) / d; v = ((t[1, 0] - t[0, 0]) * (y - t[0, 1]) - (x - t[0, 0]) * (t[1, 1] - t[0, 1])) / d; k = (u > -grow) & (v > -grow) & (u + v < 1 + grow)
        if k.any(): r, c = np.nonzero(k); yield i, r + lo[1], c + lo[0], np.c_[1 - u[k] - v[k], u[k], v[k]]
N = 2048
def raster(which):
    """per texel of a 2048 working map: position, normal, face of mesh.npz (row 0 = top); cached"""
    out = WD / f'raster_{which}.npz'
    if out.exists() and out.stat().st_mtime > (WD / 'mesh.npz').stat().st_mtime: return dict(np.load(out))
    m = load(); fs = np.nonzero(m['atlas'] == which)[0]; uv = m['UV'][fs] * [1, -1] + [0, 1]; pos = np.zeros((N, N, 3), 'f4'); nor = np.zeros((N, N, 3), 'f4'); face = np.full((N, N), -1, 'i4')
    for i, r, c, b in tri_raster(uv * N, N, N): pos[r, c] = b @ m['V'][m['F'][fs[i]]]; nor[r, c] = b @ m['N'][fs[i]]; face[r, c] = fs[i]
    d = dict(pos=pos, nor=unit(nor).astype('f4'), face=face); np.savez(out, **d); return d
