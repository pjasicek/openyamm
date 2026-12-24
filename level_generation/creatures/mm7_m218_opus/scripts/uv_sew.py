"""Closes hairline cuts of an unwrap: where the two sides of a cut lie less than two texels apart, both take the mean, so nothing is left of the cut. Then lists the real seams on the skin again.
uv_sew.py <folder>: changes geo_<set>.npz and seams_<set>.npz there."""
import sys
from pathlib import Path
import numpy as np
D = Path(sys.argv[1]); assert not (D / 'FROZEN').exists()
for s, S in (('Head', 1024), ('Body', 2048)):
    if not (D / f'geo_{s}.npz').exists(): continue
    g = dict(np.load(D / f'geo_{s}.npz')); f, uv = g['f'], g['uv'].copy(); sk = g['part'] == 'skin'; at = {}; n = 0; far = 0.
    for i in np.nonzero(sk)[0]:
        for j in range(3): at.setdefault(int(f[i, j]), []).append((i, j))
    for v, q in at.items():
        u = np.array([uv[i, j] for i, j in q]); left = list(range(len(q)))
        while left:
            k = left[0]; m = [x for x in left if np.abs(u[x] - u[k]).max() * S < 2]; left = [x for x in left if x not in m]; w = u[m]
            if np.ptp(w, 0).max() > 1e-6: n += 1; far = max(far, np.ptp(w, 0).max() * S); [uv.__setitem__(q[x], w.mean(0)) for x in m]
    a = lambda t: (t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 2, 0] - t[:, 0, 0]) * (t[:, 1, 1] - t[:, 0, 1]); A, B = a(g['uv'][sk]), a(uv[sk]); ed = {}; pic = []; L = T = 0.
    for i in np.nonzero(sk)[0]:
        for j in range(3): x, y = (i, j), (i, (j + 1) % 3); p, q = int(f[x]), int(f[y]); (p, q, x, y) = (p, q, x, y) if p < q else (q, p, y, x); ed.setdefault((p, q), []).append((uv[x], uv[y], i))
    for (p, q), e in ed.items():
        if len(e) == 2 and max(np.abs(e[0][0] - e[1][0]).max(), np.abs(e[0][1] - e[1][1]).max()) > 1e-6: l = np.linalg.norm(g['v'][p] - g['v'][q]); on = max(g['near'][e[0][2]], g['near'][e[1][2]]) > 0; pic.append((p, q, on)); L += l; T += l * on
    np.savez(D / f'seams_{s}.npz', e=np.array(pic, int).reshape(-1, 3)); np.savez(D / f'geo_{s}.npz', **{**g, 'uv': uv}); print(f'SEW {s}: {n} points, widest gap {far:.2f} px, triangles turned over {int((A * B < 0).sum())}; seams on skin {L:.2f} m, on a vine {T * 1000:.0f} mm')
