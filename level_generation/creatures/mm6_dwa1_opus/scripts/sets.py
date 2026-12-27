"""The paint sets: which parts stand in one picture, each item apart from the others so that nothing hides anything. Shared by repaint_views.py and project.py."""
import math
import numpy as np
def both(*n): return [[f'{x}.{s}' for x in n] for s in 'RL']   # his right side stands on the left in the front picture
SETS = dict(tunic=dict(which='Body', items=[['Tunic', 'Skirt']], tol=.006), leather=dict(which='Body', items=[['Collar', 'CollarStud', 'Belt', 'Buckle', 'Buckle_pin']], tol=.004, top=1), arms=dict(which='Body', items=both('Arm', 'Bracer', 'Bracer_low', 'Bracer_top', 'Hand'), tol=.004),
    legs=dict(which='Body', items=both('Leg', 'Boot', 'BootCuff', 'BootSole'), tol=.005), face=dict(which='Head', items=[['Skin', 'Eye.L', 'Eye.R', 'Brow.L', 'Brow.R']], tol=.003), beard=dict(which='Head', items=[['Beard', 'Moustache.L', 'Moustache.R']], tol=.005),
    hair=dict(which='Head', items=[['Hair', 'HairCap', 'HairRings']], tol=.004), helmet=dict(which='Head', items=[['Helm', 'Band', 'BandStud', 'Knob', 'Spike']], tol=.004, top=1))
VIEW = dict(front=(0, 0), left=(90, 0), back=(180, 0), right=(-90, 0)); TOP = dict(top=(0, 89.9))
def views(s): return {**VIEW, **(TOP if SETS[s].get('top') else {})}
def axes(az, el): a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); return d, r, np.cross(d, r)
def layout(s, q):
    """per view: axes and, for each item, its centre and its place in the picture (metres); one size for all views"""
    S = SETS[s]; it = [q['v'][np.unique(q['f'][np.isin(q['part'], i)])] for i in S['items']]; out = {}; need = 0
    for v, (az, el) in views(s).items():
        d, r, u = axes(az, el); w = np.array([[np.ptp(x @ r), np.ptp(x @ u)] for x in it]); c = [((x @ r).min() + (x @ r).max()) / 2 * r + ((x @ u).min() + (x @ u).max()) / 2 * u for x in it]; gap = .16 * w[:, 0].mean(); tot = w[:, 0].sum() + gap * (len(it) - 1); o = np.zeros((len(it), 2)); p = -tot / 2
        for i in range(len(it)): o[i, 0] = p + w[i, 0] / 2; p += w[i, 0] + gap
        out[v] = dict(d=d, r=r, u=u, c=c, o=o); need = max(need, tot, w[:, 1].max())
    return out, need * 1.07
