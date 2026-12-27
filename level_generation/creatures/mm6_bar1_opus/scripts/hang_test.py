"""is the clearance measure of hang.py able to see anything? known points against the posed body"""
import sys; sys.argv = sys.argv[:1]
from anim import *
V = r.V; d = np.load(P / 'work/clips_body.npz'); src = (P / 'scripts/hang.py').read_text(); a = src.index("BB = np.vstack"); exec(src[src.index("HARD = F"):src.index("def rel(")]); exec(src[src.index("def clearance"):src.index("# ---- shoulder plates")]); V = r.V
print('faces: arms', {s: len(ARMF[s]) for s in 'LR'}, 'hard', len(HARD)); 
for c, f in (('Standing', 0), ('Attack', 0), ('Attack', 9), ('Attack', 12), ('Jog', 4)):
    X = r.skin(d[c + '|R'][f:f + 1], d[c + '|p'][f:f + 1])[0]
    for s in 'LR':
        T = Tree(X, ARMF[s]); ii = np.flatnonzero(PT == 'Pad.' + s); cl = clearance(T, X[ii], .06); fc = ARMF[s]; ctr = X[fc].mean(1); n = np.cross(X[fc][:, 1] - X[fc][:, 0], X[fc][:, 2] - X[fc][:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; dd, i, q, _, nn = T.near(ctr - n * .004, .06)
        print(c, f, s, 'plate min clearance mm', round(1e3 * float(cl.min()), 1), 'points under the skin', int((cl < 0).sum()), 'of', len(ii), '| probe 4 mm inside reads', np.round(1e3 * np.median(clearance(T, ctr - n * .004, .06)), 1), 'outside', np.round(1e3 * np.median(clearance(T, ctr + n * .004, .06)), 1), 'normal length', np.round(np.median(np.linalg.norm(nn, axis=1)), 6))
