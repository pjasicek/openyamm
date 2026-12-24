"""Step 2b: closes the relaxed right hand round the dagger's grip: finger curls and a small move and tilt of the grip, so that pads and palm touch and skin goes at most about a millimetre into the
grip. The left hand is the mirror image. Reads work/rig0.npz, writes work/grip_close.json: 'turn' (joint: rotation vector in the rest pose, cumulative along the finger) and each dagger's 'centre' and 'axes'.
Run after rig_mesh.py, then rig_mesh.py once more. Run with claude_shared/gltf_venv."""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig0.npz'); nm = [str(x) for x in g['names']]; pn = [str(x) for x in g['parts']]; V, F, W, part = g['v'], g['f'], g['w'], g['part']; pos, BR = g['pos'], g['R']; H = nm.index('Bip01 R Hand'); unit = lambda v: v / np.linalg.norm(v)
FN = ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky'); FI = [[nm.index(f'Bip01 R {f}{i}') for i in (1, 2, 3)] for f in FN]; fw = -BR[H][:, 0]; ax = BR[H][:, 1]; NZ = np.cross(ax, fw); kn = pos[[FI[f][0] for f in (1, 2, 3, 4)]].mean(0); print('knuckles', kn.round(3), 'palm side', NZ.round(2))
c0 = kn - fw * .013 + NZ * .0255; ex = unit(fw * .87 + NZ * .5); RD = np.c_[ex, ax, np.cross(ex, ax)]      # grip frame: y up the blade
hf = F[part[F[:, 0]] == pn.index('Hand.R')]; m = 3; B = np.array([(i, j, m - i - j) for i in range(m + 1) for j in range(m + 1 - i)]) / m; S = np.einsum('mc,tcd->tmd', B, V[hf]).reshape(-1, 3); SW = np.einsum('mc,tcj->tmj', B, W[hf]).reshape(-1, W.shape[1]); dom = SW.argmax(1); X0 = (S - c0) @ RD
RA, RB = .0130, .0118                                      # half axes of the oval grip: towards the knuckles, and across
def sdf(X): k = np.hypot(X[:, 0] / RA, X[:, 2] / RB); return (k - 1) * np.hypot(X[:, 0], X[:, 2]) / np.maximum(k, 1e-6)
JP = lambda k: (pos[k] - c0) @ RD
hin = lambda k: RD.T @ BR[k][:, 1]
nrm = RD.T @ NZ; END = {}
for f in range(5): k = FI[f][2]; q = X0[dom == k]; d = -RD.T @ BR[k][:, 0]; END[f] = JP(k) + d * ((q - JP(k)) @ d).max()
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
sgn = -1.0 if (np.cross(hin(FI[2][0]) * 1.0, RD.T @ fw) @ nrm) < 0 else 1.0; print('closing sense', sgn)      # does +hinge turn the finger to the palm?
bend = lambda f, i: np.degrees(np.arccos(np.clip((-BR[FI[f][i]][:, 0]) @ (fw if i == 0 else -BR[FI[f][i - 1]][:, 0]), -1, 1))); have = np.array([[bend(f, i) for i in range(3)] for f in range(1, 5)]); print('bends in the relaxed hand', have.round().tolist())
WANT = np.array([[62, 88, 45], [68, 90, 48], [72, 90, 48], [76, 86, 48]]); S0 = np.zeros((4, 4)); S0[:, :3] = np.radians(WANT - have) * sgn; X_ = np.zeros(25); X_[:16] = S0.ravel(); PRE = X_.copy()
G = [(dom == k) for f in range(5) for k in FI[f]]; THUMB = np.isin(dom, FI[0]); fn = np.cross(V[hf[:, 1]] - V[hf[:, 0]], V[hf[:, 2]] - V[hf[:, 0]]) @ RD; fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-12; SN = np.repeat(fn, len(B), 0); VO = np.array([.5, 0, -.866]); VO = VO if VO @ nrm > 0 else -VO; LA = np.array([.866, 0, .5]); LA = LA - VO * (LA @ VO); LA /= np.linalg.norm(LA)
a_, b_ = JP(FI[0][0]), JP(FI[0][1]); u_ = np.clip((X0 - a_) @ (b_ - a_) / ((b_ - a_) @ (b_ - a_)), 0, 1.3); PALM = (dom == H) & (SN @ VO > .35) & (np.abs(X0[:, 1]) < .045) & (np.linalg.norm(X0 - a_ - u_[:, None] * (b_ - a_), axis=1) > .024); print('palm samples', PALM.sum())
CLOSE = np.linalg.norm(X0[:, [0, 2]], axis=1) < .3
def into(Y): q = Y[PALM]; u = q @ LA; return np.where(np.abs(u) < .0119, q @ VO + np.sqrt(np.maximum(.0121 ** 2 - u * u, 0)), -.01)
def grip(Y, x): return (Y - np.array([x[21], 0, x[22]])) @ Ro.from_rotvec([x[23], 0, x[24]]).as_matrix()
def res(x, z0=None):
    T, pts = rig(x[:21]); Y = grip(pose(T), x); d = sdf(Y); inn = (Y[:, 1] > -.050) & (Y[:, 1] < .050) & (dom != H) & (~THUMB | (z0 is not None)); o = [np.where(inn, np.maximum(-d - .0003, 0), 0) * 260]
    for f in range(1, 5):
        for i in (1, 2): o.append([190 * (np.sort(d[G[3 * f + i]])[:3].mean() + .0002)])
        o.append([40 * (np.sort(d[G[3 * f]])[:3].mean() - .0010)])
    pp = into(Y); o += [260 * np.maximum(pp - .0006, 0), [60 * min(np.sort(pp)[-8:].mean() + .0003, 0)]]; b = {f: balls(pts[f], RAD[f]) for f in range(5)}
    for a in range(1, 4):
        for i in (4, 6, 7, 9): dd = np.linalg.norm(b[a][0][i] - b[a + 1][0], axis=1) - b[a][1][i] - b[a + 1][1]; o.append([160 * min(dd.min() + .0010, 0) + 240 * max(dd.min() - .0002, 0)])
    q = x[:21] - PRE[:21]; q[16:21] = 0 if z0 is None else (x[16:21] - z0) * 6; o.append(q * np.r_[np.tile([.12, .10, .10, .3], 4), .15, .15, .15, .15, .25]); o.append(x[21:23] * 15); o.append(x[23:25] * 3); return np.concatenate([np.ravel(v) for v in o])
PW = [0]
def res2(z, x):
    x = x.copy(); x[16:21] = z; T, pts = rig(x[:21]); Y = grip(pose(T), x); pp = into(Y); Y = Y[THUMB]; d = sdf(Y); i_ = (Y[:, 1] > -.050) & (Y[:, 1] < .050); o = [np.where(i_, np.maximum(-d - .0003, 0), 0) * 260, PW[0] * np.maximum(pp - .0008, 0)]; b = {f: balls(pts[f], RAD[f]) for f in range(3)}; tb, tr = b[0]
    for i in range(2, len(tb)): dd = min((np.linalg.norm(tb[i] - b[a][0], axis=1) - tr[i] - b[a][1]).min() for a in (1, 2)); o.append([200 * min(dd + .0010, 0) + (90 * max(dd, 0) if i > 6 else 0)])
    aim = b[1][0][8] * .4 + b[2][0][8] * .6; o.append((pts[0][3] - aim) @ np.c_[LA, [0, 1, 0]] * [15, 25]); o.append(150 * np.minimum([(pts[0][j] - (b[1][0][8] + b[2][0][8]) / 2) @ VO - .009 for j in (2, 3)], 0)); o.append(z * [.12, .12, .12, .2, .3]); return np.concatenate([np.ravel(v) for v in o])
def show(x, tag):
    T, pts = rig(x[:21]); Y = grip(pose(T), x); d = sdf(Y); inn = (Y[:, 1] > -.050) & (Y[:, 1] < .045) & (dom != H); pp = np.sort(into(Y))[::-1]; b = {f: balls(pts[f], RAD[f]) for f in range(5)}
    print(tag, 'palm in the grip mm', (1000 * pp[[0, 5, 15]]).round(1).tolist(), 'fingers deepest mm', round(-1000 * d[inn].min(), 1), '; nearest skin mm:', {f: [round(float(1000 * np.sort(d[G[3 * f + i]])[:3].mean()), 1) for i in range(3)] for f in range(5)}, '; between fingers mm', [round(1000 * min((np.linalg.norm(p - b[a + 1][0], axis=1) - r - b[a + 1][1]).min() for p, r in zip(b[a][0][4:], b[a][1][4:])), 1) for a in (1, 2, 3)], 'thumb to the first two', round(1000 * min((np.linalg.norm(p - b[a][0], axis=1) - r - b[a][1]).min() for a in (1, 2) for p, r in zip(b[0][0][6:], b[0][1][6:])), 1), flush=True); return T
show(X_, 'start:'); W_ = np.r_[.6, .6, .6, .16, np.tile([.6, .6, .6, .62], 3), 1.2, 1.2, 1.2, .9, .9, .022, .022, .25, .25]; lo, hi = PRE - W_, PRE + W_; xs = np.r_[np.full(21, .1), .002, .002, .05, .05]; 
def fit(x, *a): return least_squares(res, np.clip(x, lo + 1e-3, hi - 1e-3), bounds=(lo, hi), x_scale=xs, args=a, max_nfev=70)
rng = np.random.default_rng(4); ST = [np.r_[PRE[:16] + (rng.normal(0, .16, 16) if q else 0) * np.tile([1, 1, 1, .6], 4), np.zeros(5), rng.uniform(-.008, .008, 2) * (q > 0), rng.normal(0, .08, 2) * (q > 0)] for q in range(24)]
from multiprocessing import get_context
with get_context('fork').Pool(6) as po: L = po.map(fit, ST)
print('costs', sorted(round(s.cost, 2) for s in L)); best = min(L, key=lambda s: s.cost)
x = best.x; h2 = W_[16:21]
def thumb(x, starts):
    b = None
    for q in starts: z = least_squares(res2, np.clip(q, -h2 * .98, h2 * .98), bounds=(-h2, h2), args=(x,), max_nfev=30); b = z if b is None or z.cost < b.cost else b
    print('thumb cost', round(b.cost, 3), flush=True); return b.x
x[16:21] = thumb(x, [(a, e, 0, c, d_) for a in (-.7, 0, .7) for c in (-.6, .6) for d_ in (-.5, .5) for e in (-.5, .5)]); show(x, 'thumb down:')
for w_ in (40, 60): z0 = x[16:21].copy(); x = fit(x, z0).x; PW[0] = w_; x[16:21] = thumb(x, [x[16:21]]); show(x, 'round:')
T = show(x, 'after:'); print('turns (deg) index..little curl x3, side:', np.degrees(x[:16]).round().astype(int).reshape(4, 4).tolist(), 'thumb', np.degrees(x[16:21]).round().astype(int).tolist(), 'grip moves mm', (1000 * x[21:23]).round(1), 'tilts deg', np.degrees(x[23:]).round(1))
turn = {nm[k]: Ro.from_matrix(RD @ T[k][0] @ RD.T).as_rotvec() for f in range(5) for k in FI[f]}; M = np.array([-1, 1, 1.]); turn.update({k.replace(' R ', ' L '): v * [1, -1, -1] for k, v in list(turn.items())}); c = c0 + RD @ [x[21], .009, x[22]]; A = RD @ Ro.from_rotvec([x[23], 0, x[24]]).as_matrix(); a, e = A[:, 1], A[:, 0]
axes = lambda a, e: np.c_[a, e, np.cross(a, e)]            # dagger frame: x the blade, y towards the knuckles
json.dump({'turn': {k: list(v) for k, v in turn.items()}, 'Ybasesword': {'centre': c.tolist(), 'axes': axes(a, e).tolist()}, 'Ybasedagger': {'centre': (c * M).tolist(), 'axes': axes(a * M, e * M).tolist()}}, open(P / 'work/grip_close.json', 'w'))
