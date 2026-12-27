"""The paint sets: which parts stand in one picture, each item apart from the others, so that nothing hides anything. Shared by repaint_views.py, project.py, merge.py."""
from pathlib import Path
import math
import numpy as np
P = Path(__file__).resolve().parents[1]; import os; WD = P / os.environ.get('WORKDIR', 'work'); g = np.load(WD / 'frozen/rig.npz'); NAMES = [str(x) for x in g['parts']]
def labels(q): return np.array(NAMES)[q['part']].astype('U20')      # part name of every face
def both(*n): return [[f'{x}.{s}' for x in n] for s in 'RL']   # his right side stands on the left in the front picture
SETS = dict(face=dict(which='Head', items=[['Skin', 'Eye.L', 'Eye.R', 'Beard', 'Moustache']], el=0, tol=.0025), helmet=dict(which='Body', items=[['Dome', 'Band', 'Prongs', 'Cheek.L', 'Cheek.R', 'Guard']], el=10, tol=.003), crest=dict(which='Body', items=[['Crest', 'Rail']], el=0, tol=.003),
    plate=dict(which='Body', items=[['Cuirass']], el=0, tol=.004), waist=dict(which='Body', items=[['Collar'], ['Waist', 'Belly', 'Belt']], el=6, tol=.003, stack=True), sleeves=dict(which='Body', items=both('Sleeve'), el=0, tol=.003), arms=dict(which='Body', items=both('Forearm'), el=0, tol=.003),
    hands=dict(which='Body', items=both('Hand'), el=0, tol=.0013), legs=dict(which='Body', items=[['Legs']], el=0, tol=.004), knees=dict(which='Body', items=both('Knee', 'Ring'), el=0, tol=.003), boots=dict(which='Body', items=both('Boot', 'Sole'), el=0, tol=.003))
VIEW = dict(front=0, left=90, back=180, right=-90)
def axes(az, el): a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); return d, r, np.cross(d, r)
def layout(s, q):
    """per view: axes and, for each item, its centre and its place in the picture (metres); one size for all views"""
    S = SETS[s]; lab = labels(q); it = [q['v'][np.unique(q['f'][np.isin(lab, i)])] for i in S['items']]; out = {}; need = 0; gap = .04
    for v, az in VIEW.items():
        d, r, u = axes(az, S['el']); w = np.array([[np.ptp(x @ r), np.ptp(x @ u)] for x in it]); c = [((x @ r).min() + (x @ r).max()) / 2 * r + ((x @ u).min() + (x @ u).max()) / 2 * u for x in it]; ax = 1 if S.get('stack') else 0; tot = w[:, ax].sum() + gap * w[:, ax].mean() * 4 * (len(it) - 1); o = np.zeros((len(it), 2)); p = -tot / 2
        for i in range(len(it)): o[i, ax] = p + w[i, ax] / 2; p += w[i, ax] + gap * 4 * w[:, ax].mean()
        if ax: o[:, 1] *= -1
        out[v] = dict(d=d, r=r, u=u, c=c, o=o); need = max(need, tot, w[:, 1 - ax].max())
    return out, need * 1.07
