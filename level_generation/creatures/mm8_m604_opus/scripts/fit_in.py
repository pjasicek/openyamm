"""work/tmp/fit_<clip>.npz -> work/clips.npz. fit_in.py <clips>"""
from anim import *
import sys
d = dict(np.load(P / 'work/clips.npz'))
for c in sys.argv[1:]: z = np.load(P / f'work/tmp/fit_{c}.npz'); d[c + '|R'], d[c + '|p'] = z['R'], z['p']
if 'Death' in sys.argv[1:]: d['Dead|R'], d['Dead|p'] = np.repeat(d['Death|R'][-1:], 2, 0), np.repeat(d['Death|p'][-1:], 2, 0)
MV = np.flatnonzero(BASE == 'Mantle'); MF = F[BASE[F[:, 0]] == 'Mantle']; E = np.unique(np.sort(np.vstack([MF[:, [0, 1]], MF[:, [1, 2]], MF[:, [2, 0]]]), 1), axis=0); XR = r.skin(d['Standing|R'][:1], d['Standing|p'][:1])[0]; L0 = np.linalg.norm(XR[E[:, 0]] - XR[E[:, 1]], axis=1); ok = L0 > .008; E, L0 = E[ok], L0[ok]; sp = ix['B_Spine1']; hz = np.load(P / 'work/mantle_holes.npz')
for c in sys.argv[1:]:
    X = r.skin(d[c + '|R'], d[c + '|p']); rel = np.einsum('fba,fvb->fva', d[c + '|R'][:, sp], X[:, MV] - d[c + '|p'][:, None, sp]); st = np.linalg.norm(np.diff(rel, axis=0), axis=2) * 1e3; free = XR[MV, 0] > .03; L = np.linalg.norm(X[:, E[:, 0]] - X[:, E[:, 1]], axis=2) / L0; print(c, 'step to the chest mm, free side', st[:, free].max(1).round().astype(int).tolist(), 'other side most', st[:, ~free].max().round(), 'at', int(st[:, ~free].max(1).argmax()), '| edges over 1.4 of rest:', (L > 1.4).sum(1).max(), 'most', L.max().round(2), 'at', int(L.max(1).argmax()))
np.savez(P / 'work/clips.npz', **d)
