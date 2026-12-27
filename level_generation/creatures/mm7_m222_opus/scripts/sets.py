"""The paint sets: which faces stand in one picture. Every item has its own upright frame (an arm stands along its bone) and is set apart from the others, so nothing hides anything. Shared by repaint_views.py and project.py."""
import numpy as np
from raster import F_, OUT, P
g = np.load(F_ / 'rig.npz'); NAMES = [str(x) for x in g['parts']]; J = [str(x) for x in g['joints']]; GEO = {k: dict(np.load(F_ / f'geo_{k}.npz')) for k in ('Head', 'Body')}
def upright(a, b):
    """rows right, front (towards the viewer of the front picture), up; up runs from joint b to joint a"""
    A, B = (g['head'][J.index(x)] for x in (a, b)); u = (A - B) / np.linalg.norm(A - B); f = np.array([0, -1., 0]); f -= u * (f @ u); f /= np.linalg.norm(f); return np.stack([np.cross(f, u) * -1, f, u])
I = np.array([[1., 0, 0], [0, -1, 0], [0, 0, 1]])
def F(set_, *parts, fn=None):
    q = GEO[set_]; m = np.isin(np.array(NAMES)[q['part']], parts)
    if fn is not None: v = q['f'][m]; m[np.flatnonzero(m)[~fn(q['v'][v].mean(1))]] = False
    return m
side = lambda s: (lambda c: c[:, 0] * (1 if s == 'L' else -1) > 0); fr = {s: upright(f'B_{s}_Forearm', f'B_{s}_Finger2') for s in 'LR'}; ALL = ('front', 'left', 'back', 'right'); pair = lambda fn: [fn('R'), fn('L')]      # her right side stands on the left of the front picture
SETS = dict(
    face=dict(which='Head', items=[(F('Head', 'head', 'hair'), I)], tol=.003, views=ALL),
    helmet=dict(which='Head', items=[(F('Head', 'helmet', 'comb'), I)], tol=.003, views=ALL),
    trunk=dict(which='Body', items=[(F('Body', 'mail', 'collar', 'sash', 'belly', 'rag', 'arm_L', 'arm_R'), I)], tol=.004, views=ALL),
    leather=dict(which='Body', items=[(F('Body', 'straps', 'buckle', 'plate'), I)], tol=.003, views=ALL),
    scabbard=dict(which='Body', items=[(F('Body', 'scabbard', 'rings'), I)], tol=.003, views=ALL),
    hands=dict(which='Body', items=pair(lambda s: (F('Body', 'glove', 'cuffs', 'studs', fn=side(s)), fr[s])), tol=.0018, views=ALL),
    hips=dict(which='Body', items=[(F('Body', 'trunks', 'belt', 'thigh', 'wrap', 'bands'), I)], tol=.004, views=ALL),
    tassets=dict(which='Body', items=[(F('Body', 'tasset_R'), I), (F('Body', 'tasset_L'), I)], tol=.0025, views=('front', 'back')),
    legs=dict(which='Body', items=pair(lambda s: (F('Body', f'greave_{s}', f'shoe_{s}'), I)), tol=.003, views=ALL))
AZ = dict(front=0, left=90, back=180, right=-90)
def layout(s):
    """view -> per item: right, up, towards the viewer, centre, place in the picture; one scale for all views. Size = metres over the picture."""
    S = SETS[s]; q = GEO[S['which']]; out = {}; need = 0; vs = [q['v'][np.unique(q['f'][m])] for m, _ in S['items']]
    for v in S['views']:
        a = np.radians(AZ[v]); L = [(np.cos(a) * M[0] - np.sin(a) * M[1], M[2], np.sin(a) * M[0] + np.cos(a) * M[1]) for _, M in S['items']]; w = np.array([[np.ptp(x @ r), np.ptp(x @ u)] for x, (r, u, d) in zip(vs, L)]); gap = .16 * w[:, 0].mean() if len(L) > 1 else 0; tot = w[:, 0].sum() + gap * (len(L) - 1); p = -tot / 2; o = []
        for i, (x, (r, u, d)) in enumerate(zip(vs, L)): c = ((x @ r).min() + (x @ r).max()) / 2 * r + ((x @ u).min() + (x @ u).max()) / 2 * u; o.append(dict(r=r, u=u, d=d, c=c, o=p + w[i, 0] / 2)); p += w[i, 0] + gap
        out[v] = o; need = max(need, tot, w[:, 1].max())
    return out, need * 1.08
if __name__ == '__main__':
    left = {k: np.ones(len(q['f']), bool) for k, q in GEO.items()}
    for s, d in SETS.items():
        for m, _ in d['items']: left[d['which']] &= ~m
    print('faces in no picture:', {k: {NAMES[i]: int(c) for i, c in zip(*np.unique(GEO[k]['part'][m], return_counts=True))} for k, m in left.items()})
