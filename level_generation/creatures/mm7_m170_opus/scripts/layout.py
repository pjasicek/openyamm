"""Where the back frame stands: the two rods, their tassels and the points the banners hang from -> work/rods.json. Plain numpy."""
import json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]
def spline(pts, n):
    p = np.asarray(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[1:-1], axis=0), axis=1))]; out = []
    for x in np.linspace(0, d[-1], n):
        i = min(np.searchsorted(d, x, 'right') - 1, len(d) - 2); t = (x - d[i]) / (d[i + 1] - d[i]); a, b, c, e = p[i:i + 4]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    return np.array(out)
rod = [(.082, .172, 1.50), (.082, .172, 1.58), (.083, .173, 1.66), (.092, .175, 1.712), (.130, .179, 1.766), (.21, .187, 1.876), (.30, .196, 2.002), (.389, .203, 2.126), (.420, .206, 2.162), (.446, .208, 2.166), (.463, .209, 2.139), (.477, .209, 2.116), (.497, .209, 2.112), (.511, .208, 2.130), (.509, .207, 2.148)]
c = spline(rod, 160); x = c[:, 0]; i0 = np.argmin(abs(c[:, 2] - 1.745)); ih = np.argmin(np.linalg.norm(c - [.485, .209, 2.112], axis=1)); ip = np.argmin(np.linalg.norm(c - [.409, .205, 2.152], axis=1))
arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; at = [np.argmin(abs(arc - a)) for a in np.linspace(arc[i0], arc[ip], 6)] + [ih]
out = {}
for s, k in (('L', 1), ('R', -1)):
    m = np.array([k, 1, 1]); out['rod' + s] = (c * m).tolist(); out['tie' + s] = (c[at] * m).tolist(); out[s] = ((c[at] + [0, .002, -.078]) * m).tolist()
(P / 'work/rods.json').write_text(json.dumps(out)); print(np.array(out['L']).round(3))
