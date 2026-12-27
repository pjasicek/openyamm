"""merge_drape.py [out.npz] [clips]: the solved cloth of work/drape_<clip>.npz onto the bones of work/clips.npz (body, braid, earrings and knife stay)"""
import sys; A = sys.argv[1:]; sys.argv[1:] = ['none']
from cloth import *
OUTF_ = P / 'work' / (A.pop(0) if A and A[0].endswith('.npz') else 'clips.npz'); d = dict(np.load(P / 'work/clips.npz')); B = np.load(P / 'work/clips_body.npz')
ST = np.load(P / 'work/drape_start.npz'); ST = ST[ST.files[0]]; ST = ST[0] if ST.ndim == 4 else ST
def ends(c, X, R, p):
    """the first and last frames of the clips that start or end in Standing are its pose to the hair, the next two run into it"""
    if c not in ('Attack', 'Hit', 'Fidget', 'Death'): return X
    X = X.copy(); n = len(X); M = R[:, PEL] @ BR[PEL].T; R0, p0 = d['Standing|R'][0], d['Standing|p'][0]; L = np.einsum('ba,nkb->nka' if ST.ndim == 2 else 'ba,ckb->cka', R0[PEL] @ BR[PEL].T, ST - p0[PEL])
    for f, w in [(0, 1), (1, .5), (2, .15)] + ([] if c == 'Death' else [(n - 1, 1), (n - 2, .5), (n - 3, .15)]): X[f] = X[f] * (1 - w) + (L @ M[f].T + p[f, PEL]) * w
    return X
for c in A or ['Standing', 'Walk2', 'Jog', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death']:
    f = P / f'work/drape_{c}.npz'
    if not f.exists(): print('no', f.name); continue
    X = np.load(f)['X']; X = ends(c, X, d[c + '|R'], d[c + '|p']); R = bind_skirt(d[c + '|R'].copy(), X); p = r.fk(R, d[c + '|p'][:, 0]); d[c + '|R'], d[c + '|p'] = R, p
    print(c, 'chain ends off the sheet mm', round(1000 * float(np.linalg.norm(p[:, [ix['B_Skirt' + 'ABCDEFGHIJKL'[i] + '4'] for i in range(C)]] - X[:, :, 3], axis=2).max()), 1), 'stretch round it', round(float((np.linalg.norm(np.diff(X, axis=1), axis=3) / LH).max()), 3))
    if c == 'Death': d['Dead|R'], d['Dead|p'] = (np.repeat(d['Death|' + k][-1:], 2, 0) for k in 'Rp')
np.savez(OUTF_, **d)
