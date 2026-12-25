"""The texture sets (Body, Head, Dagger) and the paint sets: which parts stand in one picture, each item apart from the others, so that nothing hides anything. Shared by uv.py, bake.py, repaint_views.py, project.py, merge.py."""
from pathlib import Path
import math, re
import numpy as np
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/frozen/rig.npz'); NAMES = [str(x) for x in g['parts']]; J = np.array([str(x) for x in g['names']])[g['w'].argmax(1)]
fam = lambda n: re.sub(r'\d+$', '', re.split(r'[._]', n)[0])      # Boot.L_sole -> Boot, Stud12 -> Stud
FAM = [fam(n) for n in NAMES]; HEAD = ('Skin', 'Eye', 'Hat', 'Mask', 'Knot'); SIZE = dict(Body=2048, Head=1024, Dagger=512)
belongs = lambda i: 'Dagger' if FAM[i] == 'Dagger' else 'Head' if FAM[i] in HEAD else 'Body'
def labels(q):
    """the paint item of every face: part name; hands are told apart from arms, the two trouser legs from each other"""
    n = np.array(NAMES)[q['part']].astype('U20'); c = q['v'][q['f']].mean(1); j = J[q['f']] if len(q['v']) == len(J) else None
    for s in 'LR':
        k = np.char.startswith(n, f'Arm.{s}'); h = np.zeros(len(n), bool) if j is None else (np.char.find(j.astype(str), '_Hand') >= 0).any(1) | (np.char.find(j.astype(str), 'Finger') >= 0).any(1); n[k & h] = f'Hand.{s}'
    k = n == 'Trousers'; n[k & (c[:, 0] > 0)] = 'Trousers.L'; n[k & (c[:, 0] <= 0)] = 'Trousers.R'; return n
like = lambda *w: [n for n in NAMES if n.startswith(w)]
SETS = dict(face=dict(which='Head', items=[like('Skin', 'Eye')], el=0, tol=.0025), hat=dict(which='Head', items=[like('Hat')], el=0, tol=.003), mask=dict(which='Head', items=[like('Mask'), like('Knot')], el=0, tol=.002),
    vest=dict(which='Body', items=[like('Vest', 'Stud', 'Frontpipe', 'Tab_')], el=0, tol=.004), caps=dict(which='Body', items=[like('Cap.R'), like('Collar'), like('Cap.L')], el=18, tol=.004), arms=dict(which='Body', items=[['Arm.R', 'Arm.R_lid'], ['Arm.L', 'Arm.L_lid']], el=0, tol=.003),
    hands=dict(which='Body', items=[['Hand.R', 'Ring'], ['Hand.L']], el=0, tol=.0013), trousers=dict(which='Body', items=[['Trousers.R'], ['Trousers.L']], el=0, tol=.004), boots=dict(which='Body', items=[like('Boot.R'), like('Boot.L')], el=0, tol=.003),
    gear=dict(which='Body', items=[like('Belt'), like('Cuff'), like('Bangle')], el=8, tol=.0025, stack=True), bags=dict(which='Body', items=[like('Pouch'), like('Sack'), like('Sheath')], el=0, tol=.003))
VIEW = dict(front=0, left=90, back=180, right=-90)
def axes(az, el): a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); return d, r, np.cross(d, r)
def layout(s, q):
    """per view: axes and, for each item, its centre and its place in the picture (metres); one size for all views"""
    S = SETS[s]; lab = labels(q); it = [q['v'][np.unique(q['f'][np.isin(lab, i)])] for i in S['items']]; out = {}; need = 0; gap = .04
    for v, az in VIEW.items():
        d, r, u = axes(az, S['el']); w = np.array([[np.ptp(x @ r), np.ptp(x @ u)] for x in it]); c = [((x @ r).min() + (x @ r).max()) / 2 * r + ((x @ u).min() + (x @ u).max()) / 2 * u for x in it]; ax = 1 if S.get('stack') else 0; tot = w[:, ax].sum() + gap * w[:, ax].mean() * 4 * (len(it) - 1); o = np.zeros((len(it), 2)); p = -tot / 2
        for i in range(len(it)): o[i, ax] = p + w[i, ax] / 2; p += w[i, ax] + gap * 4 * w[:, ax].mean()
        if ax: o[:, 1] *= -1
        out[v] = dict(d=d, r=r, u=u, c=c, o=o); need = max(need, tot, w[:, 1 - ax].max())
    return out, need * 1.07
