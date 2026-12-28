"""pass2.py: repairs on the finished mesh for the second review. Moves vertices and changes weights only; triangles, UVs and paint stay.
Reads work/f/M440_c2.npz (the model of STOP C2), writes work/c/M440.npz."""
import sys, os
from posed import *; from weld import weld
OUT = sys.argv[1] if len(sys.argv) > 1 else str(P / 'work/c/M440.npz')
d = dict(np.load(P / 'work/f/M440_c2.npz', allow_pickle=True)); part = d['parts'].astype(str); V = d['vb'].astype(float).copy(); V0 = V.copy(); F = d['f']; N = len(V); BP = fit.BINDP * 1000; b = lambda n: BP[J.index(n)]
W = np.zeros((N, len(J)));
for k in range(4): np.add.at(W, (np.arange(N), d['j'][:, k]), d['w'][:, k])
inv, n, Adj, Lap = weld(V, F); first = np.zeros(n, int); first[inv[::-1]] = np.arange(N)[::-1]
def rays(org, dr, tri):
    """nearest and farthest hit of each ray with the triangles"""
    a, e1, e2 = tri[:, 0], tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]; lo, hi = np.full(len(org), np.inf), np.full(len(org), -np.inf)
    for k in range(len(org)):
        pv = np.cross(dr[k], e2); det = (e1 * pv).sum(1); det = np.where(abs(det) < 1e-9, 1e-9, det); tv = org[k] - a; u = (tv * pv).sum(1) / det; qv = np.cross(tv, e1); v = (qv @ dr[k]) / det; t = (e2 * qv).sum(1) / det; ok = (u >= -.02) & (v >= -.02) & (u + v <= 1.02) & (t > 0)
        if ok.any(): lo[k], hi[k] = t[ok].min(), t[ok].max()
    return lo, hi
def around(p, a, c): u = (c - a) / np.linalg.norm(c - a); h = (p - a) @ u; o = a + h[:, None] * u; r = p - o; R = np.linalg.norm(r, axis=1); return o, r / np.maximum(R, 1e-6)[:, None], R, h
def under(plate, what, a, c, side, gap):
    """what lies outside the plate, or nearer than gap to its inner face, goes under it"""
    s = np.sign(V[:, 0]) == side; tri = V[F[(part[F[:, 0]] == plate) & s[F[:, 0]]]]; k = np.where(np.isin(part, what) & s)[0]; o, u, R, h = around(V[k], a, c); lo, hi = rays(o, u, tri); m = np.isfinite(lo) & (R > lo - gap)
    V[k[m]] = o[m] + u[m] * (lo[m] - gap)[:, None]; print(f'{plate} {side:+d}: {m.sum()} points of {what} go under, at most {(R[m] - lo[m] + gap).max() if m.any() else 0:.1f} mm')
tw, fo, up = (J.index('B_R_' + q) for q in ('ForearmTwist', 'Forearm', 'UpperArm'))
# 3. the right wrist guard: rigid on one joint, its wrap and the skin below it on the same
R_ = V[:, 0] < 0; cuff = (part == 'Cuff') & R_; stud = (part == 'Plate stud') & R_ & (V[:, 1] > 700)
W[cuff | stud] = 0; W[cuff | stud, tw] = 1
h = (V - b('B_R_Forearm')) @ ((b('B_R_Hand') - b('B_R_Forearm')) / np.linalg.norm(b('B_R_Hand') - b('B_R_Forearm')))          # mm along the forearm from the elbow
arm = np.isin(part, ['ArmR', 'Wrap', 'Wrap cord']) & R_ & (h > 15); g = np.clip((h - 15) / 90, 0, 1); g = g * g * (3 - 2 * g); give = np.where(arm, W[:, fo] * g, 0); W[:, fo] -= give; W[:, tw] += give
for s, c in ((-1, 'R'), (1, 'L')):
    under('Cuff', ['Wrap', 'Arm' + c], b(f'B_{c}_Forearm'), b(f'B_{c}_Hand'), s, 3.); under('Cuff', ['Wrap cord'], b(f'B_{c}_Forearm'), b(f'B_{c}_Hand'), s, 2.); under('Greave', ['Shin cord', 'Shin pelt'], b(f'B_{c}_Calf'), b(f'B_{c}_Foot'), s, 2.)
# 4. the loincloth comes out below the belt and not through the buckle
x = abs(V[:, 0]); rag = part == 'Rag'; top = rag & (V[:, 1] > 895); row = rag & (V[:, 1] > 838) & (V[:, 1] < 872) & (x < 100); f = np.clip((100 - x) / 20, 0, 1); front = np.interp(x, [0, 43, 86, 100], [179, 175, 164.5, 160])
lay = np.array([V0[i, 2] > np.interp(x[i], [0, 50, 100], [199, 185, 162]) for i in range(N)]); z = front - np.where(lay, 5, 9.5); V[row, 2] = np.minimum(V[row, 2], (z * f + V[:, 2] * (1 - f))[row])
pe, sp1 = J.index('B_Pelvis'), J.index('B_Spine'); q = np.where(top, 1., np.where(row, .65 * f, 0)); W *= 1 - q[:, None]; W[:, pe] += .95 * q; W[:, sp1] += .05 * q
# 5. the heel of the club hand: a round ball instead of a point, with weights that change evenly over the wrist
G = V[first].copy(); pg = part[first]; ok = np.isin(pg, ['PalmR', 'ArmR']) & (G[:, 1] < 838); c0 = np.array([-588, 772, 14.]); m = np.where(ok, np.clip((95 - np.linalg.norm(G - c0, axis=1)) / 45, 0, 1), 0)[:, None]
for it in range(12): G += m * .55 * (Lap @ G - G); G -= m * .30 * (Lap @ G - G)                 # smoothing that keeps the size
V += (G - V[first])[inv]; Wg = np.zeros((n, len(J))); np.add.at(Wg, inv, W); Wg /= np.bincount(inv)[:, None]; m2 = np.where(ok & (G[:, 1] > 735) & (G[:, 0] > -690), 1., 0)[:, None]; W1 = Wg.copy()
for it in range(3): W1 = W1 * (1 - .5 * m2) + .5 * m2 * (Lap @ W1)
k = m2[inv, 0] > 0; W[k] = W1[inv[k]]
# 9. the tusks a little shorter
t = part == 'Tusk'; y0 = V[t][:, 1].min(); H = np.ptp(V[t][:, 1]); e = t & (V[:, 1] > y0 + .55 * H); V[e, 1] = y0 + .55 * H + (V[e, 1] - y0 - .55 * H) * .62
j = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, j, 1); w /= w.sum(1, keepdims=True)
# normals: the change of the smooth normal of the welded mesh turns the old one
def nor(P_): fn = np.cross(P_[F[:, 1]] - P_[F[:, 0]], P_[F[:, 2]] - P_[F[:, 0]]); o = np.zeros((N, 3)); [np.add.at(o, F[:, q], fn) for q in range(3)]; return o / np.maximum(np.linalg.norm(o, axis=1), 1e-9)[:, None]
from scipy.spatial.transform import Rotation as Rot
a, c = nor(V0), nor(V); ax = np.cross(a, c); s_ = np.linalg.norm(ax, axis=1); an = np.arctan2(s_, (a * c).sum(1)); moved = (an > .01); nn = d['n'].copy().astype(float); nn[moved] = Rot.from_rotvec(ax[moved] / s_[moved][:, None] * an[moved][:, None]).apply(nn[moved])
print('moved', (np.linalg.norm(V - V0, axis=1) > .05).sum(), 'points, normals turned', moved.sum()); d.update(vb=V.astype(d['vb'].dtype), n=nn.astype(d['n'].dtype), j=j.astype(d['j'].dtype), w=w.astype(d['w'].dtype)); np.savez(OUT + '.tmp.npz', **d); os.replace(OUT + '.tmp.npz', OUT)
