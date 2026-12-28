"""Gate, panel 2 points 22 and 8: what the game shows between the keys, every quarter frame of every clip of the finished GLB. handover.py <glb>
nock: from the nock (f15) until the arrow vanishes its tail stays on the string; rack: while its length changes its point stays in the dish (until f8, then the full arrow lifts out of it); jump: nothing visible of the arrow moves more than its neighbours' steps allow, seen from the bow; other: joints with a scale."""
import sys
import numpy as np
from glbpose import Model
import bow as BW
m = Model(sys.argv[1]); LEN = BW.LEN; bad = 0; NOCK, REL = 15, 27; a0, a1 = BW.SLOT[BW.TAKE]
for c in m.names:
    n = m.length(c); T = np.arange(0, n + 1e-6, .25); T = np.sort(np.r_[T, REL - .02]) if c == 'Attack' else T; S, tail, tip, nk = [], [], [], []
    for t in T:
        M = dict(zip(m.nm, m.joints(c, t))); B = np.linalg.inv(M['Bow']); A = B @ M['Arrow']; s = np.linalg.norm(A[:3, 0]); S.append(s); tail.append(A[:3, 3]); tip.append(A[:3, 3] + A[:3, 2] * LEN); nk.append((B @ M['Nock'])[:3, 3])
    S, tail, tip, nk = map(np.array, (S, tail, tip, nk)); C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float); v = S > .02; line = f'{c:9s} arrow length {S.min():.2f} to {S.max():.2f}'
    if c == 'Attack':
        on = v & (T >= NOCK) & (T < REL); d = np.linalg.norm(tail - nk, axis=1) * 1000; r = d[on].max(); print('   tail to string, mm:', {float(round(t, 2)): round(float(x), 1) for t, x in zip(T, d) if 25.9 < t < REL and v[T == t].all()}); print('   length by quarter frames 5-10', S[(T >= 5) & (T <= 10)].round(2).tolist(), '30-36', S[(T >= 30) & (T <= 36)].round(2).tolist()); line += f'; tail off the string up to {r:.1f} mm'; bad += r > 3
        rest = tip[0]; k = v & (S < .995) & ((T <= 8) | (T > REL)); q = np.linalg.norm(tip - rest, axis=1) * 1000; print('   point to dish, mm:', {float(t): round(float(x), 1) for t, x in zip(T, q) if k[T == t].all() and x > 1}); line += f'; point off the dish up to {q[k].max():.1f} mm at f{T[k][q[k].argmax()]}'; bad += q[k].max() > 4
        st = np.linalg.norm(np.diff(tail, axis=0), axis=1) * 1000 * (v[1:] & v[:-1]); line += f'; tail moves up to {st.max():.0f} mm in a quarter frame at f{T[st.argmax()]}'
    else: q = max(np.ptp(tail, 0).max(), np.ptp(tip, 0).max()) * 1000; line += f'; moves in the bow {q:.2f} mm'; bad += q > .5
    print(line)
print('scaled joints', sorted({m.nodes[a[0]]['name'] for c in m.names for a in m.an[c] if a[1] == 'scale'})); print('GATE', 'ok' if not bad else 'FAILED')
