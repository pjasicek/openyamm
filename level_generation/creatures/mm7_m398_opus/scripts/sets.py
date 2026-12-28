"""What the paint steps share: the texture sets, the material of every part, and the paint sets (which parts stand in one picture, apart from each other, so that nothing hides anything)."""
from pathlib import Path
import math
import numpy as np
P = Path(__file__).resolve().parents[1]; WD = P / 'work'; FZ = WD / 'frozen'; SIZE = dict(Body=2048, Head=1024, Sword=1024, Arrows=512); HEAD = ('Skull', 'Teeth', 'Jaw', 'Sinew.jaw', 'Helm', 'Rim.helm', 'Lining.helm')
KIND = [('steel', ('Helm', 'Cuir', 'Cuff', 'Hand', 'Finger', 'Boot')), ('gold', ('Rim', 'Ring')), ('teeth', ('Teeth',)), ('bone', ('Bone', 'Skull', 'Jaw')), ('cloth', ('Breech',)), ('dark', ('Lining',)), ('sinew', ('Sinew',)), ('blade', ('Blade', 'Guard')), ('grip', ('Grip',)), ('wood', ('High.Shaft', 'Flank.Shaft')), ('feather', ('High.Feather', 'Flank.Feather'))]
MATS = [k for k, _ in KIND]
def material(n): return next(k for k, a in KIND if n.startswith(a))
def source(which): return dict(np.load(FZ / ('rig.npz' if which in ('Body', 'Head') else f'props_{which}.npz')))
def labels(q, which): return source(which)['parts'].astype('U20')[q['part']]
def mats(q, which): return np.array([MATS.index(material(str(n))) for n in source(which)['parts']])[q['part']]
def both(*n): return [[f'{x}.{s}' for x in n] for s in 'RL']      # his right side stands on the left in the front picture
FI = [f'Finger.{n}{i}' for n in ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky') for i in ('', '1', '2')]
SETS = dict(skull=dict(which='Head', items=[['Skull', 'Jaw', 'Teeth.up', 'Teeth.low', 'Sinew.jaw']], el=0, tol=.0025), helmet=dict(which='Head', items=[['Helm.bowl', 'Helm.spike', 'Rim.helm']], el=8, tol=.003),
    cuirass=dict(which='Body', items=[['Cuirass.plate', 'Cuirass.lip', 'Rim.neck', 'Rim.arm.L', 'Rim.arm.R', 'Rim.waist']], el=0, tol=.004), breeches=dict(which='Body', items=[['Breeches']], el=0, tol=.004),
    ribs=dict(which='Body', items=[['Bone.collar.R', 'Bone.blade.R'], ['Bone.ribs.L', 'Bone.ribs.R', 'Bone.breast'], ['Bone.collar.L', 'Bone.blade.L']], el=0, tol=.003), spine=dict(which='Body', items=[['Bone.neck'], ['Bone.spine']], el=0, tol=.003),
    arms=dict(which='Body', items=both('Bone.humerus', 'Bone.ulna', 'Bone.radius'), el=0, tol=.003), legs=dict(which='Body', items=both('Bone.femur', 'Bone.tibia', 'Bone.fibula', 'Bone.patella', 'Sinew.knee'), el=0, tol=.003),
    gauntlets=dict(which='Body', items=both('Cuff.plate', 'Rim.cuff', 'Hand.plate', *FI), el=0, tol=.0015), boot_r=dict(which='Body', items=[['Boot.R', 'Rim.boot.R']], el=0, tol=.003), boot_l=dict(which='Body', items=[['Boot.L', 'Rim.boot.L']], el=0, tol=.003),
    sword=dict(which='Sword', items=[['Blade'], ['Guard', 'Grip', 'Ring.pommel']], el=0, tol=.002), arrows=dict(which='Arrows', items=[['High.Shaft', 'High.Feather'], ['Flank.Shaft', 'Flank.Feather']], el=0, tol=.002))
VIEW = dict(front=0, left=90, back=180, right=-90)
def axes(az, el):
    a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); u = np.cross(d, r)
    return d, r, u
def layout(s, q):
    """per view: axes and, for each item, its centre and its place in the picture (metres); one size for all views"""
    S = SETS[s]; lab = labels(q, S['which']); it = [q['v'][np.unique(q['f'][np.isin(lab, i)])] for i in S['items']]; assert all(len(x) for x in it), s; out = {}; need = 0; gap = .04
    for v, az in VIEW.items():
        d, r, u = axes(az, S['el']); w = np.array([[np.ptp(x @ r), np.ptp(x @ u)] for x in it]); c = [((x @ r).min() + (x @ r).max()) / 2 * r + ((x @ u).min() + (x @ u).max()) / 2 * u for x in it]; ax = 1 if S.get('stack') else 0; tot = w[:, ax].sum() + gap * w[:, ax].mean() * 4 * (len(it) - 1); o = np.zeros((len(it), 2)); p = -tot / 2
        for i in range(len(it)): o[i, ax] = p + w[i, ax] / 2; p += w[i, ax] + gap * 4 * w[:, ax].mean()
        if ax: o[:, 1] *= -1
        out[v] = dict(d=d, r=r, u=u, c=c, o=o); need = max(need, tot, w[:, 1 - ax].max())
    return out, need * 1.07
