"""What the paint steps share: the texture sets, the material of every part, and the paint sets (which parts stand in one picture, apart from each other, so that nothing hides anything, and from where they are seen)."""
from pathlib import Path
import fnmatch, math
import numpy as np
P = Path(__file__).resolve().parents[1]; WD = P / 'work'; FZ = WD / 'frozen'; SIZE = dict(Body=2048, Head=1024, Sword=1024); HEAD = ('Skull', 'Jaw', 'Teeth', 'Cheek', 'Eye', 'Dark')
KIND = [('teeth', ('Teeth',)), ('dark', ('Dark', 'Pad')), ('eye', ('Eye',)), ('blade', ('blade',)), ('fitting', ('guard', 'block', 'pommel')), ('grip', ('grip',)), ('bone', ('',))]
MATS = [k for k, _ in KIND]
def material(n): return next(k for k, a in KIND if n.startswith(a))
def source(which): return dict(np.load(FZ / ('body.npz' if which in ('Body', 'Head') else f'{which}.npz')))
def labels(q, which): return source(which)['parts'].astype('U20')[q['part']]
def mats(q, which): return np.array([MATS.index(material(str(n))) for n in source(which)['parts']])[q['part']]
def names(which, pats): return [str(n) for n in source(which)['parts'] if any(fnmatch.fnmatchcase(str(n), p) for p in pats)]
def both(*n): return [[f'{x}.{s}' for x in n] for s in 'RL']      # his right side stands on the left in the front picture
SIDES = dict(front=(0, 0), left=(90, 0), back=(180, 0), right=(-90, 0))
SETS = dict(skull=dict(which='Head', items=[['Skull', 'Cheek.*', 'Teeth.*', 'Eye.*']], views=dict(SIDES, top=(0, 85), under=(0, -55)), tol=.0025), jaw=dict(which='Head', items=[['Jaw']], views=dict(SIDES, top=(0, 80)), tol=.0025),
    spine=dict(which='Body', items=[['Neck.*'], ['Chestbone.*', 'Lumbar.*']], tol=.0025), ribs=dict(which='Body', items=[['Rib.*.R', 'Arch.R'], ['Sternum'], ['Rib.*.L', 'Arch.L']], tol=.002), shoulders=dict(which='Body', items=[['Collar.R'], ['Scapula.R'], ['Scapula.L'], ['Collar.L']], tol=.002),
    pelvis=dict(which='Body', items=[['Wing.R'], ['Sacrum'], ['Wing.L']], tol=.0025), upperarms=dict(which='Body', items=both('Humerus'), tol=.0025), forearms=dict(which='Body', items=[['Radius.R'], ['Ulna.R'], ['Ulna.L'], ['Radius.L']], tol=.0025),
    thighs=dict(which='Body', items=[['Femur.R'], ['Kneecap.R'], ['Kneecap.L'], ['Femur.L']], tol=.003), shins=dict(which='Body', items=[['Tibia.R'], ['Fibula.R'], ['Fibula.L'], ['Tibia.L']], tol=.003),
    hands=dict(which='Body', items=both('Carpus.*', 'Meta.[!t]*', 'Finger.*'), tol=.0012), feet=dict(which='Body', items=both('Foot.*', 'Meta.toe*', 'Toe.*'), views=dict(top=(0, 75), front=(0, 15), left=(90, 8), back=(180, 15), right=(-90, 8)), tol=.0015),
    blade=dict(which='Sword', items=[['blade']], views=dict(left=(90, 0), right=(-90, 0)), tol=.002), hilt=dict(which='Sword', items=[['guard', 'block', 'grip', 'pommel']], views=dict(left=(90, 0), top=(0, 90), right=(-90, 0), under=(0, -90)), tol=.002))
for S in SETS.values(): S.setdefault('views', SIDES)
def items(s):
    S = SETS[s]; return [names(S['which'], i) for i in S['items']]
def axes(az, el):
    a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); u = np.cross(d, r)
    return d, r, u
def layout(s, q):
    """per view: axes and, for each item, its centre and its place in the picture (metres); one size for all views"""
    S = SETS[s]; lab = labels(q, S['which']); it = [q['v'][np.unique(q['f'][np.isin(lab, i)])] for i in items(s)]; assert all(len(x) for x in it), s; out = {}; need = 0; gap = .04
    for v, (az, el) in S['views'].items():
        d, r, u = axes(az, el); w = np.array([[np.ptp(x @ r), np.ptp(x @ u)] for x in it]); c = [((x @ r).min() + (x @ r).max()) / 2 * r + ((x @ u).min() + (x @ u).max()) / 2 * u for x in it]; tot = w[:, 0].sum() + gap * w[:, 0].mean() * 4 * (len(it) - 1); o = np.zeros((len(it), 2)); p = -tot / 2
        for i in range(len(it)): o[i, 0] = p + w[i, 0] / 2; p += w[i, 0] + gap * 4 * w[:, 0].mean()
        out[v] = dict(d=d, r=r, u=u, c=c, o=o); need = max(need, tot, w[:, 1].max())
    return out, need * 1.07
