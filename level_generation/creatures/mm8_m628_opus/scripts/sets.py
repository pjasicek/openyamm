"""What the paint steps share: the texture sets, the material of every face, and the paint sets (which parts stand in one picture, apart from each other, so that nothing hides anything).
Labels of the bow's parts carry .U or .D for its upper and lower half."""
from pathlib import Path
import math
import numpy as np
P = Path(__file__).resolve().parents[1]; WD = P / 'work'; FZ = WD / 'frozen'; SIZE = dict(Body=2048, Head=1024, Bow=1024)
HEAD = ('Skull', 'Teeth', 'Jaw', 'Dark.mouth', 'Mail', 'Lining.coif', 'Lining.bib')
_G = {}
def rig():
    if not _G: _G.update({k: v for k, v in np.load(FZ / 'rig.npz', allow_pickle=True).items()})
    return _G
MATS = ['plate', 'limb', 'wrap', 'brass', 'redwood', 'steel', 'steeldark', 'string', 'shaft', 'feather', 'point', 'belt', 'bone', 'boot', 'cloth', 'coat', 'dark', 'glove', 'lining', 'mail', 'sinew', 'teeth']
def names():
    return [str(x) for x in rig()['parts']]
def group(n): return 'Bow' if n.startswith('Bow.') else 'Head' if n.startswith(HEAD) else 'Body'
def labels(q):
    """name of every face of a geo file; bow parts by half"""
    n = np.array(names()).astype('U24')[q['part']]; b = np.char.startswith(n, 'Bow.'); z = q['v'][q['f']].mean(1)[:, 2]; n[b] = np.char.add(n[b], np.where(z[b] > float(rig()['bowmid']), '.U', '.D')); return n
def mats(q): return q['mat']
W_ = ['Bone.wrist.L', *[f'Bone.meta{i}.L' for i in range(1, 5)], *[f'Bone.finger{d}{k}.L' for d in range(5) for k in range(3)], 'Sinew.wrist.L']
T_ = ['Bone.tarsus.L', *[f'Bone.instep{i}.L' for i in range(5)], *[f'Bone.toe{d}{k}.L' for d in range(5) for k in range(2)], 'Sinew.ankle.L']; GF = ['Glove.hand', *[f'Glove.finger{d}{k}' for d in range(5) for k in range(3)]]
half = lambda *n: [[f'Bow.{x}.{h}' for x in n] for h in 'UD']; whole = lambda *n: [[f'Bow.{x}.{h}' for x in n for h in 'UD']]
SETS = dict(skull=dict(which='Head', items=[['Skull', 'Jaw', 'Teeth.U', 'Teeth.L']], tol=.0025), hood=dict(which='Head', items=[['Mail.coif']], el=12, tol=.004),
    coat=dict(which='Body', items=[['Coat.body', 'Button.coat']], tol=.004), skirt=dict(which='Body', items=[['Coat.skirt']], tol=.004), belts=dict(which='Body', items=[['Belt.band', 'Buckle.belt'], ['Belt.ankle', 'Buckle.ankle']], el=10, tol=.003, stack=True), bands=dict(which='Body', items=[['Band.1'], ['Band.0']], el=10, tol=.003, stack=True),
    ribs=dict(which='Body', items=[['Bone.blade.R'], ['Bone.neck'], ['Bone.ribs.L', 'Bone.ribs.R', 'Bone.breast', 'Bone.spine'], ['Bone.blade.L']], tol=.003), bones=dict(which='Body', items=[['Bone.humerus.R'], ['Bone.humerus.L', 'Bone.ulna.L', 'Bone.radius.L', 'Sinew.elbow.L'], ['Bone.femur.L', 'Bone.tibia.L', 'Bone.fibula.L', 'Bone.patella.L', 'Sinew.knee.L']], tol=.003),
    extrem=dict(which='Body', items=[W_, T_], tol=.0015), glove=dict(which='Body', items=[['Glove.arm'], GF], tol=.002), breeches=dict(which='Body', items=[['Breeches.R'], ['Breeches.L']], tol=.004), boot=dict(which='Body', items=[['Boot.shaft'], ['Shoe.R']], tol=.003),
    riser=dict(which='Bow', items=whole('Riser', 'Ring', 'Grip'), tol=.002), plates=dict(which='Bow', items=half('Plate') + half('Claw'), tol=.002), limbs=dict(which='Bow', items=half('Limb') + half('Shoe', 'Axle'), tol=.002),
    wheels=dict(which='Bow', items=half('Wheel') + [['Bow.Dish.D']], tol=.002), arrows=dict(which='Bow', items=[['Bow.Arrow.U', 'Bow.Arrow.D'], ['Bow.Spare.D']], tol=.002))
VIEW = dict(front=0, left=90, back=180, right=-90)
def axes(az, el):
    a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); u = np.cross(d, r)
    return d, r, u
def layout(s, q):
    """per view: axes and, for each item, its centre and its place in the picture (metres); one size for all views"""
    S = SETS[s]; lab = labels(q); it = [q['v'][np.unique(q['f'][np.isin(lab, i)])] for i in S['items']]; assert all(len(x) for x in it), (s, [len(x) for x in it]); out = {}; need = 0; gap = .04
    for v, az in VIEW.items():
        d, r, u = axes(az, S.get('el', 0)); w = np.array([[np.ptp(x @ r), np.ptp(x @ u)] for x in it]); c = [((x @ r).min() + (x @ r).max()) / 2 * r + ((x @ u).min() + (x @ u).max()) / 2 * u for x in it]; ax = 1 if S.get('stack') else 0; tot = w[:, ax].sum() + gap * w[:, ax].mean() * 4 * (len(it) - 1); o = np.zeros((len(it), 2)); p = -tot / 2
        for i in range(len(it)): o[i, ax] = p + w[i, ax] / 2; p += w[i, ax] + gap * 4 * w[:, ax].mean()
        if ax: o[:, 1] *= -1
        out[v] = dict(d=d, r=r, u=u, c=c, o=o); need = max(need, tot, w[:, 1 - ax].max())
    return out, need * 1.07
