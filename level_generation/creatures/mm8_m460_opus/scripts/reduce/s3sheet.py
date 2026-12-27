"""s3sheet.py <char> <old tag> <new tag> <px> <level> <out.png> [views]: big pictures with shadows, old | new | difference x4, one row per view; numbers split into figure and ground"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent)); from chars import CH
char, a, b, px, l, out, *vs = sys.argv[1:]; D = Path(CH[char]['dir']) / 'work/reduce/film'; rows = []; L = lambda t, v, s='': np.asarray(Image.open(D / t / f'{v}_{px}_L{l}{s}.png').convert('RGB')).astype(float)
for v in vs or [v for v in CH[char]['views'] if (D / a / f'{v}_{px}_L{l}.png').exists()]:
    x, y = L(a, v), L(b, v); m = L(a, v, '_m'); z = m.reshape(-1, 3); z = z[z.max(1) > 0]; f = (abs(m - np.median(np.r_[z[:3000], z[-3000:]], 0)).max(2) > 12) & (m.max(2) > 0); d = abs(x - y).mean(2); print('%-3s figure mean %.2f p99 %.1f over30 %.3f%% | ground mean %.3f p99 %.1f over15 %.3f%%' % (v, d[f].mean(), np.percentile(d[f], 99), 100 * (d[f] > 30).mean(), d[~f].mean(), np.percentile(d[~f], 99), 100 * (d[~f] > 15).mean()))
    k = np.flatnonzero(x.max((1, 2)) > 0); x, y, d = x[k[0]:k[-1] + 1], y[k[0]:k[-1] + 1], d[k[0]:k[-1] + 1]; c = x.shape[1] // 2; w = int(x.shape[1] * .36); rows.append(np.hstack([q[:, c - w:c + w] for q in (x, y, np.clip(np.repeat(d[..., None], 3, 2) * 4, 0, 255))]))
h = min(r.shape[0] for r in rows); Image.fromarray(np.vstack([r[:h] for r in rows]).astype('u1')).save(out); print(out)
