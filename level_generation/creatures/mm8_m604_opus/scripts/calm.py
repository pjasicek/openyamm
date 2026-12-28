"""Step 8e: chains of cloth whose links still turn more than 28 degrees in one frame against their parent are smoothed in time there and only there. calm.py <clips file> <clip> <joint prefix>"""
import sys
from anim import *
f_ = P / sys.argv[1]; d = dict(np.load(f_)); c = sys.argv[2]; R, p = d[c + '|R'], d[c + '|p']; n = len(R); JJ = [i for i, x in enumerate(NM) if x.startswith(sys.argv[3])]; loc = {j: BR[r.par[j]].T @ (Bp[j] - Bp[r.par[j]]) for j in JJ}
rel = {j: R[:, r.par[j]].transpose(0, 2, 1) @ R[:, j] for j in JJ}; st = lambda A: np.degrees(np.linalg.norm(Ro.from_matrix(A[1:] @ A[:-1].transpose(0, 2, 1)).as_rotvec(), axis=1))
for j in JJ:
    A = rel[j]; s0 = st(A).max()
    for _ in range(60):
        s = st(A)
        if s.max() < 28: break
        k = int(s.argmax()); m = np.exp(-.5 * ((np.arange(n) - k - .5) / 2.2) ** 2); m[0] = 0; m[-1] = 0 if c != 'Death' else m[-1]; A = mix(A, smoothR(A, 1.), m * .6)
    if s0 > 28: print('  ', c, NM[j], 'deg a frame', round(s0, 1), '->', round(st(A).max(), 1), 'at', k)
    rel[j] = A
for j in JJ: gap = p[:, j] - (p[:, r.par[j]] + np.einsum('fab,b->fa', R[:, r.par[j]], loc[j])) if 0 else 0; p[:, j] = p[:, r.par[j]] + np.einsum('fab,b->fa', R[:, r.par[j]], loc[j]); R[:, j] = R[:, r.par[j]] @ rel[j]
if c == 'Death': d['Dead|R'], d['Dead|p'] = np.repeat(R[-1:], len(d['Dead|R']), 0), np.repeat(p[-1:], len(d['Dead|p']), 0)
np.savez(f_, **d)
