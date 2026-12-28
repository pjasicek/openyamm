"""Side profile of the mail skirt. skprof.py <clips.npz|folder> [rig folder]: depth of the stand against m270sa2 every 3 px (side) and the front width, the release (f13, f19) at the guides 304/239/103 (3x sheet px = 2.853 mm) against the sheet,
and the back edge in the side view: the sharpest turn (degrees over 6 cm of its length) between belt and knee, per clip and frame."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[2]; a = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work'; c = np.load(a / 'clips.npz' if a.is_dir() else a); g = np.load((a if a.is_dir() else P / 'work') / 'rig.npz', allow_pickle=True)
PN = [str(x) for x in g['parts']]; part = g['part']; F = g['f']; V, W, BR, Bp = g['v'], g['w'], g['R'], g['pos']; PX = 1.703 / 199
def skin(cl, f, sel): R, p = c[cl + '|R'][f], c[cl + '|p'][f]; A = R @ BR.transpose(0, 2, 1); T = p - np.einsum('jab,jb->ja', A, Bp); return np.einsum('vj,jab,vb->va', W[sel], A, V[sel]) + W[sel] @ T
I = lambda *n: np.nonzero(np.isin(part, [i for i, x in enumerate(PN) if x.startswith(n)]))[0]
def edges(sel): t = F[np.isin(F[:, 0], sel)]; e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); m = np.full(len(V), -1); m[sel] = np.arange(len(sel)); return m[np.unique(np.sort(e, 1), axis=0)]
S = I('Skirt'); S = S[np.isin(part[S], [PN.index('Skirt')])]; E = edges(S); A_ = I('Skirt', 'Belt', 'Knot', 'Shoe'); A_ = A_[np.isin(part[A_], [i for i, x in enumerate(PN) if x == 'Skirt' or x.startswith(('Belt', 'Knot', 'Shoe'))])]; EA = edges(A_)
def cut(X, e, z): p, q = X[e[:, 0]], X[e[:, 1]]; m = (p[:, 2] - z) * (q[:, 2] - z) < 0; t = ((z - p[m, 2]) / (q[m, 2] - p[m, 2]))[:, None]; return p[m] + (q[m] - p[m]) * t
def nat(n): A = np.array(Image.open(P.parent / 'mm7_m270/native' / n).convert('RGBA'))[..., 3] > 0; return A, np.nonzero(A.any(1))[0][-1] + 1
BE = np.nonzero(np.isin(part, [i for i, x in enumerate(PN) if x.startswith('Belt')]))[0]
def back(X, top=1.):
    z = np.arange(.42, top, .01); y = []
    for h in z: k = cut(X, E, h); y.append(k[:, 1].max() if len(k) else np.nan)
    y = np.array(y); m = np.isfinite(y); return z[m], y[m]
def turn(z, y):
    if len(z) < 14: return 0., 0.
    s = np.r_[0, np.cumsum(np.hypot(np.diff(z), np.diff(y)))]; t = np.arange(0, s[-1], .01); Z, Y = np.interp(t, s, z), np.interp(t, s, y); a = np.degrees(np.unwrap(np.arctan2(Y[3:] - Y[:-3], Z[3:] - Z[:-3]))); d = a[3:] - a[:-3]; i = int(np.argmin(d)); return float(-d[i]), float(Z[i + 3])          # only outward points; the inward bend where the mail runs out over the rear foot is the bitmap's
if __name__ == '__main__':
    A, ba = nat('m270sa2.png'); X = skin('Standing', 0, A_); runs = lambda r: np.nonzero(np.diff(np.r_[0, r.astype(int), 0]))[0].reshape(-1, 2); B, bb = nat('m270sa0.png'); o = []; XS = skin('Standing', 0, S)
    for y in range(103, 197, 3): k = cut(X, EA, (199 - y - .5) * PX); r = [x for x in runs(A[ba - 199 + y]) if x[1] - x[0] > 14]; r2 = [x for x in runs(B[bb - 199 + y]) if x[1] - x[0] > 14]; o.append(f'{y}: {np.ptp(k[:, 1]) / PX:.1f}/{max(x[1] - x[0] for x in r) if r else 0} ({k[:, 1].min() / PX:.1f}..{k[:, 1].max() / PX:.1f}) w {np.ptp(k[:, 0]) / PX:.1f}/{max(x[1] - x[0] for x in r2) if r2 else 0}')
    print('stand depth ours/sprite, front..back, width\n  ' + '\n  '.join('   '.join(o[i:i + 3]) for i in range(0, len(o), 3)))
    U = .00253          # one pixel of the panel's guides in metres, from its own numbers for f13 and f19
    for f, want in ((13, (102, 123, 237)), (19, (90, 108, 231))): X = skin("Attack", f, S); print(f"Attack f{f}", [(h, f"{np.ptp(cut(X, E, h * U)[:, 1]) / U:.0f}/{w}") for h, w in zip((304, 239, 103), want)])
    for cl in ('Standing', 'Walking', 'Jog', 'Attack', 'Hit', 'Fidget'):
        q = [turn(*back(skin(cl, f, S), (lambda b: b[b[:, 1] > np.percentile(b[:, 1], 80), 2].min() + .005)(skin(cl, f, BE)))) for f in range(len(c[cl + '|R']))]; i = int(np.argmax([x[0] for x in q])); print(f'back edge {cl:9s} worst {q[i][0]:.0f} deg f{i} at z {q[i][1]:.2f}; over 20 deg in {sum(x[0] > 20 for x in q)} frames', [f'f{f}:{q[f][0]:.0f}@{q[f][1]:.2f}' for f in range(17, 35, 2)] if cl == 'Attack' else '')
