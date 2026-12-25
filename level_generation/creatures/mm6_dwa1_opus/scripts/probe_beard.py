"""Where does the beard sit in the cloth? blender -b -P probe_beard.py -- clip frame ..."""
import sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; s = (P / 'scripts/gate.py').read_text(); av = sys.argv[sys.argv.index('--') + 1:]; sys.argv = sys.argv[:sys.argv.index('--') + 1]; exec(s[:s.index("q_ = (V[np.char")])
k = av[0]; TS = {n: (A_, B_) for n, A_, B_ in TESTS}; bw = W[:, [i for i, n in enumerate(N) if n.startswith('Beard')]].sum(1)
for f in map(int, av[1:]):
    A = c[k + '|R'][f] @ g['R'].transpose(0, 2, 1); t = c[k + '|p'][f] - np.einsum('jab,jb->ja', A, g['pos']); X = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t
    A_, B_ = TS['beard']; fb = np.nonzero(B_)[0]; tb = tree(X, T[fb]); o = tree(X, T[A_]).overlap(tb); q = np.unique(T[np.nonzero(A_)[0][[i for i, _ in o]]]) if o else []; r = []
    for v in q:
        h = tb.find_nearest(Vector(X[v]), .10)
        if h[0] is not None and (Vector(X[v]) - h[0]).dot(h[1]) < 0: r.append((h[3] * 1000, v, str(fp[fb[h[2]]]), FC[fb[h[2]]], h[1]))
    print('==', k, f, 'contacts', len(o), 'points in', len(r))
    for d, v, m, fc, nn in sorted(r, key=lambda z: -z[0])[:6]: print(f'  {d:.0f} mm rest {V[v].round(3)} beard weight {bw[v]:.2f} now {X[v].round(3)} in {m} face rest {fc.round(3)} normal {np.array(nn).round(2)}')
