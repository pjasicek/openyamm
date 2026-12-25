"""The paint sets: which parts stand in one picture, each item apart from the others so that nothing hides anything. Shared by repaint_views.py, project.py and merge.py."""
from pathlib import Path
import math
import numpy as np
P = Path(__file__).resolve().parents[1]
NAMES = ['Head', 'Eye.L', 'Eye.R', 'Torso', 'Arm.L', 'Arm.R', 'Leg.L', 'Leg.R', 'Foot.L', 'Foot.R', 'Cape', 'CapeUnder', 'Collar', 'Necklace', 'NecklaceCord', 'HipFur', 'HipCord', 'HipBead', 'LoinF', 'LoinB', 'ArmBand.L', 'ArmBand.R', 'Legging.L', 'Legging.R', 'TasselA.cord', 'TasselA.feather', 'TasselB.cord', 'TasselB.feather',
         'Spear.Shaft', 'Spear.Winding0', 'Spear.Winding1', 'Spear.Winding2', 'Spear.Winding3', 'Spear.Point', 'Buckler.Face', 'Buckler.Inside', 'Buckler.Rim', 'Buckler.Strap0', 'Buckler.Strap1']
def labels(q): return q['lab'].astype('U20')
def part(q): return np.array([NAMES.index(str(x)) for x in q['lab']])
def both(*n): return [[f'{x}.{s}' for x in n] for s in 'RL']   # his right side stands on the left in the front picture
VIEW = dict(front=0, left=90, back=180, right=-90); BODY = dict(which='Body', el=0)
SETS = dict(face=dict(which='Head', items=[['Head', 'Eye.L', 'Eye.R']], el=0, tol=.0025), trunk=dict(BODY, items=[['Torso']], tol=.004), arms=dict(BODY, items=both('Arm'), tol=.003), legs=dict(BODY, items=both('Leg'), tol=.004), feet=dict(BODY, items=both('Foot'), el=35, tol=.004),
    cape=dict(BODY, items=[['Cape']], tol=.004, views=('left', 'back', 'right')), collar=dict(BODY, items=[['Collar']], el=20, tol=.004), fur=dict(BODY, items=[['HipFur'], ['Legging.R'], ['Legging.L']], tol=.004), loin=dict(BODY, items=[['LoinF'], ['LoinB']], tol=.004, views=('front', 'back')), shield=dict(which='Gear', items=[['Buckler.Face', 'Buckler.Rim', 'Buckler.Inside', 'Buckler.Strap0', 'Buckler.Strap1']], el=0, tol=.003, views=('front', 'back')))
def axes(az, el): a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); return d, r, np.cross(d, r)
def layout(s, q):
    """per view: axes and, for each item, its centre and its place in the picture (metres); one size for all views"""
    S = SETS[s]; lab = labels(q); it = [q['v'][np.unique(q['f'][np.isin(lab, i)])] for i in S['items']]; out = {}; need = 0
    for v in S.get('views', VIEW):
        d, r, u = axes(VIEW[v], S['el']); w = np.array([[np.ptp(x @ r), np.ptp(x @ u)] for x in it]); c = [((x @ r).min() + (x @ r).max()) / 2 * r + ((x @ u).min() + (x @ u).max()) / 2 * u for x in it]; gap = .16 * w[:, 0].mean(); tot = w[:, 0].sum() + gap * (len(it) - 1); o = np.zeros((len(it), 2)); p = -tot / 2
        for i in range(len(it)): o[i, 0] = p + w[i, 0] / 2; p += w[i, 0] + gap
        out[v] = dict(d=d, r=r, u=u, c=c, o=o); need = max(need, tot, w[:, 1].max())
    return out, need * 1.07
