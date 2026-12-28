"""Panel round 2: the cup under the crystal was open on top (daylight through it from above). A flat gold floor on the cup's own edge points. Always from work/accepted_panel2; writes work/frozen/geo_Staff.npz."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; q = dict(np.load(P / 'work/accepted_panel2/geo_Staff.npz', allow_pickle=True)); V, f = q['v'], q['f']; PN = [str(x) for x in q['parts']]; m = np.isin(q['part'], [i for i, n in enumerate(PN) if not n.startswith('Staff.crystal')]); r = np.unique(np.round(V, 5), axis=0, return_inverse=True)[1].reshape(-1); F = r[f[m]]; e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); src = np.tile(np.nonzero(m)[0], 3); S = {tuple(x) for x in e.tolist()}; op = [(k, src[i]) for i, k in enumerate(map(tuple, e.tolist())) if k[::-1] not in S]; nx = {a: b for (a, b), _ in op}; first = {}; [first.setdefault(int(r[i]), i) for i in range(len(r))]; loops, left = [], set(nx)
while left:
    a = left.pop(); L = [a]
    while nx.get(L[-1]) in left: L.append(nx[L[-1]]); left.discard(L[-1])
    loops.append(L)
AX = [int(np.argmax(np.ptp(V, axis=0)))]; C = V[np.unique(f[~m])]; lo = C[:, AX[0]].min(); print([(len(L), V[[first[i] for i in L]].mean(0).round(3).tolist(), 'radius', np.ptp(V[[first[i] for i in L]], axis=0).round(3).tolist()) for L in loops], 'crystal from', lo.round(3))
L = min((L for L in loops if len(L) > 5), key=lambda L: abs(V[[first[i] for i in L]][:, AX[0]].mean() - lo)); ids = [first[i] for i in L]; t = np.array([(ids[0], ids[a + 1], ids[a]) for a in range(1, len(ids) - 1)]); fs = [s for (a, b), s in op if a in set(L)][0]; uv = np.tile(q['uv'][fs].mean(0) + (np.array([(0, 0), (1, 0), (0, 1)]) - .33) * .004, (len(t), 1, 1)); x = V[t]; n = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]; print('floor', len(t), 'looks to', n.mean(0).round(2))
k = len(t); new = dict(f=t, uv=uv, n=np.repeat(n[:, None], 3, 1), part=np.full(k, q['part'][fs]), lin=np.full(k, False), fid=np.arange(k) + len(f), ri=t)
for a, b in new.items():
    if a in q: q[a] = np.concatenate([q[a], b.astype(q[a].dtype)])
o = P / 'work/frozen/geo_Staff.npz'; z = o.with_name('geo_Staff.npz.new.npz'); np.savez_compressed(z, **q); z.replace(o); print({a: b.shape for a, b in q.items() if hasattr(b, 'shape')})
