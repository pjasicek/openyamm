"""Closes the right hand round the dagger's grip without touching the shared file: small turns of the finger joints (curl and sideways) and a small move and
tilt of the grip in the hand, so that pads and palm touch, skin goes at most about a millimetre into the grip, the fingers lie side by side and the thumb lies over the first two.
Reads work/rig.npz, writes work/grip_close.json: 'turn' (joint: rotation vector in the rest pose, cumulative along the finger, used by clips.py follow()) and
'centre' and 'axis' (the grip in the rest pose, used by rig_mesh.py instead of grip.json's). Run after rig_mesh.py; it always starts from grip.json."""
import json, sys
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); nm = [str(x) for x in g['names']]; pn = [str(x) for x in g['parts']]; V, F, W, part = g['v'], g['f'], g['w'], g['part']; pos, BR = g['pos'], g['R']; D, H = nm.index('Dagger'), nm.index('B_R_Hand')
out = P / 'work/grip_close.json'; GR = {k: np.array(v) for k, v in json.loads((P / 'work/grip.json').read_text()).items() if k != 'close'}; CJ_ = json.loads((P / 'work/grip.json').read_text())['close']; unit = lambda v: v / np.linalg.norm(v)
ax = unit(GR['axis']); fw = unit(GR['along'] - ax * (GR['along'] @ ax)); NZ = np.cross(ax, fw); ex = unit(fw * .87 + NZ * .5); RD = np.c_[ex, ax, np.cross(ex, ax)]; c0 = GR['centre']      # the grip before this step: y up the blade, z away from the palm's side
hf = F[part[F[:, 0]] == pn.index('Arm.R')]; m = 3; B = np.array([(i, j, m - i - j) for i in range(m + 1) for j in range(m + 1 - i)]) / m; S = np.einsum('mc,tcd->tmd', B, V[hf]).reshape(-1, 3); SW = np.einsum('mc,tcj->tmj', B, W[hf]).reshape(-1, W.shape[1])
FI0 = [[nm.index(f'B_R_Finger{f}{i or ""}') for i in range(3)] for f in range(5)]; pos, BR = pos.copy(), BR.copy(); CL = {FI0[f][i]: np.array(CJ_[f'finger{f + 1}-{i + 1}.R']) for f in range(5) for i in range(3)}; S0 = S; S = S * (1 - sum(SW[:, k] for k in CL))[:, None]      # first the fist of body.py
for f in range(5):
    q0 = pos[FI0[f]].copy()
    for i, k in enumerate(FI0[f]):
        if i: pos[k] = pos[FI0[f][i - 1]] + CL[FI0[f][i - 1]] @ (q0[i] - q0[i - 1])
        S = S + SW[:, [k]] * ((S0 - q0[i]) @ CL[k].T + pos[k]); BR[k] = CL[k] @ BR[k]
FI = [[nm.index(f'B_R_Finger{f}{i or ""}') for i in range(3)] for f in range(5)]; dom = SW.argmax(1); X0 = (S - c0) @ RD
prof = np.array([[-.052, .0092, .0082], [-.020, .0112, .0097], [.022, .0112, .0097], [.050, .0095, .0085]])
def sdf(X):                                                  # distance to the oval grip, metres
    a, b = np.interp(X[:, 1], prof[:, 0], prof[:, 1]), np.interp(X[:, 1], prof[:, 0], prof[:, 2]); k = np.hypot(X[:, 0] / a, X[:, 2] / b); return (k - 1) * np.hypot(X[:, 0], X[:, 2]) / np.maximum(k, 1e-6)
JP = lambda k: (pos[k] - c0) @ RD
hin = lambda k: RD.T @ BR[k][:, 1]
nrm = RD.T @ NZ; N = 3 * 4 + 8 + 5 + 3               # index..little: 3 curls and 1 sideways; thumb 5; the grip's move
END = {}
for f in range(5):
    k = FI[f][2]; q = X0[dom == k]; d = -RD.T @ BR[k][:, 0]; END[f] = JP(k) + d * ((q - JP(k)) @ d).max()
RAD = {f: [np.median(np.linalg.norm(np.cross(X0[dom == k] - JP(k), -RD.T @ BR[k][:, 0]), axis=1)) for k in FI[f]] for f in range(5)}
def rig(x):
    T = {H: (np.eye(3), np.zeros(3))}; pts = {}
    for f in range(5):
        q = x[4 * (f - 1):4 * f] if f else x[16:21]; A, t = T[H]
        for i, k in enumerate(FI[f]):
            v = hin(k) * q[i] + (nrm * q[3] if i == 0 else 0) + ((RD.T @ -BR[k][:, 0]) * q[4] if f == 0 and i == 0 else 0); r = Ro.from_rotvec(v).as_matrix(); c = JP(k); t = A @ (c - r @ c) + t; A = A @ r; T[k] = (A, t)
        pts[f] = [T[k][0] @ JP(k) + T[k][1] for k in FI[f]] + [T[FI[f][2]][0] @ END[f] + T[FI[f][2]][1]]
    return T, pts
def pose(T): 
    Y = SW[:, [H]] * X0; rest = 1 - SW[:, H]
    for f in range(5):
        for k in FI[f]: Y = Y + SW[:, [k]] * (X0 @ T[k][0].T + T[k][1]); rest = rest - SW[:, k]
    return Y + rest[:, None] * X0
def balls(p, r): return np.array([a + (b - a) * u for a, b in zip(p[:-1], p[1:]) for u in (0, .33, .67)] + [p[-1] + unit(p[-2] - p[-1]) * r[2]]), np.array([x for x in r for _ in range(3)] + [r[2] * .9])
G = [(dom == k) for f in range(5) for k in FI[f]]; fn = np.cross(V[hf[:, 1]] - V[hf[:, 0]], V[hf[:, 2]] - V[hf[:, 0]]) @ RD; fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-12; SN = np.repeat(fn, len(B), 0); VO = np.array([.5, 0, -.866]); LA = np.array([.866, 0, .5]); THUMB = np.isin(dom, FI[0]); PALM = (dom == H) & (SN @ VO > .35) & (np.abs(X0[:, 1]) < .045); a_, b_ = JP(FI[0][0]), JP(FI[0][1]); u_ = np.clip((X0 - a_) @ (b_ - a_) / ((b_ - a_) @ (b_ - a_)), 0, 1.3); PALM &= np.linalg.norm(X0 - a_ - u_[:, None] * (b_ - a_), axis=1) > .024; print('palm samples', PALM.sum())      # without the ball of the thumb; the palm's own side only: the grip begins half inside the hand
CLOSE = np.linalg.norm(X0[:, [0, 2]], axis=1) < .05
def into(Y):                                                 # how far the palm's skin stands in the grip, signed along the palm's direction
    q = Y[PALM]; u = q @ LA; return np.where(np.abs(u) <   .0101, q @ VO + np.sqrt(np.maximum(.0103 ** 2 - u * u, 0)), -.01)
def grip(Y, x): return (Y - np.array([x[21], 0, x[22]])) @ Ro.from_rotvec([x[23], 0, x[24]]).as_matrix()
def res(x, z0=None):                                                  # first stage: the four fingers and the grip, the thumb is left out
    T, pts = rig(x[:21]); Y = grip(pose(T), x); d = sdf(Y); inn = (Y[:, 1] > -.050) & (Y[:, 1] < .050) & (dom != H) & (~THUMB | (z0 is not None)); o = [np.sqrt(np.maximum(-d[inn & CLOSE] - .0003, 0) ** 2 + 0) * 260]; o[0] = np.r_[o[0], np.zeros(int((~(inn & CLOSE)).sum()))]
    for f in range(1, 5):
        for i in (1, 2): q = d[G[3 * f + i]]; o.append([190 * (np.sort(q)[:3].mean() + .0002)])      # pads of the last two joints
        o.append([150 * (np.sort(d[G[3 * f]])[:4].mean() - .0004)])
    pp = into(Y); o += [420 * np.maximum(pp - .0005, 0), [90 * min(np.sort(pp)[-25:].mean() + .0003, 0)]]; b = {f: balls(pts[f], RAD[f]) for f in range(5)}
    for a in range(1, 4):                                    # side by side: neither through each other nor apart
        for i in (4, 6, 7, 9): dd = np.linalg.norm(b[a][0][i] - b[a + 1][0], axis=1) - b[a][1][i] - b[a + 1][1]; o.append([160 * min(dd.min() + .0010, 0) + 110 * max(dd.min() - .0002, 0)])
    q = x[:21].copy(); q[16:21] = 0 if z0 is None else (q[16:21] - z0) * 6; o.append(q * np.r_[np.tile([.12, .10, .10, .14 if LEAN[0] is None else .9], 4), .15, .15, .15, .15, .25]); o.append([1.5 * (q[2 + 4 * f] - .6 * q[1 + 4 * f]) * .1 for f in range(4)]); o.append(np.maximum(-np.r_[x[1:16:4], x[2:16:4]] - .35, 0) * 2); o.append(x[21:23] * 15); o.append(x[23:25] * 9 if LEAN[0] is None else np.array([(lean(x)[0] - LEAN[0]) * .8, (lean(x)[1] - LEAN[1]) * .08])); return np.concatenate([np.ravel(v) for v in o])
FWD = RD.T @ unit(GR['along']); PNR = RD.T @ unit(GR['palm']); LEAN = [None]
def lean(x): b = Ro.from_rotvec([x[23], 0, x[24]]).as_matrix()[:, 1]; return np.degrees(np.arcsin(b @ FWD)), np.degrees(np.arcsin(b @ PNR))      # how far the blade leans to the fingers, and out of the palm's plane
PW = [0]; SLIDE = .012                                       # the guard stands clear of the first finger
def res2(z, x):                                              # second stage: the thumb comes down on the outside of the first two fingers
    x = x.copy(); x[16:21] = z; T, pts = rig(x[:21]); Y = grip(pose(T), x); pp = into(Y); Y = Y[THUMB]; d = sdf(Y); i_ = (Y[:, 1] > -.050) & (Y[:, 1] < .050); o = [np.where(i_, np.maximum(-d - .0003, 0), 0) * 260, PW[0] * np.maximum(pp - .0008, 0)]; b = {f: balls(pts[f], RAD[f]) for f in range(3)}; tb, tr = b[0]
    for i in range(2, len(tb)):
        dd = min((np.linalg.norm(tb[i] - b[a][0], axis=1) - tr[i] - b[a][1]).min() for a in (1, 2)); o.append([200 * min(dd + .0010, 0) + (90 * max(dd, 0) if i > 6 else 0)])
    aim = b[1][0][8] * .4 + b[2][0][8] * .6; o.append((pts[0][3] - aim) @ np.c_[LA, [0, 1, 0]] * [15, 25]); o.append(150 * np.minimum([(pts[0][j] - (b[1][0][8] + b[2][0][8]) / 2) @ VO - .009 for j in (2, 3)], 0)); o.append(z * [.12, .12, .12, .2, .3]); return np.concatenate([np.ravel(v) for v in o])
def show(x, tag):
    T, pts = rig(x[:21]); Y = grip(pose(T), x); d = sdf(Y); inn = (Y[:, 1] > -.050) & (Y[:, 1] < .045) & (dom != H); pp = np.sort(into(Y))[::-1]; b = {f: balls(pts[f], RAD[f]) for f in range(5)}
    print(tag, 'palm in the grip mm', (1000 * pp[[0, 5, 15]]).round(1).tolist(), 'fingers deepest mm', round(-1000 * d[inn].min(), 1), '; nearest skin mm:', {f: [round(float(1000 * np.sort(d[G[3 * f + i]])[:3].mean()), 1) for i in range(3)] for f in range(5)}, '; between fingers mm', [round(1000 * min((np.linalg.norm(p - b[a + 1][0], axis=1) - r - b[a + 1][1]).min() for p, r in zip(b[a][0][4:], b[a][1][4:])), 1) for a in (1, 2, 3)], 'thumb to the first two', round(1000 * min((np.linalg.norm(p - b[a][0], axis=1) - r - b[a][1]).min() for a in (1, 2) for p, r in zip(b[0][0][6:], b[0][1][6:])), 1)); return T
x0 = np.zeros(25); show(x0, 'before:'); hi = np.r_[np.tile([.7, .7, .7, .36], 4), .8, .7, .7, .5, .5, .030, .030, .3, .3]; best = None
ST = np.radians([[-14, -24, -9, -16], [-8, -23, 5, -10], [-8, -32, 0, -8], [-20, -34, -10, 14]])
for sh in ((.018, -.016, .03, .0), (.008, -.008, 0, 0)):
    x0[:] = 0; x0[21:25] = sh; x0[:16] = np.ravel(ST) * (sh[0] > .01); s = least_squares(res, x0, bounds=(-hi, hi), x_scale=np.r_[np.full(21, .1), .002, .002, .05, .05], max_nfev=35); print('start', sh, 'cost', round(s.cost, 3), flush=True); best = s if best is None or s.cost < best.cost else best
h2 = np.array([.9, .8, .8, .7, .6])
def thumb(x, starts):
    b = None
    for st_ in starts:
        z = least_squares(res2, np.clip(st_, -h2 * .98, h2 * .98), bounds=(-h2, h2), args=(x,), max_nfev=25); b = z if b is None or z.cost < b.cost else b
    print('thumb cost', round(b.cost, 3), flush=True); return b.x
best.x[16:21] = thumb(best.x, [(a_, 0, 0, c_, e_) for a_ in (-.6, 0, .5) for c_ in (-.5, .3) for e_ in (-.4, .4)]); show(best.x, 'thumb down:')
for w_ in (40, 60):                                          # then all together: grip and fingers make room for the thumb's skin, the thumb follows
    z0 = best.x[16:21].copy(); best = least_squares(res, np.clip(best.x, -hi * .98, hi * .98), bounds=(-hi, hi), x_scale=np.r_[np.full(21, .1), .002, .002, .05, .05], args=(z0,), max_nfev=25); PW[0] = w_; best.x[16:21] = thumb(best.x, [best.x[16:21]]); show(best.x, 'round:')
# a thrusting hold: from the closed fist the grip is turned step by step until the blade comes near the line of the forearm; the fingers follow
GOAL = float(json.loads((P / 'scripts/shape.json').read_text()).get('grip_lean', 0)); L0 = lean(best.x); print('lean', np.round(L0, 1), 'goal', GOAL); b2 = np.r_[np.tile([1.1, .9, .9, .5], 4), .9, .8, .8, .7, .6, .040, .040, .7, .7]
for L_ in np.linspace(L0[0], GOAL, max(2, int((GOAL - L0[0]) / 2.5) + 1))[1:] if GOAL > L0[0] else ():
    LEAN[:] = [L_, L0[1]]; z0 = best.x[16:21].copy(); best = least_squares(res, np.clip(best.x, -b2 * .98, b2 * .98), bounds=(-b2, b2), x_scale=np.r_[np.full(21, .1), .002, .002, .05, .05], args=(z0,), max_nfev=18); best.x[16:21] = thumb(best.x, [best.x[16:21]]); show(best.x, f'lean {lean(best.x)[0]:.1f} out {lean(best.x)[1]:.1f} cost {best.cost:.2f}:')
x = best.x; T = show(x, 'after:'); print('turns (deg) index..little curl x3, side:', np.degrees(x[:16]).round().astype(int).reshape(4, 4).tolist(), 'thumb', np.degrees(x[16:21]).round().astype(int).tolist(), 'grip moves mm', (1000 * x[21:23]).round(1), 'tilts deg', np.degrees(x[23:]).round(1))
json.dump({'turn': {nm[k]: Ro.from_matrix(RD @ T[k][0] @ RD.T @ CL[k]).as_rotvec().tolist() for f in range(5) for k in FI[f]}, 'centre': (c0 + RD @ [x[21], SLIDE, x[22]]).tolist(), 'axis': (RD @ Ro.from_rotvec([x[23], 0, x[24]]).as_matrix()[:, 1]).tolist()}, open(out, 'w'))
