"""How far the skirt's triangles are stretched against Standing frame 0 on every frame: largest singular value of each triangle's map, weighted by its area at rest. Gate on the mail that is seen: under 5 % of its area over
1.5 times, nothing over 2 times. The first numbers count the black lining and the hem strip too (no pattern on them, a stretch cannot be seen there). stretch.py [clip ...] [rig=<npz>] [clips=<npz>] [per]"""
import sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; A = sys.argv[1:]; o = dict(a.split('=') for a in A if '=' in a); g = np.load(o.get('rig', P / 'work/rig.npz')); c = np.load(o.get('clips', P / 'work/clips.npz')); NM = [str(x) for x in g['names']]; PN = [str(x) for x in g['parts']]; V, W, F, BR, Bp = g['v'], g['w'], g['f'], g['R'], g['pos']
dom = np.array([n.startswith('Skirt') for n in NM])[W.argmax(1)]; K = np.array([n.startswith('Skirt') for n in PN])[g['part'][F[:, 0]]] & dom[F].all(1); MAIL = (g['part'][F[:, 0]] == PN.index('Skirt'))[K]; F = F[K]; use = np.unique(F); at = np.full(len(V), -1); at[use] = np.arange(len(use)); F = at[F]; W, V = W[use], V[use]
def skin(cl):
    R, p = c[cl + '|R'], c[cl + '|p']; M = np.einsum('njab,jcb->njac', R, BR); T = p - np.einsum('njab,jb->nja', M, Bp); return np.einsum('vj,njab,vb->nva', W, M, V, optimize=True) + np.einsum('vj,nja->nva', W, T, optimize=True)
def met(v): e = v[F[:, 1:]] - v[F[:, :1]]; return np.linalg.norm(np.cross(e[:, 0], e[:, 1]), axis=1) / 2, np.linalg.qr(e.transpose(0, 2, 1))[1]
a0, b0 = met(skin('Standing')[0]); inv = np.linalg.pinv(b0)
def st(v): return np.linalg.svd(met(v)[1] @ inv, compute_uv=False)[:, 0]
if __name__ == '__main__':
    bad = 0
    for cl in [a for a in A if '=' not in a and a != 'per'] or [k[:-2] for k in c.files if k.endswith('|R')]:
        S = np.array([st(v) for v in skin(cl)]); s = lambda q, m: (a0[m] * (S[:, m] > q)).sum(1) / a0[m].sum() * 100; al = np.ones(len(F), bool); q, q2 = s(1.5, al), s(2., al); mq, m2 = s(1.5, MAIL), s(2., MAIL); ok = mq.max() < 5 and m2.max() < .05; bad += not ok
        print(f'{cl:9s} >1.5x: {q.max():5.1f} % (f{q.argmax()}), mean {q.mean():4.1f} | >2x: {q2.max():4.1f} % (f{q2.argmax()}) | most {S.max():.2f} | mail alone {s(1.5, MAIL).max():5.1f} / {s(2., MAIL).max():4.1f} % most {S[:, MAIL].max():.2f}', 'ok' if ok else 'TOO FAR')
        if 'per' in A: print('   ', q.round(0).astype(int).tolist())
    print('STRETCH', 'failed' if bad else 'PASSED')
