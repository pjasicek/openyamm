"""The paint sets: which parts stand in one picture, each item apart from the others so that nothing hides anything. Shared by repaint_views.py and project.py."""
from pathlib import Path
import math
import numpy as np
P = Path(__file__).resolve().parents[1]; NAMES = [str(x) for x in np.load(P / 'work/frozen/rig.npz')['parts']]
def labels(q): return np.array(NAMES)[q['part']].astype('U20')
def both(*n): return [[f'{x}.{s}' for x in n] for s in 'RL']   # his right side stands on the left in the front picture
SETS = dict(face=dict(which='Head', items=[['Mask', 'Eye.L', 'Eye.R', 'Rim']], el=0, tol=.0025), rays=dict(which='Head', items=[['Ray0', *[f'Ray{i}.{s}' for i in (1, 2, 3) for s in 'LR']]], el=0, tol=.003), cap=dict(which='Head', items=[['Cap', 'Strap', 'Skin']], el=0, tol=.003),
    dress=dict(which='Body', items=[['Bodice', 'Skirt', 'Cord']], el=0, tol=.005), mantle=dict(which='Body', items=both('Mantle'), el=0, tol=.005), front=dict(which='Body', items=[['Front'], ['Collar']], el=0, tol=.004),
    arms=dict(which='Body', items=both('Arm', 'Cuff'), el=0, tol=.003), shoes=dict(which='Body', items=both('Shoe'), el=20, tol=.004))
VIEW = dict(front=0, left=90, back=180, right=-90)
def axes(az, el): a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); return d, r, np.cross(d, r)
def layout(s, q):
    """per view: axes and, for each item, its centre and its place in the picture (metres); one size for all views"""
    S = SETS[s]; lab = labels(q); it = [q['v'][np.unique(q['f'][np.isin(lab, i)])] for i in S['items']]; out = {}; need = 0
    for v, az in VIEW.items():
        d, r, u = axes(az, S['el']); w = np.array([[np.ptp(x @ r), np.ptp(x @ u)] for x in it]); c = [((x @ r).min() + (x @ r).max()) / 2 * r + ((x @ u).min() + (x @ u).max()) / 2 * u for x in it]; gap = .16 * w[:, 0].mean(); tot = w[:, 0].sum() + gap * (len(it) - 1); o = np.zeros((len(it), 2)); p = -tot / 2
        for i in range(len(it)): o[i, 0] = p + w[i, 0] / 2; p += w[i, 0] + gap
        out[v] = dict(d=d, r=r, u=u, c=c, o=o); need = max(need, tot, w[:, 1].max())
    return out, need * 1.07
