"""The paint sets: which parts stand in one picture, each item apart from the others so that nothing hides anything. Shared by uv.py, repaint_views.py, project.py, merge.py, matcol.py and compose.py."""
from pathlib import Path
import math
import numpy as np
P = Path(__file__).resolve().parents[1]
LR = lambda *n: [f'{x}.{s}' for x in n for s in 'LR']
NAMES = ['Head', *LR('Eye'), 'TeethU', 'TeethL', 'GumU', 'GumL', *LR('SideHorn'), 'CrownHorn', 'BrowHorn', *LR('Tusk'), 'Goatee', 'Torso', *LR('Arm', 'Hand', 'Leg', 'Foot'), 'TailA', 'TailB', 'TailArrow', *LR('ShoulderSpike'), *[f'Spine{i}' for i in range(1, 7)],
         *LR('ElbowSpike'), *LR(*[f'Claw{i}' for i in range(1, 6)]), *LR('ToeClaw0', 'ToeClaw1', 'ToeClaw2', 'HeelSpur1', 'HeelSpur2')]
HEAD = {'Head', 'Eye', 'TeethU', 'TeethL', 'GumU', 'GumL', 'SideHorn', 'CrownHorn', 'BrowHorn', 'Tusk', 'Goatee'}
def labels(q): return q['lab'].astype('U20')
def part(q): return np.array([NAMES.index(str(x)) for x in q['lab']])
def both(*n): return [[f'{x}.{s}' for x in n] for s in 'RL']   # his right side stands on the left in the front picture
VIEW = dict(front=(0, 0), left=(90, 0), back=(180, 0), right=(-90, 0), left45=(45, 0), right45=(-45, 0), above=(180, 50), below=(0, -45)); BODY = dict(which='Body', el=0)
FOUR = ('front', 'left', 'back', 'right')
SETS = dict(face=dict(which='Head', items=[['Head', 'Eye.L', 'Eye.R', 'TeethU', 'TeethL', 'GumU', 'GumL']], el=0, tol=.0025, views=('front', 'left45', 'right45', 'left', 'back', 'right')),
    horns=dict(which='Head', items=[['SideHorn.R'], ['CrownHorn'], ['BrowHorn'], ['SideHorn.L'], ['Tusk.R'], ['Tusk.L']], el=0, tol=.003), beard=dict(which='Head', items=[['Goatee']], el=0, tol=.003, views=('front', 'left', 'right')),
    trunk=dict(BODY, items=[['Torso']], tol=.004, views=('front', 'left45', 'right45', 'left', 'back', 'right')), arms=dict(BODY, items=both('Arm'), tol=.003), hands=dict(BODY, items=both('Hand', 'Claw1', 'Claw2', 'Claw3', 'Claw4', 'Claw5'), tol=.0025), legs=dict(BODY, items=both('Leg'), tol=.004),
    feet=dict(BODY, items=both('Foot', 'ToeClaw0', 'ToeClaw1', 'ToeClaw2', 'HeelSpur1', 'HeelSpur2'), el=22, tol=.004), tail=dict(BODY, items=[['TailA'], ['TailB', 'TailArrow']], tol=.003, views=('left', 'right', 'above', 'below')),
    spikes=dict(BODY, items=[['Spine1'], ['Spine2'], ['Spine3'], ['Spine4'], ['Spine5'], ['Spine6'], ['ShoulderSpike.R'], ['ShoulderSpike.L'], ['ElbowSpike.R'], ['ElbowSpike.L']], tol=.003, views=('left', 'right')))
def axes(az, el): a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); return d, r, np.cross(d, r)
def layout(s, q):
    """per view: axes and, for each item, its centre and its place in the picture (metres); one size for all views"""
    S = SETS[s]; lab = labels(q); it = [q['v'][np.unique(q['f'][np.isin(lab, i)])] for i in S['items']]; out = {}; need = 0
    for v in S.get('views', FOUR):
        d, r, u = axes(VIEW[v][0], VIEW[v][1] or S['el']); w = np.array([[np.ptp(x @ r), np.ptp(x @ u)] for x in it]); c = [((x @ r).min() + (x @ r).max()) / 2 * r + ((x @ u).min() + (x @ u).max()) / 2 * u for x in it]; gap = .16 * w[:, 0].mean(); tot = w[:, 0].sum() + gap * (len(it) - 1); o = np.zeros((len(it), 2)); p = -tot / 2
        for i in range(len(it)): o[i, 0] = p + w[i, 0] / 2; p += w[i, 0] + gap
        out[v] = dict(d=d, r=r, u=u, c=c, o=o); need = max(need, tot, w[:, 1].max())
    return out, need * 1.07
