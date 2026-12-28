"""Repairs after panel 1, shape of the body in the bind pose (K12, K13, K14, K16, K11): points move, UVs and triangles stay. Reads work/panel1_state, writes V1 to work/shape_body.npz (v: all points). seat.py goes on with the mantle.
Temples and crown 13 % broader, ears stay; arm bands and ankle bands thicker outside (inner rim stays on the limb), forearms a little fuller, seat fuller behind; teeth uneven and chipped; hair strands of different length with thin tips, two of those before the ears thinner."""
import numpy as np
from pathlib import Path
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
from geo import Tree, ss, un, P
g = np.load(P / 'work/panel1_state/rig.npz'); V = g['v'].astype(float); F = g['f']; NM = [str(x) for x in g['names']]; pos = g['pos']; PT = np.array([str(x) for x in g['parts']])[g['part']]; B = np.array([x.split('.')[0] for x in PT]); X = V.copy(); jx = lambda n: pos[NM.index(n)]
key = np.unique(np.round(V / 2e-5).astype(int), axis=0, return_inverse=True)[1].ravel()
def comps(p): f = key[F[B[F[:, 0]] == p]]; n = key.max() + 1; e = np.vstack([f[:, [0, 1]], f[:, [1, 2]]]); c = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), False)[1]; k = np.flatnonzero(B == p); l = c[key[k]]; return [k[l == x] for x in np.unique(l)]
# ---- head: temples and crown
h = np.isin(B, ('Head', 'Hair')); z, x = V[:, 2], np.abs(V[:, 0]); k = .135 * ss(1.885, 1.955, z) * (1 - ss(.104, .128, x) * (1 - ss(1.955, 1.975, z)) * (B != 'Hair')); X[h, 0] = (V[:, 0] * (1 + k))[h]
# ---- bands and forearms
T = Tree(V, F[B[F[:, 0]] == 'Skin'])
for s, sg in (('L', 1), ('R', -1)):
    for part, a, b, kx, ky in (('Armlet', f'B_{s}_UpperArm', f'B_{s}_Forearm', 1.17, 1.10), ('AnkleRing', f'B_{s}_Calf', f'B_{s}_Foot', 1.20, 1.0)):
        m = np.flatnonzero((B == part) & (V[:, 0] * sg > 0)); ax = un(jx(b) - jx(a)); c = jx(a) + ((V[m] - jx(a)) @ ax)[:, None] * ax; r = V[m] - c; c = c + r.mean(0) - ax * (r.mean(0) @ ax); r = V[m] - c; d = T.near(V[m], .1)[0]; w = ss(.002, .008, d)[:, None]; fr = np.array([0, 1., 0]); fr = un(fr - ax * (fr @ ax)); la = np.cross(ax, fr); a_, b_ = r @ fr, r @ la      # fr: depth, la: width seen from the front
        X[m] = V[m] + w * (np.outer(a_ * (ky - 1), fr) + np.outer(b_ * (kx - 1), la)); print(part, s, 'width', round(float(np.ptp(b_)), 4), '->', round(float(np.ptp((X[m] - c) @ la)), 4), 'depth', round(float(np.ptp(a_)), 4), '->', round(float(np.ptp((X[m] - c) @ fr)), 4))
    a, b = jx(f'B_{s}_Forearm'), jx(f'B_{s}_Hand'); ax = b - a; L = np.linalg.norm(ax); ax = ax / L; m = np.flatnonzero((B == 'Skin') & (V[:, 0] * sg > .3)); t = ((V[m] - a) @ ax) / L; r = V[m] - a - np.outer(t * L, ax); X[m] = V[m] + r * (.075 * ss(.02, .22, t) * (1 - ss(.86, 1.02, t)))[:, None]
# ---- seat
y = V[:, 1]; prof = ss(.80, 1.04, z) * (1 - ss(1.12, 1.215, z)); m = (B == 'Skin') & (np.abs(V[:, 0]) < .26) & (z < 1.25) & (z > .7); X[m, 1] += (.026 * prof * ss(-.03, .07, y))[m]; m = B == 'LoinB'; X[m, 1] += (.026 * (1 - ss(1.12, 1.205, z)) * (.55 + .45 * ss(.70, 1.0, z)))[m]
# ---- teeth
R = np.random.default_rng(8)
for c in comps('Teeth'):
    v = V[c]; up = v[:, 2].mean() < 1.80; o = v.mean(0); q = v - o; H = np.ptp(v[:, 2]); t = (q[:, 2] / H + .5) if up else (.5 - q[:, 2] / H)      # t: 0 root, 1 tip
    q[:, 0] *= R.uniform(.82, 1.12) * (1 - R.uniform(.12, .42) * ss(.35, 1, t)); q[:, 1] *= 1 - .25 * ss(.5, 1, t); lng = R.uniform(-.34, .12) * H * ss(.3, 1, t) * (1 if up else -1); q[:, 2] += lng; chip = R.choice([-1, 1]) * R.uniform(.10, .38) * H; q[:, 2] += (-1 if up else 1) * chip * np.clip(q[:, 0] / .0045, -1, 1) * ss(.6, 1, t) * (np.clip(q[:, 0] * np.sign(chip), 0, 1) > 0); q[:, 0] += np.tan(np.radians(R.uniform(-11, 11))) * (t - .1) * H; X[c] = o + q
# ---- hair: every strand thinner to the tip, other lengths; those in front of the ears (y < -.08) half as wide
for i, c in enumerate(comps('Hair')):
    v = X[c]; zt, zb = v[:, 2].max(), v[:, 2].min(); t = (zt - v[:, 2]) / (zt - zb); front = v[:, 1].mean() < -.08; order = np.argsort(t); cl = np.stack([np.interp(t, t[order], np.convolve(np.pad(v[order, a], 2, 'edge'), np.ones(5) / 5, 'valid')) for a in range(3)], 1)
    wd = (.45 if front else (.44, .58, .50)[i % 3]) * (1 - .80 * ss(.35, 1, t)); rd = cl * [1, 1, 0] + [0, .045, 0]; rd /= np.maximum(np.linalg.norm(rd, axis=1), 1e-6)[:, None]; dv = v - cl; dr = (dv * rd).sum(1)[:, None]; X[c] = cl + (dv - dr * rd) * wd[:, None] + rd * dr * (1 - .5 * ss(.6, 1, t))[:, None]; cut = R.uniform(0, .20) + (.12 if front else 0); bt = t > .45; X[c, 2] = np.where(bt, X[c, 2] + (t - .45) * cut * (zt - zb) / .55 * 1., X[c, 2]); print('strand', i, 'front' if front else 'back', 'length', round(zt - zb, 3), 'shorter by', round(cut * (zt - zb), 3))
# ---- after panel 2 (Y2): the middle lock at the back runs in one smooth line and ends higher; of the two before each ear the front one bends softly to the ear, the other is shorter, both narrower
for i, c in enumerate(comps('Hair')):
    if i not in (0, 1, 4, 8, 9): continue
    v = X[c]; zt, zb = v[:, 2].max(), v[:, 2].min(); t = (zt - v[:, 2]) / (zt - zb); cx, cy = (np.poly1d(np.polyfit(t, v[:, k], 3)) for k in (0, 1)); k_ = .8 if i == 4 else .7; X[c, 0] = cx(t) + (v[:, 0] - cx(t)) * k_; X[c, 1] = cy(t) + (v[:, 1] - cy(t)) * (1 if i == 4 else k_); sh = {4: .16, 0: .26, 9: .10}.get(i, 0.); X[c, 2] += np.maximum(t - .4, 0) / .6 * sh * (zt - zb)
    if i == 4: X[c, 0] = cx(t).mean() + (cx(t) - cx(t).mean()) * .5 + .005 * np.sin(2.6 * t) + (X[c, 0] - cx(t))
    if i in (1, 8): X[c, 1] += .024 * ss(.30, 1, t) ** 1.3
    print('strand', i, 'tip now', X[c][:, 2].min().round(3))
from geo import Tree      # strands lie on the skull, their edges 3.7 mm over it (between the points the straight edge dips 2 to 3 mm), the root in it
Fh = F[B[F[:, 0]] == 'Head']; T_ = Tree(X, Fh)
for i, c in enumerate(comps('Hair')):
    for it in range(4): d_ = T_.signed(X[c], .02); rd = X[c] * [1, 1, 0] + [0, .045, 0]; rd /= np.linalg.norm(rd, axis=1)[:, None]; near = np.abs(X[c][:, None] - X[c][None]); near = np.exp(-(near ** 2).sum(2) / .012 ** 2); tl = (X[c][:, 2].max() - X[c][:, 2]) / np.ptp(X[c][:, 2]); lift = np.clip(.0005 + .0032 * ss(.03, .15, tl) - d_, 0, .008) * (np.abs(d_) < .015); X[c] += rd * (near * lift[None]).max(1)[:, None]
    print('strand', i, 'lowest over the skull mm', round(float(T_.signed(X[c], .02).min() * 1e3), 1))
np.savez(P / 'work/shape_body.npz', v=X); print('moved', int((np.abs(X - V).max(1) > 1e-5).sum()), 'most mm', round(float(np.linalg.norm(X - V, axis=1).max() * 1e3), 1))
