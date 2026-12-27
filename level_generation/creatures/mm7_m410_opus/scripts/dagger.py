"""The dagger: serrated blade, dark cross guard with bent ends, wrapped grip, small pommel. Its own frame: y up the blade, x towards the cutting edge, z the flat; origin in the middle of the grip.
Writes work/dagger.npz (v, f, m: 0 steel, 1 grip, 2 dark iron). Plain numpy."""
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; V, F, M = [], [], []
def add(v, f, m): k = len(V); V.extend(np.asarray(v, float).tolist()); F.extend([[k + i for i in q] for q in f]); M.extend([m] * len(f))
G0, G1 = -.052, .050; BL = .318                             # grip from G0 to G1, blade length over the guard
y0 = G1 + .012; n = 9; pts = []                              # outline of the cutting edge with teeth, the back is straight
ed = [(0, .0140)]
for i in range(n): a = i / n; w = .0142 - .0022 * a; t0, t1 = .035 + (BL * .74 - .035) * a, .035 + (BL * .74 - .035) * (i + 1) / n; ed += [(t0 + (t1 - t0) * .30, w - .0036), (t1, w + .0012 - .0022 / n)]
ed += [(BL * .86, .0095), (BL, 0)]; bk = lambda t: .0118 - .0030 * (t / BL) if t < BL * .80 else max(0, (.0118 - .0030 * .8) * (1 - (t - BL * .80) / (BL * .20)))
k = len(ed); T = np.array([q[0] for q in ed]); th = np.interp(T, [0, BL * .8, BL], [.0032, .0024, .0004]); R = []
for (t, e), h in zip(ed, th): R.append([(e, y0 + t, 0), (e * .15 - bk(t) * .1, y0 + t, h), (-bk(t), y0 + t, 0), (e * .15 - bk(t) * .1, y0 + t, -h)])
f = [(i * 4 + s, i * 4 + (s + 1) % 4, (i + 1) * 4 + (s + 1) % 4, (i + 1) * 4 + s) for i in range(k - 1) for s in range(4)]; tr = [t for q in f for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]; add([p for r in R for p in r], tr, 0)
def loft(rings, m, cap=True, close=True):
    S = len(rings[0]); f = [(i * S + s, i * S + (s + 1) % S, (i + 1) * S + (s + 1) % S, (i + 1) * S + s) for i in range(len(rings) - 1) for s in range(S)]; t = [x for q in f for x in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]
    if cap: a = (len(rings) - 1) * S; t += [(0, i + 1, i) for i in range(1, S - 1)] + [(a, a + i, a + i + 1) for i in range(1, S - 1)]
    add([p for r in rings for p in r], t, m)
# guard: a bar across, its ends bent towards the blade and split in small points
c = np.array([(-.058, G1 + .034), (-.050, G1 + .017), (-.030, G1 + .006), (0, G1 + .004), (.030, G1 + .006), (.050, G1 + .017), (.058, G1 + .034)]); w = [.0010, .0058, .0062, .0078, .0062, .0058, .0010]; h = [.0010, .0050, .0055, .0080, .0055, .0050, .0010]
d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; nr = np.c_[-d[:, 1], d[:, 0]]; loft([[(p[0] + q[0] * a, p[1] + q[1] * a, b) for a, b in ((ww, 0), (0, hh), (-ww, 0), (0, -hh))] for p, q, ww, hh in zip(c, nr, w, h)], 2)
a = np.linspace(0, 2 * np.pi, 7, endpoint=False); ring = lambda y, rx, rz: [(np.cos(t) * rx, y, np.sin(t) * rz) for t in a]
loft([ring(G0, .0088, .0088), ring(-.020, .0105, .0105), ring(.022, .0105, .0105), ring(G1 + .002, .0090, .0090)], 1, cap=False)
loft([ring(G0 - .020, .0050, .0050), ring(G0 - .013, .0130, .0115), ring(G0 - .004, .0125, .0110), ring(G0 + .002, .0085, .0078)], 2)
V, F, M = np.array(V), np.array(F), np.array(M); ce = np.zeros(3)
for m in (0, 1, 2):                                          # normals out: by signed volume of each closed piece
    q = F[M == m]; vol = np.einsum('ij,ij->i', V[q[:, 0]] - V[q].reshape(-1, 3).mean(0), np.cross(V[q[:, 1]] - V[q[:, 0]], V[q[:, 2]] - V[q[:, 0]])).sum()
    if m != 2 and vol < 0: F[M == m] = q[:, ::-1]
i2 = np.nonzero(M == 2)[0]; seg = [i2[F[i2].max(1) < F[i2[0]].min() + 28], i2[F[i2].max(1) >= F[i2[0]].min() + 28]]
for s in seg:
    q = F[s]; c_ = V[np.unique(q)].mean(0); vol = np.einsum('ij,ij->i', V[q[:, 0]] - c_, np.cross(V[q[:, 1]] - V[q[:, 0]], V[q[:, 2]] - V[q[:, 0]])).sum()
    if vol < 0: F[s] = q[:, ::-1]
np.savez(P / 'work/dagger.npz', v=V, f=F, m=M); print('dagger', len(F), 'triangles; blade tip at y', V[:, 1].max().round(3), 'pommel', V[:, 1].min().round(3))
