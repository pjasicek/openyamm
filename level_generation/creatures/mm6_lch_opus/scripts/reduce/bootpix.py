#!/usr/bin/env python3
"""bootpix.py <level> <glb> [<glb> ...] : boots in software pictures (front faces only): which part and side the pixels show, their share, mean texture brightness and mean brightness with light. 'back' = the reversed lining is in front."""
import io, sys; from contextlib import redirect_stdout; from pathlib import Path; import numpy as np
H = Path(__file__).resolve().parent; L = int(sys.argv[1]); files = sys.argv[2:]; src = (H / 'quick.py').read_text(); cut = src.index('CEN = {}'); sys.argv = ['quick.py', files[0], '--level', str(L), '--ss', '4']; exec(src[:cut].replace("Path(__file__)", "Path('" + str(H / 'quick.py') + "')"), globals())
import shell; from scipy.spatial import cKDTree
with redirect_stdout(io.StringIO()): hide = shell.inner()
X0 = shell.V @ shell.C.T; vp = np.empty(len(X0), object); vp[shell.F.ravel()] = np.repeat(shell.PN, 3); tv = cKDTree(X0); cn = lambda x: 'Cuff' if x.startswith('Cuff') else 'Boot' if x.startswith('Boot') else 'Sole' if x.startswith('Sole') else 'plug' if x.startswith('Plug') else 'other'
Fo = shell.F[~hide]; To = X0[Fo]; No = np.cross(To[:, 1] - To[:, 0], To[:, 2] - To[:, 0]); No /= np.linalg.norm(No, axis=1)[:, None] + 1e-12; Co = To.mean(1); Po = np.array([cn(x) for x in shell.PN[~hide]])
for lev in ([0, L] if L else [0]):
    for f in (files[:1] if lev == 0 else files):
        d, B = load(f); M = next(m for m in d['meshes'] if (m['name'].endswith(f'_LOD{lev}') if lev else m is d['meshes'][0])); mats = {p['material']: tex(d, B, p['material']) for p in M['primitives']}; Q = posed(d, B, M, None); off = np.cumsum([0] + [len(q[0]) for q in Q]); R = np.concatenate([q[0] for q in Q]); F = np.concatenate([q[3] + o for q, o in zip(Q, off)]); C = (mats, np.concatenate([np.full(len(q[3]), q[4]) for q in Q]))
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        w = np.unique(R.round(6), axis=0, return_inverse=True)[1].ravel(); g = w[F]; c = connected_components(coo_matrix((np.ones(len(g) * 2), (np.r_[g[:, 0], g[:, 1]], np.r_[g[:, 1], g[:, 2]])), (w.max() + 1,) * 2), False)[1][g[:, 0]]; q = vp[tv.query(R[F].reshape(-1, 3))[1]].reshape(-1, 3); part = np.empty(len(F), object)
        for i in np.unique(c): u, k = np.unique(q[c == i].ravel().astype(str), return_counts=True); part[c == i] = cn(u[k.argmax()])
        T_ = R[F]; n = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; side = np.zeros(len(F), int)
        for x in ('Cuff', 'Boot'): k = part == x; j = Po == x; side[k] = (n[k] * No[j][cKDTree(Co[j]).query(T_[k].mean(1))[1]]).sum(1) < 0
        names_ = ['Cuff', 'Boot', 'Sole', 'plug', 'other']; pid = np.array([names_.index(x) for x in part]) * 2 + side; tot = {}
        for q, az in (('stand', 0), ('stand', 90), ('stand', 180), ('walk', 90)):
            Y = posed(d, B, M, pose(d, B, *T[q])); X, N, U = (np.concatenate([z[i] for z in Y]) for i in (0, 1, 2)); size = int(1.3 * PX * a.ss); cen = CENS.setdefault(q, (X.min(0) + X.max(0)) / 2) if 'CENS' in globals() else globals().setdefault('CENS', {}).setdefault(q, (X.min(0) + X.max(0)) / 2)
            im, mk, pt = draw(X, N, U, C, F, pid, az, 8, size, cen); flat = draw(X, np.zeros_like(N), U, C, F, pid, az, 8, size, cen)[0] / .55; ys = np.flatnonzero(mk.any(1)); y = int(ys[-1] - .27 * (ys[-1] - ys[0])); s = np.zeros_like(mk); s[y:] = mk[y:]
            for i in np.unique(pt[s]): k = s & (pt == i); t = tot.setdefault(int(i), np.zeros(3)); t += [k.sum(), (flat[k] @ [.299, .587, .114]).sum(), (im[k] @ [.299, .587, .114]).sum()]
        A = sum(t[0] for t in tot.values()); print(f"LOD{lev} {Path(f).parent.name:8s} all: texture {sum(t[1] for t in tot.values()) / A:5.1f} lit {sum(t[2] for t in tot.values()) / A:5.1f} |", '; '.join(f"{names_[i // 2]}{' back' if i % 2 else ''} {100 * t[0] / A:.0f} % tex {t[1] / t[0]:.0f} lit {t[2] / t[0]:.0f}" for i, t in sorted(tot.items())))
