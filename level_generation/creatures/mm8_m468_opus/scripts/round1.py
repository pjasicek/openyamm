"""round1.py [points..]: the 17 points of review/panel1/panel.md measured in one run (1 2 4 5 6 7 10 11 12 13 14 15), from work/frozen or RIG= / CL= (relative to the project). Metres, he faces -y; printed forward = -y."""
import os, sys
from geo import *
import rt
from scipy.spatial.transform import Rotation as Ro
r = rt.Rig(P / os.environ.get('RIG', 'work/frozen/rig.npz')); C = np.load(P / os.environ.get('CL', 'work/frozen/clips.npz')); ix, NM = r.ix, r.NM; F = r.g['f']; PN = [str(x) for x in r.g['parts']]; PT = np.array(PN)[r.g['part']]; BA = np.array([x.split('.')[0] for x in PT]); W = r.W
wt = lambda *k: W[:, [i for i, x in enumerate(NM) if x.startswith(k)]].sum(1); on = {int(x) for x in sys.argv[1:]} or set(range(1, 18)); ARM = np.maximum(wt('B_L_UpperArm', 'B_L_Forearm', 'B_L_Hand', 'B_L_Finger'), wt('B_R_UpperArm', 'B_R_Forearm', 'B_R_Hand', 'B_R_Finger'))
def sk(n, fr=slice(None)): return r.skin(C[n + '|R'][fr], C[n + '|p'][fr])
def tip(s, k): i = ix[f'B_{s}_Finger{k}3']; v = np.nonzero(W[:, i] > .6)[0]; d = r.V[v] - r.Bp[i]; a = -r.BR[i][:, 0]; return v[(d @ a).argmax()]
def ang(a, b): return np.degrees(np.arccos(np.clip((un(a) * un(b)).sum(-1), -1, 1)))
def elbow(n, s): p = C[n + '|p']; u, e, h = (p[:, ix[f'B_{s}_{x}']] for x in ('UpperArm', 'Forearm', 'Hand')); return 180 - ang(e - u, h - e)
def turnrate(n, j): R = C[n + '|R'][:, ix[j]]; return np.degrees(np.linalg.norm(Ro.from_matrix(R[1:] @ R[:-1].transpose(0, 2, 1)).as_rotvec(), axis=1))
def inside(X, q, f, lim=.05):
    """deepest of the vertices q in the layer f (mm) and how many are deeper than 2 mm"""
    d, i, p_, b, n = Tree(X, f).near(X[q], lim); s = ((X[q] - p_) * n).sum(1); e = np.where((i >= 0) & (s < 0) & (np.abs(s) > .5 * d), d, 0); return e.max() * 1e3, int((e > .002).sum())
L = lambda a, k=0: np.round(a, k).astype(int).tolist() if k == 0 else np.round(a, k).tolist()
SK = BA == 'Skin'; fs = lambda m: F[m[F].all(1)]; TRUNK = SK & (ARM < .1) & (r.V[:, 2] > .9); WEB = {s: np.nonzero(np.isin(PT, [f'Web.{s}'] + [f'Spine{k}.{s}' for k in (1, 2, 3)]))[0] for s in 'LR'}; SP3 = {s: np.nonzero(PT == f'Spine3.{s}')[0] for s in 'LR'}
if on & {1, 4, 10, 11}:
    X = sk('Attack'); T = {k: X[:, tip('R', k)] for k in (2, 3, 4, 5)}; m = T[3]
    if 1 in on:
        print('1 middle tip x, height, forward f12-19:', [[round(float(a), 2) for a in (q[0], q[2], -q[1])] for q in m[12:20]]); print('  whole mesh furthest', round(float(-X[..., 1].min()), 3), 'frame', int(X[..., 1].min(1).argmin()), '| elbow R f0-24', L(elbow('Attack', 'R')[:25])); v = np.gradient(m, axis=0) * 30; print('  tip m/s f6-24', L(np.linalg.norm(v, axis=1)[6:25], 1)); print('  claws against their path f13-17', {k: L(ang(T[k] - C['Attack|p'][:, ix[f'B_R_Finger{k}3']], np.gradient(T[k], axis=0))[13:18]) for k in T}); p = C['Attack|p']; print('  pelvis fwd', L(-p[:, 0, 1] * 100), '\n  feet fwd cm', {s: L(-p[:, ix[f'B_{s}_Toe0'], 1] * 100) for s in 'LR'}, 'up', {s: L(p[:, ix[f'B_{s}_Toe0'], 2] * 100) for s in 'LR'}); print('  peak turn of', {j: int(turnrate('Attack', j)[:22].argmax()) + 1 for j in ('B_Pelvis', 'B_Spine2', 'B_R_UpperArm', 'B_R_Forearm', 'B_R_Hand')}, 'lowest mm', L(X[..., 2].min(1) * 1e3))
    if 4 in on: a = T[3] - C['Attack|p'][:, ix['B_R_Finger33']]; print('4 middle claw turns deg per frame into f9-20', L(ang(a[1:], a[:-1])[8:20]), 'hand', L(turnrate('Attack', 'B_R_Hand')[8:20]))
    if 10 in on: q = SP3['L'][W[SP3['L']][:, ix['B_L_Web32']] > .5]; hf = fs(SK & (wt('B_L_Hand', 'B_L_Finger', 'B_L_Forearm') > .5)); print('10 lowest left spine in hand/forearm: mm', [round(inside(x, q, hf)[0]) for x in X]); 
    if 11 in on:
        q = np.nonzero(np.isin(BA, ('Vest', 'Tufts')) & (wt('B_Flap') > .3))[0]; bt = fs(np.isin(BA, ('Belt', 'Trousers')) & (ARM < .3)); print('11 front flaps in belt and trousers mm', L([inside(x, q, bt, .03)[0] for x in X]))
if on & {2, 5, 6, 7}:
    X = sk('Death'); n = len(X); p = C['Death|p']
    if 2 in on:
        for s in 'LR':
            for nm, m in (('toes', SK & (wt(f'B_{s}_Toe0') > .5)), ('knee', np.isin(BA, ('Skin', 'Trousers')) & (np.minimum(W[:, ix[f'B_{s}_Thigh']], W[:, ix[f'B_{s}_Calf']]) > .12))):
                q = np.nonzero(m)[0]; z = X[:, q, 2]; lo = z.min(1); st = []
                for f in range(n - 1): c = (z[f] < .006) & (z[f + 1] < .006); st.append(float(np.linalg.norm((X[f + 1, q] - X[f, q])[c][:, :2], axis=1).min()) * 1e3 if c.any() else -1.)
                print(f'2 {s} {nm} lowest mm', L(lo * 1e3)); print(f'     slide mm per frame while down (-1 = in the air)', L(st), 'sum to f41', round(sum(max(x, 0) for x in st[:41])))
            print('     ', s, 'joints back cm: toe', L(p[:, ix[f'B_{s}_Toe0'], 1] * 100)[::3], 'knee', L(p[:, ix[f'B_{s}_Calf'], 1] * 100)[::3])
        print('  hips fwd cm', L(-p[:, 0, 1] * 100)[::3], 'height', L(p[:, 0, 2] * 100)[::3])
    if 5 in on:
        q = WEB['L'][r.V[WEB['L']][:, 0] > 0]; tf = fs((TRUNK | np.isin(BA, ('Vest',))) & (ARM < .1)); far = q[Tree(r.V, tf).near(r.V[q])[0] > .05]; print('5 left web (away from its root) in vest and skin mm', L([inside(x, far, fs(TRUNK), .08)[0] for x in X[30:]]), 'vest', L([inside(x, far, fs((BA == 'Vest') & (ARM < .3)), .04)[0] for x in X[30:]])); print('  left elbow height mm f36-57', L(p[36:, ix['B_L_Forearm'], 2] * 1e3), 'shoulder', L(p[36:, ix['B_L_UpperArm'], 2] * 1e3)); print('  upper arm turns', L(turnrate('Death', 'B_L_UpperArm')[36:]), 'forearm', L(turnrate('Death', 'B_L_Forearm')[36:]))
    if 6 in on:
        for nm, m in (('hips', np.isin(BA, ('Trousers', 'Belt')) & (r.V[:, 2] > .88)), ('belly', TRUNK & (r.V[:, 2] < 1.2)), ('ribs', TRUNK & (r.V[:, 2] > 1.2) & (r.V[:, 2] < 1.45)), ('thighs', (BA == 'Trousers') & (r.V[:, 2] < .85) & (r.V[:, 2] > .6))): print('6 lowest of', nm, L(X[38:, m, 2].min(1) * 1e3))
        m = np.isin(BA, ('Vest', 'Tufts')) & (wt('B_Vest') > .4); print('  back rag highest', L(X[38:, m, 2].max(1) * 1e3), 'belt top', round(float(X[-1][BA == 'Belt'][:, 2].max()) * 1e3))
    if 7 in on: hd = fs(SK & (wt('B_Head', 'B_Jaw', 'B_Neck') > .5)); q = np.nonzero(SK & (wt('B_R_Hand', 'B_R_Finger') > .5))[0]; print('7 right hand in head and neck mm f0-20', L([inside(x, q, hd, .06)[0] for x in X[:21]]), 'nearest mm', L([Tree(x, hd).near(x[q], 1.)[0].min() * 1e3 for x in X[:21]]))
if 12 in on:
    for n in ('Walk2', 'Jog', 'Sprint', 'Standing'):
        o = []
        for j in ('B_FlapR1', 'B_FlapL1', 'B_VestA1', 'B_VestA2', 'B_VestC2', 'B_L_Web12', 'B_L_Web22', 'B_R_Web32'):
            if j not in ix: continue
            i = ix[j]; S = ix['B_Spine2']; R, p = C[n + '|R'], C[n + '|p']; e = p[:, i] - R[:, i][:, :, 0] * .2; q = np.einsum('nba,nb->na', R[:, S], e - p[:, S]); d = np.diff(q, axis=0); o.append((j[2:], round(np.linalg.norm(q[-1] - q[0]) * 1e3, 1), 'speed step joint/largest elsewhere', round(np.linalg.norm(d[0] - d[-1]) * 1e3, 1), round(np.linalg.norm(np.diff(d, axis=0), axis=1).max() * 1e3, 1)))
        print('12', n, 'end to start mm', o)
if 13 in on:
    for n in ('Walk2', 'Jog', 'Sprint'):
        X = sk(n)[:-1]
        for s in 'LR':
            q = np.nonzero(SK & (wt(f'B_{s}_Toe0', f'B_{s}_Foot') > .8) & (np.abs(r.V[:, 1] - r.Bp[ix[f'B_{s}_Toe0']][1]) < .04) & (r.V[:, 2] < .04 + (.0 if s == 'R' else .12)))[0]; b = X[:, q].mean(1); lo = X[:, SK & (wt(f'B_{s}_Toe0', f'B_{s}_Foot') > .5), 2].min(1); m = lo < .006; print(f'13 {n} {s} ball of the foot sideways mm while down', L((b[m, 0] - b[m, 0].mean()) * 1e3), 'range', round(float(np.ptp(b[m, 0])) * 1e3, 1))
if 14 in on: print('14 Hit left elbow', L(elbow('Hit', 'L')), 'change', L(np.diff(elbow('Hit', 'L')))); X = sk('Hit'); q = WEB['L'][W[WEB['L']][:, ix['B_L_Web22']].argmax()]; print('   middle web tip mm per frame', L(np.linalg.norm(np.diff(X[:, q], axis=0), axis=1) * 1e3))
if 15 in on: [print('15 Cast elbow', s, L(elbow('Cast', s))[12:26], 'hand', [[round(float(a), 2) for a in q] for q in C['Cast|p'][17:20, ix[f'B_{s}_Hand']]]) for s in 'RL']
