"""The paint sets: which parts stand in one picture, each item apart from the others so that nothing hides anything. Shared by repaint_views.py, project.py and merge.py."""
from pathlib import Path
import math
import numpy as np
P = Path(__file__).resolve().parents[1]
two = lambda *n: [f'{x}.{s}' for x in n for s in 'LR']
NAMES = ['Head', 'Eye.L', 'Eye.R', 'Mouth', 'TeethUp', 'TeethLow', 'GumUp', 'GumLow', 'Tongue', 'Torso'] + two('Arm', 'Hand', 'Leg', 'Foot') + ['Vest', 'VestIn', 'Trousers', 'TrousersIn', 'Belt'] + two('Clasp', 'Web', 'Spine1', 'Spine2', 'Spine3')
def labels(q): return q['lab'].astype('U20')
def part(q): return np.array([NAMES.index(str(x)) for x in q['lab']])
def both(*n): return [[f'{x}.{s}' for x in n] for s in 'RL']   # his right side stands on the left in the front picture
FOUR = dict(front=0, left=90, back=180, right=-90); B = dict(which='Body', el=0)
SETS = dict(face=dict(which='Head', items=[['Head', 'Eye.L', 'Eye.R', 'Mouth', 'TeethUp', 'TeethLow', 'GumUp', 'GumLow', 'Tongue']], el=0, tol=.0025, views=dict(front=(0, 0), left=(90, 0), back=(180, 0), right=(-90, 0), top=(0, 75))),
    trunk=dict(B, items=[['Torso']], tol=.004), arms=dict(B, items=both('Arm', 'Hand'), tol=.003), hands=dict(B, items=both('Hand'), tol=.0025), legs=dict(B, items=both('Leg'), tol=.004), feet=dict(B, items=both('Foot'), el=35, tol=.004, views=dict(front=(0, 35), left=(90, 35), back=(180, 35), right=(-90, 35), bottom=(0, -80))),
    vest=dict(B, items=[['Vest']], tol=.004), trousers=dict(B, items=[['Trousers']], tol=.004), belt=dict(B, items=[['Belt', 'Clasp.L', 'Clasp.R']], tol=.003),
    webL=dict(B, items=[['Web.L', 'Spine1.L', 'Spine2.L', 'Spine3.L']], tol=.003, views=dict(outer=(90, 35), inner=(-90, -35))), webR=dict(B, items=[['Web.R', 'Spine1.R', 'Spine2.R', 'Spine3.R']], tol=.003, views=dict(outer=(-90, 35), inner=(90, -35))))
def views(s): return SETS[s].get('views') or {k: (a, SETS[s]['el']) for k, a in FOUR.items()}
def axes(az, el): a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); return d, r, np.cross(d, r)
def layout(s, q):
    """per view: axes and, for each item, its centre and its place in the picture (metres); one size for all views"""
    S = SETS[s]; lab = labels(q); it = [q['v'][np.unique(q['f'][np.isin(lab, i)])] for i in S['items']]; out = {}; need = 0
    for v, ae in views(s).items():
        d, r, u = axes(*ae); w = np.array([[np.ptp(x @ r), np.ptp(x @ u)] for x in it]); c = [((x @ r).min() + (x @ r).max()) / 2 * r + ((x @ u).min() + (x @ u).max()) / 2 * u for x in it]; gap = .16 * w[:, 0].mean(); tot = w[:, 0].sum() + gap * (len(it) - 1); o = np.zeros((len(it), 2)); p = -tot / 2
        for i in range(len(it)): o[i, 0] = p + w[i, 0] / 2; p += w[i, 0] + gap
        out[v] = dict(d=d, r=r, u=u, c=c, o=o); need = max(need, tot, w[:, 1].max())
    return out, need * 1.07
