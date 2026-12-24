"""Fits the collision cones of clothlib.py to the garments: prints offsets and radii that just cover them (work/cones.json). Gauss-Newton on the signed distance, points outside weigh ten times more."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent)); import json, numpy as np
from scipy.optimize import least_squares
import clothlib as cl
G = np.load(cl.P / 'work/garment_pts.npz'); C = cl.cones(raw=True); names = [c[6] for c in C]
def sd(p, a, ra, b, rb):
    ab = b - a; L2 = ab @ ab; L = np.sqrt(L2); t = np.clip((p - a) @ ab / L2, 0, 1); d = np.linalg.norm(p - a - t[:, None] * ab, axis=1); s = (rb - ra) / L; t = np.clip(t + d * s / L / np.sqrt(max(.05, 1 - s * s)), 0, 1); return np.linalg.norm(p - a - t[:, None] * ab, axis=1) - ra - (rb - ra) * t
SETS = {'torso': (['shoulderL', 'chestL', 'waistL', 'skirtL'], lambda: [(n, None) for n in ('Vest', 'Skirt', 'Belt', 'Strap')]), 'arm': (['upperL', 'foreL', 'wristL'], lambda: [('Sleeve.L', None), ('Bracer.L', None)]), 'leg': (['thighL', 'calfL', 'bootL', 'footL'], lambda: [('Trousers', None), ('Boot.L', None), ('BootCuff.L', None)])}
res = {}
for nm, (cs, pts) in SETS.items():
    p = np.concatenate([G[n] for n, _ in pts()]); k = 1; p = p[p[:, 0] > .004]
    if nm == 'torso': p = p[p[:, 2] < cl.NZ - .02]
    if nm == 'leg': p = p[(p[:, 2] < .82) & (p[:, 2] > .02)]
    if nm == 'arm': p = p[p[:, 0] > .20]
    p = p[np.random.default_rng(1).permutation(len(p))[:5000]]; CS = [C[names.index(c)] for c in cs]; ends = []                    # shared end points: chain
    X0 = np.concatenate([np.r_[c[1], c[2], c[4], c[5]] for c in CS])
    def f(x, full=False):
        d = np.min([sd(p, x[i * 8:i * 8 + 3], x[i * 8 + 3], x[i * 8 + 4:i * 8 + 7], x[i * 8 + 7]) for i in range(len(CS))], 0)
        if full: return d
        return np.r_[np.where(d > 0, 6 * d, d), (x - X0) * .35]
    r = least_squares(f, X0, max_nfev=60); d = f(r.x, True); d0 = f(X0, True); print(nm, 'outside before mm', (np.percentile(d0, [50, 95, 100]) * 1000).round(1), 'after', (np.percentile(d, [5, 50, 95, 100]) * 1000).round(1))
    for i, c in enumerate(cs): res[c] = r.x[i * 8:i * 8 + 8].round(4).tolist()
json.dump(res, open(cl.P / 'scripts/cones.json', 'w'), indent=0)
