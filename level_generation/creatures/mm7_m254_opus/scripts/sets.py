"""The paint sets: which parts stand in one picture, each item apart from the others, so that nothing hides anything. Shared by repaint_views.py, project.py, merge.py.
views: name -> (azimuth, elevation) of the camera; turn: extra azimuth per item (the back apron shows its outer side beside the front one)."""
from pathlib import Path
import math
import numpy as np
P = Path(__file__).resolve().parents[1]; WD = P / 'work'; g = np.load(WD / 'frozen/rig.npz'); NAMES = [str(x) for x in g['parts']]
def labels(q): return np.array(NAMES)[q['part']].astype('U20')      # part name of every face
def both(*n): return [[f'{x}.{s}' for x in n] for s in 'RL']   # his right side stands on the left in the front picture
V4 = lambda el=0: dict(front=(0, el), left=(90, el), back=(180, el), right=(-90, el))
SETS = dict(
    face=dict(which='Head', items=[['Head']], views=dict(front=(0, 0), left=(52, 0), right=(-52, 0), under=(0, -48)), tol=.0025),
    crown=dict(which='Head', items=[['Crown']], views=dict(V4(4), top=(0, 62)), tol=.003),
    beard=dict(which='Head', items=[['Socket.R', 'Horn.R'], ['Beard'], ['Socket.L', 'Horn.L']], views=V4(), tol=.002),
    headcloth=dict(which='Head', items=[['HeadCloth']], views=V4(), tol=.004),
    collar=dict(which='Body', items=[['Collar', 'Studs']], views=dict(front=(0, 14), left=(90, 32), back=(180, 14), right=(-90, 32), top=(0, 78)), tol=.004),
    trunk=dict(which='Body', items=[['Trunk']], views=V4(), tol=.004),
    arms=dict(which='Body', items=both('ShoulderCap', 'Arm'), views=V4(), tol=.003),
    hands=dict(which='Body', items=both('Hand'), views=V4(), tol=.0015),
    cuffs=dict(which='Body', items=both('Bracer') + both('Anklet'), views=V4(), tol=.003),
    hips=dict(which='Body', items=[['Pelvis', 'Belt', 'LegHem.L', 'LegHem.R']], views=dict(V4(), under=(0, -62)), tol=.003),
    aprons=dict(which='Body', items=[['ApronFront'], ['ApronBack']], turn=[0, 180], views=dict(front=(0, 0)), tol=.004),
    legs=dict(which='Body', items=both('Leg'), views=V4(), tol=.004),
    feet=dict(which='Body', items=both('Foot'), views=dict(V4(8), top=(0, 66)), tol=.003))
def axes(az, el): a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); return d, r, np.cross(d, r)
def layout(s, q):
    """per view: for each item its axes d, r, u, its centre and its place in the picture (metres); one size for all views"""
    S = SETS[s]; lab = labels(q); it = [q['v'][np.unique(q['f'][np.isin(lab, i)])] for i in S['items']]; tu = S.get('turn', [0] * len(it)); out = {}; need = 0
    for v, (az, el) in S['views'].items():
        A = [axes(az + t, el) for t in tu]; w = np.array([[np.ptp(x @ a[1]), np.ptp(x @ a[2])] for x, a in zip(it, A)]); c = [((x @ a[1]).min() + (x @ a[1]).max()) / 2 * a[1] + ((x @ a[2]).min() + (x @ a[2]).max()) / 2 * a[2] for x, a in zip(it, A)]; gap = .16 * w[:, 0].mean(); tot = w[:, 0].sum() + gap * (len(it) - 1); o = np.zeros((len(it), 2)); p = -tot / 2
        for i in range(len(it)): o[i, 0] = p + w[i, 0] / 2; p += w[i, 0] + gap
        out[v] = dict(A=A, c=c, o=o); need = max(need, tot, w[:, 1].max())
    return out, need * 1.07
