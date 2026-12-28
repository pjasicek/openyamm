"""The paint sets: which parts stand in one picture, each item apart from the others so that nothing hides anything. Shared by repaint_views.py, project.py, merge.py and compose.py."""
from pathlib import Path
import math
import numpy as np
P = Path(__file__).resolve().parents[1]
two = lambda *n: [f'{x}.{s}' for x in n for s in 'LR']
NAMES = ['Head', 'Eye.L', 'Eye.R', 'Teeth', 'Hair', 'Torso'] + two('Arm', 'Hand', 'Leg', 'Foot') + ['Mantle', 'MantleIn', 'LoinF', 'LoinFIn', 'LoinB', 'LoinBIn', 'Belt', 'Stone', 'Chain'] + two('Armlet', 'AnkleRing', 'Knee') + ['Ends', 'Blade', 'Hilt']
def labels(q): return q['lab'].astype('U20')
def part(q): return np.array([NAMES.index(str(x)) for x in q['lab']])
def both(*n): return [[f'{x}.{s}' for x in n] for s in 'RL']   # his right side stands on the left in the front picture
FOUR = dict(front=0, left=90, back=180, right=-90); B = dict(which='Body', el=0); V = lambda el, **k: {n: (a, el) for n, a in FOUR.items()} | k
SETS = dict(face=dict(which='Head', items=[['Head', 'Eye.L', 'Eye.R', 'Teeth']], tol=.0025, views=V(0, top=(0, 75))),
    trunk=dict(B, items=[['Torso']], tol=.004), arms=dict(B, items=both('Arm'), tol=.003), hands=dict(B, items=both('Hand'), tol=.0025), legs=dict(B, items=both('Leg'), tol=.004), feet=dict(B, items=both('Foot'), tol=.004, views=V(35, bottom=(0, -80))),
    mantle=dict(B, items=[['Mantle']], tol=.005, views=V(30, top=(0, 86))), loin=dict(B, items=[['LoinF'], ['LoinB']], tol=.004, views=dict(front=(0, 0), back=(180, 0))), belt=dict(B, items=[['Belt', 'Stone']], tol=.003), chain=dict(B, items=[['Chain']], tol=.003, views=dict(front=(0, 0), back=(180, 0), top=(0, 60))),
    rings=dict(B, items=both('Armlet') + both('AnkleRing'), tol=.003), knees=dict(B, items=both('Knee'), tol=.003), sword=dict(which='Sword', items=[['Blade']], tol=.003, views=dict(front=(0, 90), back=(0, -90))), hilt=dict(which='Sword', items=[['Hilt']], tol=.003, views=dict(front=(0, 90), left=(90, 0), back=(0, -90), right=(-90, 0))))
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
