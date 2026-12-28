"""The paint sets: what stands in one picture. Every item has its own upright frame (an arm stands along its bone) and is set apart from the others, so nothing hides anything. GROUPS: what the merge and the tones treat as one thing. Shared by repaint_views.py, project.py, merge.py, compose.py."""
from common import *
g = rig(); J = [str(x) for x in g['names']]; GEO = {k: dict(np.load(F_ / f'geo_{k}.npz')) for k in SETS_}; EYE = g['eye'].astype(float)
def group(pt, mt):
    s = pt[-1] if pt[-2:] in ('.L', '.R') else ''; q = dict(Hair='hair', Eye='eye', Vest='vest', Edge='fur', Trousers='trousers', Pocket='pocket', Flap='pocket', Tooth='tooth', Tab='pouch', Guard='guard' + s, Shaft='shaft', Fletch='fletch', Feather='feather', String='string', wood='bow_wood', horn='bow_horn', riser='bow_wood', bronze='bow_bronze', wrap='bow_wrap', shaft='live_shaft', fletch='live_fletch', nock='live_nock', copper='live_copper').get(mt)
    if q: return q
    if mt == 'Pin': return 'pin'
    if mt == 'Cord': return 'cord'
    if mt == 'Pouch': return 'quiver' if pt == 'Quiver' else 'pouch'
    return {'Head': 'face', 'Neck': 'face', 'Chest': 'trunk', 'Arm.' + s: 'arm' + s, 'Mail.' + s: 'arm' + s, 'Hand.' + s: 'hand' + s, 'Leg.' + s: 'foot' + s, 'Boot.' + s: 'foot' + s}[pt]
NAMES = []
for k, q in GEO.items():
    a = [group(str(g['PN'][p]), str(g['MT'][m])) for p, m in zip(q['part'], q['mat'])]; [NAMES.append(x) for x in dict.fromkeys(a) if x not in NAMES]; q['grp'] = np.array([NAMES.index(x) for x in a]); q['PT'] = g['PN'][q['part']]; q['MT'] = g['MT'][q['mat']]
def upright(u):
    """rows right, front (towards the viewer of the front picture), up"""
    u = nrm(np.asarray(u, float)); f = np.array([0, -1., 0]); f = nrm(f - u * (f @ u)); return np.stack([np.cross(f, u) * -1, f, u])
def bone(a, b): return upright(g['pos'][J.index(a)] - g['pos'][J.index(b)])
I = np.array([[1., 0, 0], [0, -1, 0], [0, 0, 1]])
ALL_ = dict(v=GEO['Head']['v'], **{k: np.concatenate([GEO[s][k] for s in SETS_]) for k in ('f', 'uv', 'n', 'grp', 'PT', 'MT')}, at=np.repeat([0, 1], [len(GEO[s]['f']) for s in SETS_])); CUT = dict(Head=slice(0, len(GEO['Head']['f'])), Body=slice(len(GEO['Head']['f']), None)); CEN = ALL_['v'][ALL_['f']].mean(1)
def F(*grp, fn=None, pt=None):
    """faces of both atlases by group, part and a rule on the middle of the face"""
    m = np.isin(ALL_['grp'], [NAMES.index(x) for x in grp if x in NAMES])
    if pt: m &= np.isin(ALL_['PT'], pt)
    return m & fn(CEN) if fn is not None else m
pair = lambda fn: [fn('R'), fn('L')]      # her right side stands on the left of the front picture
def longest(m): p = ALL_['v'][np.unique(ALL_['f'][m])]; return p.mean(0), np.linalg.svd(p - p.mean(0), full_matrices=False)[2]
bow = F('bow_wood', 'bow_horn', 'bow_bronze', 'bow_wrap', 'string'); bc, bu = longest(bow); bu = bu * np.sign(bu[:, 2:3] + 1e-9); long = bu[0] * np.sign(bu[0][1]); flat = np.cross(long, bu[1])
def half(s): u = long * s; f = nrm(flat); return np.stack([np.cross(f, u) * -1, f, u])       # front = the broad side of the bow, upright, tip up
_, qu = longest(F('quiver')); qu = qu[0] * np.sign(qu[0][2]); qf = np.array([0, 1., 0]); qf = nrm(qf - qu * (qf @ qu)); QF = np.stack([np.cross(qf, qu) * -1, qf, qu])     # front = the side that looks away from her back
live = ('live_shaft', 'live_fletch', 'live_nock', 'live_copper'); lc, lu = longest(F(*live)); lu = lu[0] * np.sign(lu[0][2]); LF = upright(lu); lmid = float(lc @ lu)
ALL = ('front', 'left', 'back', 'right'); ln = lambda s: (lambda c: ((c @ lu) > lmid) == (s > 0)); bh = lambda s: (lambda c: (c - bc) @ long * s > 0)
sg = lambda s: 1 if s == 'L' else -1; rim_ = lambda s: (lambda c: (c[:, 0] * sg(s) > .098) & (c[:, 2] > 1.20)); wr = {s: g['pos'][J.index(f'B_{s}_Hand')] for s in 'LR'}; ax = {s: nrm(g['pos'][J.index(f'B_{s}_Forearm')] - wr[s]) for s in 'LR'}; JO = {s: g['pos'][J.index(f'B_{s}_UpperArm')] for s in 'LR'}
# an item: faces that take their paint from this picture, its upright frame, faces that are only shown so that no torn edge stands in the picture
SETS = dict(
    face=dict(which='Head', items=[(F('face', 'eye'), I)], tol=.0025, views=ALL),
    hair=dict(which='Head', items=[(F('hair'), I)], tol=.0016, views=ALL + ('top',)),
    vest=dict(which='Body', items=[((F('vest', 'fur') | F('trunk', fn=lambda c: ~(rim_('L')(c) | rim_('R')(c))) | F('cord', 'pin', pt=('Chest',))), I, F('face', fn=lambda c: c[:, 2] < 1.505))], tol=.0030, views=ALL),
    arms=dict(which='Body', items=pair(lambda s: (F(f'arm{s}') | F('trunk', fn=rim_(s)), bone(f'B_{s}_UpperArm', f'B_{s}_Hand'), F(f'hand{s}') | F('trunk', fn=lambda c: (c[:, 0] * sg(s) > .055) & (c[:, 2] > 1.17)))), tol=.003, views=ALL),
    hands=dict(which='Body', items=pair(lambda s: (F(f'hand{s}'), bone(f'B_{s}_Forearm', f'B_{s}_Finger2'), F(f'arm{s}', fn=lambda c: (c - wr[s]) @ ax[s] < .085))), tol=.0018, views=ALL),
    guards=dict(which='Body', items=pair(lambda s: (F(f'guard{s}'), bone(f'B_{s}_Forearm', f'B_{s}_Hand'))), tol=.002, views=ALL),
    trousers=dict(which='Body', items=pair(lambda s: (F('trousers', 'cord', pt=(f'Leg.{s}',)), I)), tol=.0035, views=ALL),
    pockets=dict(which='Body', items=pair(lambda s: (F('pocket', 'pin', pt=(f'Pocket.{s}',)), I)), tol=.002, views=ALL),
    feet=dict(which='Body', items=pair(lambda s: (F(f'foot{s}'), I)), tol=.0025, views=ALL + ('sole',)),
    bow=dict(which='Body', items=[(F('bow_wood', 'bow_horn', 'bow_bronze', 'bow_wrap', 'string', fn=bh(s)), half(s)) for s in (1, -1)], tol=.002, views=ALL),
    quiver=dict(which='Body', items=[(F('quiver') | F('pin', pt=('Quiver',)), QF)], tol=.0025, views=ALL),
    arrows=dict(which='Body', items=[(F('shaft', 'fletch'), QF)], tol=.0015, views=ALL),
    arrow=dict(which='Body', items=[(F(*live, fn=ln(s)), LF) for s in (1, -1)], tol=.0015, views=ALL),
    feathers=dict(which='Body', items=[(F('feather'), QF)], tol=.002, views=('front', 'back')),
    small=dict(which='Body', items=[(F('pouch'), I), (F('tooth'), I)], tol=.0015, views=ALL))
for d in SETS.values(): d['own'] = [i[0] for i in d['items']]; d['items'] = [(i[0] | i[2] if len(i) > 2 else i[0], i[1]) for i in d['items']]
AZ = dict(front=0, left=90, back=180, right=-90)
def layout(s):
    """view -> per item: right, up, towards the viewer, centre, place in the picture, own scale; the middle scale serves all views. Size = metres over the picture."""
    S = SETS[s]; q = ALL_; out = {}; need = 0; vs = [q['v'][np.unique(q['f'][m])] for m, _ in S['items']]; big = max(np.ptp(x @ M[2]) for x, (_, M) in zip(vs, S['items'])); zo = [big / np.ptp(x @ M[2]) if s == 'small' else 1. for x, (_, M) in zip(vs, S['items'])]
    for v in S['views']:
        if v in AZ: a = np.radians(AZ[v]); L = [(np.cos(a) * M[0] - np.sin(a) * M[1], M[2], np.sin(a) * M[0] + np.cos(a) * M[1]) for _, M in S['items']]
        elif v == 'top': L = [(M[0], -M[1], M[2]) for _, M in S['items']]                      # from above, forehead at the bottom of the picture
        else: L = [(M[0], M[1], -M[2]) for _, M in S['items']]                                 # soles from below, toes up
        w = np.array([[np.ptp(x @ r) * k, np.ptp(x @ u) * k] for x, (r, u, d), k in zip(vs, L, zo)]); gap = .16 * w[:, 0].mean() if len(L) > 1 else 0; tot = w[:, 0].sum() + gap * (len(L) - 1); p = -tot / 2; o = []
        for i, (x, (r, u, d)) in enumerate(zip(vs, L)): c = ((x @ r).min() + (x @ r).max()) / 2 * r + ((x @ u).min() + (x @ u).max()) / 2 * u; o.append(dict(r=r, u=u, d=d, c=c, o=p + w[i, 0] / 2, k=zo[i])); p += w[i, 0] + gap
        out[v] = o; need = max(need, tot, w[:, 1].max())
    return out, need * 1.08
if __name__ == '__main__':
    n = sum(m.astype(int) for d in SETS.values() for m in d['own'])
    print('faces in no picture:', {NAMES[i]: int(c) for i, c in zip(*np.unique(ALL_['grp'][n == 0], return_counts=True))}, 'in two:', int((n > 1).sum()), 'pictures', sum(len(d['views']) for d in SETS.values()))
