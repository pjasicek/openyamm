"""Colours for clay pictures: part colours, with iris and pupil on the eyes (their rings are in the mesh). index, faces, colours: draw X[index]."""
import numpy as np
def paint(g):
    F, part, PN = g['f'], g['part'], [str(x) for x in g['parts']]; col = [g['col'][part]]; idx = [np.arange(len(part))]; F0 = F; F = F.copy(); n = len(part); v = g['v']
    for k in 'LR':
        fi = np.nonzero(part[F0[:, 0]] == PN.index('Eye.' + k))[0]; c = np.bincount(F0[fi].ravel()).argmax(); u = np.unique(F0[fi]); d = np.linalg.norm(v[u] - v[c], axis=1); o = u[np.argsort(d)]; r1, r2 = np.linalg.norm(v[o[12]] - v[c]) * 1.02, np.linalg.norm(v[o[24]] - v[c]) * 1.02
        dm = np.linalg.norm(v[F0[fi]] - v[c], axis=2).max(1)
        for sel, cl in ((dm <= r1, (.03, .03, .03)), ((dm > r1) & (dm <= r2), (.24, .30, .20))):
            q = F[fi[sel]]; idx.append(q.ravel()); col.append(np.tile(cl, (q.size, 1))); F[fi[sel]] = np.arange(q.size).reshape(-1, 3) + n; n += q.size
    return np.concatenate(idx), F, np.vstack(col)
