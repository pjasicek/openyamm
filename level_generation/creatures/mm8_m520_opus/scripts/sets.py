"""The paint sets: which parts stand in one picture, each item apart from the others so that nothing hides anything; and the names of the parts of the frozen mesh. Shared by uv.py, bake.py, repaint_views.py, project.py, merge.py, matcol.py and compose.py."""
from pathlib import Path
import math
import numpy as np
P = Path(__file__).resolve().parents[1]
LR = lambda *n: [f'{x}.{s}' for x in n for s in 'LR']
NAMES = ['Head', 'Eye', 'Hair', *LR('Whisker'), 'Brow', 'Torso', *LR('Arm', 'Hand', 'Leg', 'Foot'), 'NeckCord', 'Disc', 'ArmCord', *LR('Wrap', 'WrapCord'), 'Rope', 'Hide', 'HideIn', *LR('Boot', 'BootCuff', 'BootIn', 'Sole', 'Strap', 'Lace'), 'Boulder']
HEAD = {'Head', 'Eye', 'Hair', 'Whisker', 'Brow'}; TRIM = {'Disc', 'Rope', 'WrapCord', 'NeckCord', 'ArmCord', 'Lace', 'Strap'}; TIER = ('Disc', 'Rope', 'WrapCord'); TEX = ('Body', 'Head', 'Trim', 'Rock'); SIZE = dict(Body=2048, Head=1024, Trim=1024, Rock=1024); PAIRS = ('Whisker', 'Wrap', 'WrapCord', 'Boot', 'BootCuff', 'BootIn', 'Sole', 'Strap', 'Lace'); LINING = ('HideIn', 'BootIn')
NAMES_BASE = [x.split('.')[0] for x in NAMES]
MAT = dict(Eye='eye', Hair='hair', Whisker='hair', Brow='hair', NeckCord='cord', ArmCord='cord', Disc='disc', Rope='rope', WrapCord='thin', Wrap='wrap', Hide='hide', HideIn='hidein', Boot='boot', BootCuff='cuff', BootIn='bootin', Sole='sole', Strap='strap', Lace='strap', Boulder='rock')      # everything else is skin
def which_of(part): b = part.split('.')[0]; return 'Head' if b in HEAD else 'Trim' if b in TRIM else 'Rock' if b == 'Boulder' else 'Body'
def whole(s):
    """the triangles of one paint set out of all texture sets: dict v, f, uv, n, lab, inn, tex (index in TEX)"""
    ws = sorted({which_of(p) for i in SETS[s]['items'] for p in i}); g = [np.load(P / f'work/frozen/geo_{w}.npz') for w in ws]; q = {k: np.concatenate([x[k] for x in g]) for k in ('f', 'uv', 'n', 'lab', 'inn')}; q['v'] = g[0]['v']; q['tex'] = np.concatenate([np.full(len(x['f']), TEX.index(w)) for w, x in zip(ws, g)]); return q
def labels(q): return q['lab'].astype('U20')
def part(q): return np.array([NAMES.index(str(x)) for x in q['lab']])
def both(*n): return [[f'{x}.{s}' for x in n] for s in 'RL']   # his right side stands on the left in the front picture
VIEW = dict(front=(0, 0), left=(90, 0), back=(180, 0), right=(-90, 0), left45=(45, 0), right45=(-45, 0), above=(0, 55), below=(0, -45), behind=(180, 50), top=(0, 88)); BODY = dict(which='Body', el=0)
FOUR = ('front', 'left', 'back', 'right')
SETS = dict(face=dict(which='Head', items=[['Head', 'Eye']], el=0, tol=.0025, views=('front', 'left45', 'right45', 'left', 'right', 'below')),
    hair=dict(which='Head', items=[['Hair']], el=0, tol=.004, views=('back', 'left', 'right')), beard=dict(which='Head', items=[['Whisker.R'], ['Brow'], ['Whisker.L']], el=0, tol=.004, views=('front', 'left', 'right', 'back')),
    trunk=dict(BODY, items=[['Torso']], tol=.004, views=('front', 'left45', 'right45', 'left', 'back', 'right')), arms=dict(BODY, items=both('Arm'), tol=.003), hands=dict(BODY, items=both('Hand'), tol=.0025), legs=dict(BODY, items=both('Leg'), tol=.004), toes=dict(BODY, items=both('Foot'), tol=.003, views=('above', 'front')),
    hide=dict(BODY, items=[['Hide']], tol=.004), boots=dict(BODY, items=both('Boot', 'BootCuff', 'Strap', 'Lace', 'Sole'), tol=.003, views=('front', 'left', 'back', 'right', 'above')), wraps=dict(BODY, items=both('Wrap', 'WrapCord'), tol=.002), ropes=dict(BODY, items=[['Rope']], tol=.003, views=('front', 'left', 'back', 'right', 'above')), cords=dict(BODY, items=[['NeckCord', 'Disc'], ['ArmCord']], tol=.002, views=('front', 'back', 'above')),
    rock=dict(which='Rock', items=[['Boulder']], el=0, tol=.004, views=('front', 'left', 'back', 'right', 'top', 'below')))
def axes(az, el): a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); return d, r, np.cross(d, r)
def layout(s, q):
    """per view: axes and, for each item, its centre and its place in the picture (metres); one size for all views"""
    S = SETS[s]; lab = labels(q); it = [q['v'][np.unique(q['f'][np.isin(lab, i)])] for i in S['items']]; out = {}; need = 0
    for v in S.get('views', FOUR):
        d, r, u = axes(VIEW[v][0], VIEW[v][1] or S['el']); w = np.array([[np.ptp(x @ r), np.ptp(x @ u)] for x in it]); c = [((x @ r).min() + (x @ r).max()) / 2 * r + ((x @ u).min() + (x @ u).max()) / 2 * u for x in it]; gap = .16 * w[:, 0].mean(); tot = w[:, 0].sum() + gap * (len(it) - 1); o = np.zeros((len(it), 2)); p = -tot / 2
        for i in range(len(it)): o[i, 0] = p + w[i, 0] / 2; p += w[i, 0] + gap
        out[v] = dict(d=d, r=r, u=u, c=c, o=o); need = max(need, tot, w[:, 1].max())
    return out, need * 1.07
