"""The paint sets: which parts stand in one picture, each item apart from the others, so that nothing hides anything, and the views of each. Shared by views.py, project.py, merge.py."""
from pathlib import Path
import math
import numpy as np
P = Path(__file__).resolve().parents[2]; WD = P / 'work'; HANDY = -.23      # hands: everything of the arm in front of this y (bind pose: forearms point forward)
V4 = dict(front=(0, 0), left=(90, 0), back=(180, 0), right=(-90, 0)); pair = lambda *n: [[(x, s) for x in n] for s in (-1, 1)]; one = lambda *n: [(x, 0) for x in n]      # his right side stands on the left in the front picture
SETS = dict(
    head=dict(which='Head', items=[one('Head', 'Eyes', 'UpperTeeth', 'LowerTeeth', 'Tongue')], views=dict(front=(0, 4), left=(90, 0), back=(180, 30), right=(-90, 0), top=(0, 80), under=(0, -58)), tol=.0025),
    arms=dict(which='Body', items=pair('Arms'), views=dict(front=(0, 0), left=(90, 0), back=(180, 0), right=(-90, 0), top=(0, 65)), tol=.0025),
    hands=dict(which='Body', items=pair('Hands', 'HandClaws'), views=dict(front=(0, 5), left=(90, 0), right=(-90, 0), top=(0, 80), under=(180, -70)), tol=.0013),
    vest=dict(which='Body', items=[one('Vest')], views=dict(front=(0, 0), left=(90, 0), back=(180, 12), right=(-90, 0), top=(180, 70)), tol=.004),
    trousers=dict(which='Body', items=[one('Trousers')], views=V4, tol=.004),
    boots=dict(which='Body', items=pair('Boots', 'Laces'), views=V4, tol=.003),
    toes=dict(which='Body', items=pair('Toes', 'ToeClaws'), views=dict(front=(0, 12), left=(90, 12), right=(-90, 12), top=(0, 75)), tol=.0018),
    tail=dict(which='Body', items=[one('Tail')], views=dict(left=(90, 0), right=(-90, 0), top=(90, 75), under=(90, -75)), tol=.002),
    props=dict(which='Body', items=[one('Pouch', 'Stud'), one('Belt'), one('StrapEnd')], views=V4, tol=.002),
    sword=dict(which='Sword', items=[one('Sword')], views={f'{a}{b}': (0, e, y) for a, e in (('flat', 90), ('other', -90)) for b, y in (('hilt', 0), ('mid', 1), ('tip', 2))}, win=.40, tol=.002))      # three windows along the blade: it is too long and thin for one picture
def keep(q, item):
    """faces of a geo file that belong to an item"""
    p = q['part'].astype(str); c = q['v'][q['f']].mean(1); k = np.zeros(len(p), bool)
    for n, s in item: m = np.ones(len(p), bool) if n == 'Sword' else (p == 'Arms') & (c[:, 1] < HANDY) if n == 'Hands' else p == n; k |= m & (c[:, 0] * s >= 0) if s else m
    return k & ~q['lin']
def axes(az, el): a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); return d, r, np.cross(d, r)
def layout(s, q):
    """per view: axes and, for each item, its centre and its place in the picture (metres), and the size of the picture"""
    S = SETS[s]; it = [q['v'][np.unique(q['f'][keep(q, i)])] for i in S['items']]; out = {}
    for v, (az, el, *at) in S['views'].items():
        d, r, u = axes(az, el); w = np.array([[np.ptp(x @ r), np.ptp(x @ u)] for x in it]); c = [((x @ r).min() + (x @ r).max()) / 2 * r + ((x @ u).min() + (x @ u).max()) / 2 * u for x in it]; ax = 1 if w[:, 0].sum() > 1.6 * w[:, 1].sum() and len(it) > 1 else 0; gap = .16 * w[:, ax].mean() * (len(it) > 1); tot = w[:, ax].sum() + gap * (len(it) - 1); o = np.zeros((len(it), 2)); p = -tot / 2
        for i in range(len(it)): o[i, ax] = p + w[i, ax] / 2; p += w[i, ax] + gap
        if ax: o[:, 1] *= -1
        if at: x = q['v'][:, 1]; h = S['win'] / 2 - .015; out[v] = dict(d=d, r=r, u=u, c=[np.array([0, (x.min() + h, (x.min() + x.max()) / 2, x.max() - h)[at[0]], 0])], o=o * 0, size=S['win']); continue
        out[v] = dict(d=d, r=r, u=u, c=c, o=o, size=max(tot, w[:, 1 - ax].max()) * 1.07)
    return out
