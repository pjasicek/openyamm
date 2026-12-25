"""tier_ramps.py: the native recolours (bitmaps of the three tiers, pixel by pixel) -> scripts/tiers.json: for steel, scales and fur ('soft'), leather and stones the colour of every tier over the brightness of tier B, smoothed. The paint is made in tier B's colours."""
import collections, glob, json; from pathlib import Path; import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter1d
P = Path(__file__).resolve().parents[1]; L = np.array([.2126, .7152, .0722]); C = collections.Counter()
for f in sorted(glob.glob(str(P.parent / 'mm6_bar1/native_variants/*_663.png'))):
    a, b, c = [np.asarray(Image.open(f.replace('_663', t)).convert('RGBA')) for t in ('_663', '_664', '_665')]; m = (a[..., 3] > 0) & (a[..., :3] != b[..., :3]).any(2); u, n = np.unique(np.c_[a[m][:, :3], b[m][:, :3], c[m][:, :3]], axis=0, return_counts=True); [C.update({tuple(map(int, r)): int(k)}) for r, k in zip(u, n)]
K = {'steel': [], 'leather': [], 'stone': []}
for k, n in C.items():
    A, B, E = (np.array(k[i:i + 3], float) for i in (0, 3, 6)); red, blue = B[0] > B[2] * 1.12, B[2] > B[0]
    g = 'leather' if red and E[1] >= E[2] and E[1] > E[0] or red and E.max() < 6 else 'stone' if red and E[2] > E[0] + 8 else 'steel' if blue and not red else None
    if g: K[g].append((B @ L, n, A, B, E))
O = {}; x = np.r_[0, np.linspace(6, 255, 26)]
for g, v in K.items():
    l, n, A, B, E = map(np.array, zip(*v)); o = {}
    for t, c in zip('abc', (A, B, E)): w = np.exp(-((x[:, None] - l) / 9.) ** 2) * n; s = w.sum(1); y = (w @ c) / np.maximum(s, 1e-9)[:, None]; ok = s > 40; y = np.stack([np.interp(x, np.r_[0, x[ok]], np.r_[0, y[ok, j]]) for j in range(3)], -1); hi = x > x[ok].max(); y[hi] = y[ok][-1] * (x[hi] / x[ok].max())[:, None]; o[t] = np.clip(gaussian_filter1d(y, .8, axis=0, mode='nearest'), 0, 255).round(1).tolist()
    O[g] = dict(lum=x.round(1).tolist(), **o); print(g, len(v), {t: [list(map(int, o[t][i])) for i in (5, 10, 15, 20)] for t in 'abc'}, 'lum', x[[5, 10, 15, 20]].round())
O['soft'] = O['steel']; (P / 'scripts/tiers.json').write_text(json.dumps(O))
