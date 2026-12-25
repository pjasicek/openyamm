"""The paint sets: which parts stand in one picture, each item apart from the others, so that nothing hides anything. Shared by repaint_views.py, project.py, merge.py."""
from pathlib import Path
import math
import numpy as np
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/frozen/rig.npz'); NAMES = [str(x) for x in g['parts']]
_J = np.array([str(x) for x in g['names']])[g['w'].argmax(1)]
def labels(q):
    """part name of every face; the buckles of the boots are told apart by the leg they sit on"""
    n = np.array(NAMES)[q['part']].astype('U20'); k = np.flatnonzero(n == 'LimbStuds'); n[k] = [f"LimbStuds.{_J[q['ri'][i, 0]][2]}" for i in k]; return n
def both(*n): return [[f'{x}.{s}' for x in n] for s in 'RL']   # his right side stands on the left in the front picture
SETS = dict(face=dict(which='Head', items=[['Skin', 'Eye.L', 'Eye.R', 'Hair', 'Moustache', 'Brows']], el=0, tol=.0025), plate=dict(which='Body', items=[['Breast', 'Strap', 'Buckle']], el=0, tol=.004), discs=dict(which='Body', items=[['Discs']], el=0, tol=.003),
    girdle=dict(which='Body', items=[['Collar'], ['Girdle']], el=6, tol=.003, stack=True), pauldr=dict(which='Body', items=[['Pauldron.R']], el=24, tol=.004), pauldl=dict(which='Body', items=[['Pauldron.L', 'Bosses']], el=20, tol=.004), arms=dict(which='Body', items=both('Arm', 'Couter', 'Fore'), el=0, tol=.003), hands=dict(which='Body', items=both('Hand'), el=0, tol=.0013),
    legs=dict(which='Body', items=[['Legs', 'Rings']], el=0, tol=.004), boots=dict(which='Body', items=both('Boot', 'Sole', 'LimbStuds'), el=0, tol=.003))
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
