"""The paint sets: which faces stand in one picture. Every item has its own upright frame (an arm stands along its bone) and is set apart from the others, so nothing hides anything. Shared by repaint_views.py and project.py."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/frozen/rig.npz'); NAMES = [str(x) for x in g['parts']]; J = [str(x) for x in g['joints']]; GEO = {k: dict(np.load(P / f'work/frozen/geo_{k}.npz')) for k in ('Head', 'Body')}
def wt(*n): return g['W'][:, [i for i, j in enumerate(J) if any(x in j for x in n)]].sum(1)
ARM = {s: wt(f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand', f'B_{s}_Finger') for s in 'LR'}; HAND = {s: wt(f'B_{s}_Hand', f'B_{s}_Finger') for s in 'LR'}; LEG = {s: wt(f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', f'B_{s}_Toe') for s in 'LR'}; AR = ARM['L'] + ARM['R']
def upright(a, b):
    """rows right, front (towards the viewer of the front picture), up; up runs from joint b to joint a"""
    A, B = (g['head'][J.index(x)] for x in (a, b)); u = (A - B) / np.linalg.norm(A - B); f = np.array([0, -1., 0]); f -= u * (f @ u); f /= np.linalg.norm(f); return np.stack([np.cross(u, f) * -1, f, u]) if False else np.stack([np.cross(f, u) * -1, f, u])
I = np.array([[1., 0, 0], [0, -1, 0], [0, 0, 1]])
def F(set_, *parts, fn=None):
    q = GEO[set_]; m = np.isin(np.array(NAMES)[q['part']], parts)
    if fn is not None: v = q['f'][m]; m[np.flatnonzero(m)[~fn(v, q['v'][v].mean(1))]] = False
    return m
side = lambda s: (lambda v, c: c[:, 0] * (1 if s == 'L' else -1) > 0); fr = {s: upright(f'B_{s}_UpperArm', f'B_{s}_Hand') for s in 'LR'}; hf = {s: upright(f'B_{s}_Forearm', f'B_{s}_Finger2') for s in 'LR'}
ALL = ('front', 'left', 'back', 'right'); pair = lambda fn: [fn('R'), fn('L')]      # his right side stands on the left of the front picture
SETS = dict(
    face=dict(which='Head', items=[(F('Head', 'skin', 'hair', 'band'), I)], tol=.003, views=ALL),
    torso=dict(which='Body', items=[(F('Body', 'skin', fn=lambda v, c: (c[:, 2] > .83) & (AR[v].mean(1) < .75)), I)], tol=.004, views=ALL),
    arms=dict(which='Body', items=pair(lambda s: (F('Body', 'skin', fn=lambda v, c: (ARM[s][v].mean(1) > .12) & (HAND[s][v].mean(1) < .6)), fr[s])), tol=.004, views=ALL),
    hands=dict(which='Body', items=pair(lambda s: (F('Body', 'skin', fn=lambda v, c: HAND[s][v].mean(1) > .3), hf[s])), tol=.0016, views=ALL),
    legs=dict(which='Body', items=pair(lambda s: (F('Body', 'skin', fn=lambda v, c: (c[:, 2] < .92) & (LEG[s][v].mean(1) > .4)), I)), tol=.004, views=ALL),
    cloth=dict(which='Body', items=[(F('Body', 'cloth', fn=lambda v, c: c[:, 1] < .02), I), (F('Body', 'cloth', fn=lambda v, c: c[:, 1] >= .02), I)], tol=.0022, views=('front', 'back')),
    bracers=dict(which='Body', items=pair(lambda s: (F('Body', 'bracers', fn=side(s)), fr[s])), tol=.003, views=ALL),
    belt=dict(which='Body', items=[(F('Body', 'belt', 'mount', 'gem'), I)], tol=.003, views=ALL))
AZ = dict(front=0, left=90, back=180, right=-90)
def layout(s):
    """view -> per item: right, up, towards the viewer, centre, place in the picture; one scale for all views. Size = metres over the picture."""
    S = SETS[s]; q = GEO[S['which']]; out = {}; need = 0; vs = [q['v'][np.unique(q['f'][m])] for m, _ in S['items']]
    for v in S['views']:
        a = np.radians(AZ[v]); L = [(np.cos(a) * M[0] - np.sin(a) * M[1], M[2], np.sin(a) * M[0] + np.cos(a) * M[1]) for _, M in S['items']]; w = np.array([[np.ptp(x @ r), np.ptp(x @ u)] for x, (r, u, d) in zip(vs, L)]); gap = .16 * w[:, 0].mean() if len(L) > 1 else 0; tot = w[:, 0].sum() + gap * (len(L) - 1); p = -tot / 2; o = []
        for i, (x, (r, u, d)) in enumerate(zip(vs, L)): c = ((x @ r).min() + (x @ r).max()) / 2 * r + ((x @ u).min() + (x @ u).max()) / 2 * u; o.append(dict(r=r, u=u, d=d, c=c, o=p + w[i, 0] / 2)); p += w[i, 0] + gap
        out[v] = o; need = max(need, tot, w[:, 1].max())
    return out, need * 1.08
