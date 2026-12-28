"""Spread of hue between neighbouring scales on lit mail, per tier: hue.py <maps folder> ...; the scale grid is work/accepted_mail/rows.npz (the one the texture was made with). Per scale the mean colour of its lit texels after the game's
recolouring, in OKLab; neighbours = scales within 1.6 scale widths on the same part. Prints the median, 95 % and largest difference of a, b (hue and strength, x1000) and of brightness L."""
import json, sys; from pathlib import Path
import numpy as np; from PIL import Image; from scipy.spatial import cKDTree; from scipy import ndimage
P = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(P / 'scripts')); import raster
W = np.array([.2126, .7152, .0722]); lin = lambda c: np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); N = 2048
def lab(c): m = np.cbrt(np.maximum(c @ np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]]).T, 0)); return m @ np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .4072745340, -.4331786350]]).T
A = np.load(P / 'work/accepted_mail/rows.npz'); g = np.load(P / 'work/accepted_panel2/geo_Body.npz'); PN = [str(x) for x in g['parts']]; uv = (g['uv'] * [1, -1] + [0, 1]) * N; pos, part = np.zeros((N, N, 3)), np.full((N, N), -1); keep = [PN.index(n) for n in ('Skirt', 'Sleeve.L', 'Sleeve.R', 'Coif', 'Dome')]
for i, r, c, b in raster.tri_raster(np.where(np.isin(g['part'], keep)[:, None, None], uv, -9.), N, N): pos[r, c] = b @ g['v'][g['f'][i]]; part[r, c] = g['part'][i]
ok = A['on'] & (part >= 0) & (A['gap'] < .15); key = np.where(ok, (A['rnd'] * 1e6).round() + part * 2e6, -1); u, idx = np.unique(key[ok], return_inverse=True); cnt = np.bincount(idx); C = np.stack([np.bincount(idx, pos[ok][:, a]) for a in range(3)], 1) / cnt[:, None]; sp = np.sqrt(np.bincount(idx, ((pos[ok] - C[idx]) ** 2).sum(1)) / cnt); good = (cnt > 12) & (sp < .02)
pr = cKDTree(C[good]).query_pairs(.040, output_type='ndarray'); print('scales', int(good.sum()), 'pairs', len(pr))
for d in map(Path, sys.argv[1:]):
    c = lin(np.asarray(Image.open(d / 'm270_basecolor.png').convert('RGB'), 'f8') / 255); m = np.asarray(Image.open(d / 'm270_region_mask.png').convert('RGB').resize((N, N), Image.BILINEAR), 'f8') / 255; l = c @ W; J = json.loads((d / 'ramps.json').read_text()); print(d)
    for t in J['variants']:
        q = c[ok].copy(); lo_ = l[ok]
        for i, r in enumerate(J['ramps'][t]): x = np.clip((lo_ - r['range'][0]) / (r['range'][1] - r['range'][0]), 0, 1) * 15; k = np.array(r['colors']); y = np.stack([np.interp(x, np.arange(16), k[:, a]) for a in range(3)], -1); w = m[ok][:, i:i + 1]; q = q * (1 - w) + y * w
        s = lab(np.stack([np.bincount(idx, q[:, a]) for a in range(3)], 1) / cnt[:, None])[good]; D = s[pr[:, 0]] - s[pr[:, 1]]; h = np.hypot(D[:, 1], D[:, 2]) * 1000; ang = np.degrees(np.arctan2(s[:, 2], s[:, 1])); da = np.abs((ang[pr[:, 0]] - ang[pr[:, 1]] + 180) % 360 - 180); mean = s.mean(0)
        print(f'  {t} hue+strength median {np.median(h):.1f} 95% {np.percentile(h, 95):.1f} most {h.max():.1f} | hue angle median {np.median(da):.1f} 95% {np.percentile(da, 95):.1f} deg | brightness median {np.median(abs(D[:, 0])) * 1000:.0f} 95% {np.percentile(abs(D[:, 0]), 95) * 1000:.0f} | mean L {mean[0]:.3f} a {mean[1] * 1000:.0f} b {mean[2] * 1000:.0f}')
