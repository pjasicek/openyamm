"""round2.py [points ..]: the points of review/panel2/panel.md in one run (8 9 11 18 19 20 21 22 25 26), from work/frozen or RIG= / CL=. 20 = skin through whole cloth, hide and belt (with 23): on every frame of every clip 21 points of each skin face of trunk and legs. 11 = vest and fringe in belt loops and belt. ONLY=clip,clip."""
import os, sys
from geo import *
import rt
from scipy.spatial.transform import Rotation as Ro
r = rt.Rig(P / os.environ.get('RIG', 'work/frozen/rig.npz')); C = np.load(P / os.environ.get('CL', 'work/frozen/clips.npz')); ix, NM = r.ix, r.NM; F = r.g['f']; PN = [str(x) for x in r.g['parts']]; PT = np.array(PN)[r.g['part']]; BA = np.array([x.split('.')[0] for x in PT]); W = r.W; pf = PT[F[:, 0]]; bf = BA[F[:, 0]]
wt = lambda *k: W[:, [i for i, x in enumerate(NM) if x.startswith(k)]].sum(1); on = {int(x) for x in sys.argv[1:]} or set(range(1, 30)); ARM = {s: wt(*(f'B_{s}_{x}' for x in ('UpperArm', 'Forearm', 'Hand', 'Finger'))) for s in 'LR'}; ALL = os.environ.get('ONLY', 'Standing,Fidget,Walk2,Jog,Sprint,Attack,Cast,Hit,Death').split(',')
SK = {}
def sk(n):
    if n not in SK: SK[n] = r.skin(C[n + '|R'], C[n + '|p'])
    return SK[n]
ang = lambda a, b: np.degrees(np.arccos(np.clip((un(a) * un(b)).sum(-1), -1, 1)))
def elbow(n, s): p = C[n + '|p']; u, e, h = (p[:, ix[f'B_{s}_{x}']] for x in ('UpperArm', 'Forearm', 'Hand')); return 180 - ang(e - u, h - e)
def rate(n, j): R = C[n + '|R'][:, ix[j]]; return np.degrees(np.linalg.norm(Ro.from_matrix(R[1:] @ R[:-1].transpose(0, 2, 1)).as_rotvec(), axis=1))
def tip(s, k): i = ix[f'B_{s}_Finger{k}3']; v = np.nonzero(W[:, i] > .6)[0]; d = r.V[v] - r.Bp[i]; return v[(d @ -r.BR[i][:, 0]).argmax()]
I = lambda x: np.round(x).astype(int).tolist()
def runs(d):
    """{frame: value} as short text"""
    return ' '.join(f'{k}:{v}' for k, v in d.items())
if 18 in on:
    X = sk('Attack'); x = X[:, tip('R', 3)]
    for s in 'RL': print('18 Attack elbow', s, 'f10-20', I(elbow('Attack', s)[10:21]), 'hand deg/frame into f11-20', I(rate('Attack', f'B_{s}_Hand')[10:20]), 'forearm', I(rate('Attack', f'B_{s}_Forearm')[10:20]))
    print('   middle claw f12-20 forward/height/x cm', [(-x[f] * [1, 1, -1] * 100)[[1, 2, 0]].round(1).tolist() for f in range(12, 21)])
if 19 in on:
    for s in 'RL': print('19 Hit elbow', s, I(elbow('Hit', s)[:12]), 'hand deg/frame', I(rate('Hit', f'B_{s}_Hand')[:12]), 'web tip mm/frame', I(1e3 * np.linalg.norm(np.diff(C['Hit|p'][:, ix[f'B_{s}_Web22']], axis=0), axis=1)[:11]))
if 22 in on:
    X = sk('Death')
    for s in 'LR': q = np.nonzero((BA == 'Skin') & (wt(f'B_{s}_Finger') > .5))[0]; print('22 Death lowest finger mm f42-57', s, I(1e3 * X[42:, q, 2].min(1)), 'each finger at the end', [int(round(1e3 * X[-1][np.nonzero((BA == 'Skin') & (wt(f'B_{s}_Finger{k}') > .5))[0], 2].min())) for k in range(1, 6)])
if 25 in on:
    X = sk('Death'); nk = F[(bf == 'Skin') & (wt('B_Neck', 'B_Spine2', 'B_Head', 'B_Jaw')[F].min(1) > .6)]
    for k in range(1, 6): q = np.nonzero((BA == 'Skin') & (wt(f'B_R_Finger{k}2', f'B_R_Finger{k}3') > .5))[0]; print('25 Death right finger', k, 'to throat mm f5-11', [int(round(1e3 * (Tree(X[f], nk).signed(X[f][q], .2)).min())) for f in range(5, 12)])
if 26 in on:
    X = sk('Standing')[0]; p = C['Standing|p'][0]
    for s in 'RL':
        e, w = p[ix[f'B_{s}_Forearm']], p[ix[f'B_{s}_Hand']]; ax = un(w - e); q = X[np.unique(F[(bf == 'Skin') & (ARM[s][F].min(1) > .6)])]; o = []
        for u in (.7, .8, .9, .95, 1.0, 1.05, 1.1): fr = [Tree(X, F[(bf == 'Skin')])]; c = e + (w - e) * u; a = np.linspace(0, 2 * np.pi, 72, endpoint=False); b1 = un(np.cross(ax, [1, 0, 0])); b2 = np.cross(ax, b1); d = np.outer(np.cos(a), b1) + np.outer(np.sin(a), b2); t = fr[0].ray(np.repeat(c[None], 72, 0), d, .1)[0]; Z = c + d * t[:, None]; side = un(np.cross(ax, [1, 0, 0])); fro = un(np.cross(ax, [0, 1., 0])); o.append((round(float(np.nanmax(Z @ side) - np.nanmin(Z @ side)) / .008735, 1), round(float(np.nanmax(Z @ fro) - np.nanmin(Z @ fro)) / .008735, 1)))
        print('26 forearm', s, 'profile, front in sprite px along .7 .. 1.1', o)
def deep(X, q, f, lim=.03):
    T = Tree(X, f); d, i, y, _, nn = T.near(X[q], lim); so = ((X[q] - y) * nn).sum(1); return np.where((i >= 0) & (np.abs(so) > .6 * d), -so, -1.) * 1e3
if 11 in on:
    CL_ = {s: F[pf == f'Clasp.{s}'] for s in 'LR'}; BE = F[pf == 'Belt']; q = np.nonzero(np.isin(BA, ('Vest', 'VestIn', 'Tufts')) & (r.V[:, 1] < -.08) & (r.V[:, 2] < 1.2))[0]; fr_ = F[np.isin(bf, ('Vest', 'VestIn', 'Tufts')) & (r.V[F].mean(1)[:, 1] < -.05) & (r.V[F].mean(1)[:, 2] < 1.25)]; E_ = np.unique(np.sort(np.r_[fr_[:, [0, 1]], fr_[:, [1, 2]], fr_[:, [2, 0]]], 1), axis=0)
    for n in ALL:
        X = sk(n); o = {'loop L': [], 'loop R': [], 'belt': []}
        for x in X[:-1] if n in ('Standing', 'Walk2', 'Jog', 'Sprint') else X:
            for s in 'LR':      # what lies over a loop as seen from in front of it and is cut by it: edges of the hide through the loop's faces
                T = Tree(x, CL_[s]); e = E_; a_, b_ = x[e[:, 0]], x[e[:, 1]]; l = np.linalg.norm(b_ - a_, axis=1); near = (np.linalg.norm((a_ + b_) / 2 - x[CL_[s]].mean((0, 1)), axis=1) < .12); t = T.ray(a_[near], un(b_ - a_)[near], .3)[0]; o[f'loop {s}'].append(int((t < l[near]).sum()))
            o['belt'].append(int(round(max(0, deep(x, q, BE).max()))))
        print('11', n, {k: f'frames {sum(v_ > (0 if k[0] == "l" else 2) for v_ in v)} of {len(v)} worst {max(v)} ' + runs({f: v_ for f, v_ in enumerate(v) if v_ > (0 if k[0] == 'l' else 2)})[:170] for k, v in o.items()}, flush=True)
if 21 in on:
    for n in ('Attack',):
        p, R = C[n + '|p'], C[n + '|R']; X = sk(n)
        for s, g in (('L', 1), ('R', -1)):
            j = ix[f'B_Flap{s}1']; q = np.nonzero(np.isin(BA, ('Vest', 'Tufts')) & (W[:, j] > .5) & (r.V[:, 2] < 1.16) & (np.abs(r.V[:, 0]) < .12))[0]; loc = np.einsum('nba,nb->na', R[:, 0], X[:, q].mean(1) - p[:, 0]); print('21', n, 'flap tip', s, len(q), 'points, against the pelvis, mm sideways per frame into f15-35', I(1e3 * np.diff(loc @ (r.BR[0].T @ np.array([1., 0, 0])))[14:35]))
if 20 in on:      # where trunk or leg skin and the outer face of cloth cut each other (edges of one through faces of the other, both ways) and how far skin stands out of the cloth there
    leg = np.nonzero((bf == 'Skin') & (ARM['L'][F].max(1) < .6) & (ARM['R'][F].max(1) < .6) & (r.V[F].mean(1)[:, 2] < 1.66) & (r.V[F].mean(1)[:, 2] > .3))[0]; eds = lambda f: np.unique(np.sort(np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]], 1), axis=0); ES = eds(F[leg]); KS = {'Trousers': np.nonzero(pf == 'Trousers')[0], 'Vest': np.nonzero(pf == 'Vest')[0]}; EK = {k: eds(F[v]) for k, v in KS.items()}
    nl = {k: set() for k in KS}
    for n in ALL:
        X = sk(n); o = {k: {} for k in KS}; where = {k: {} for k in KS}
        for f, x in enumerate(X):
            TS = Tree(x, F[leg])
            for k, fk in KS.items():
                TK = Tree(x, F[fk]); a, b = x[ES[:, 0]], x[ES[:, 1]]; l = np.linalg.norm(b - a, axis=1); t, i, _ = TK.ray(a, un(b - a), .3); m = np.nonzero((i >= 0) & (t < l))[0]; out = np.maximum(((a[m] - x[F[fk[i[m]], 0]]) * TK.fn[i[m]]).sum(1), ((b[m] - x[F[fk[i[m]], 0]]) * TK.fn[i[m]]).sum(1)) * 1e3
                for z, d_ in zip(fk[i[m]], out): where[k].setdefault(int(z), []).append((f, round(float(d_), 1)))
                a, b = x[EK[k][:, 0]], x[EK[k][:, 1]]; l = np.linalg.norm(b - a, axis=1); t2, i2, _ = TS.ray(a, un(b - a), .3); m2 = np.nonzero((i2 >= 0) & (t2 < l))[0]
                if len(m) + len(m2): o[k][f] = len(m) + len(m2)
        print('20', n, {k: f'{len(v)} frames, worst {max(v.values(), default=0)} cuts ' + runs(v)[:int(os.environ.get("LEN", 170))] for k, v in o.items()}, flush=True)
        if os.environ.get('WHERE'): [print('     ', k, 'cloth face', z, 'rest', r.V[F[z]].mean(0).round(3).tolist(), 'frames', len({a for a, _ in v}), f'{min(a for a, _ in v)}-{max(a for a, _ in v)}', 'skin out mm', max(b for _, b in v)) for k in where for z, v in sorted(where[k].items(), key=lambda y: -len(y[1]))[:int(os.environ['WHERE'])]]
