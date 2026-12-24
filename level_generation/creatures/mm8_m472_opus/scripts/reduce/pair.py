"""pair.py <old tag> <new tag> <out.png> <view,...>: one level (LOD1) at 550 px (corpse 825), LOD0 | old | new, three times enlarged"""
import sys, numpy as np; from pathlib import Path; from PIL import Image
D = Path(__file__).resolve().parents[2] / 'work/reduce/film'; a, b, out, vs = sys.argv[1:5]; rows = []
for v in vs.split(','):
    p = 825 if v == 'dd' else 550; q = [Image.open(D / t / f'{v}_{p}_L{l}.png').convert('RGB') for t, l in ((a, 0), (a, 1), (b, 1))]; z = np.asarray(Image.open(D / a / f'{v}_{p}_L0_m.png').convert('RGB')).astype(float); e = z.reshape(-1, 3); e = e[e.max(1) > 0]; k = (np.abs(z - np.median(np.r_[e[:3000], e[-3000:]], 0)).max(2) > 12) & (z.max(2) > 0); c = z.shape[1] // 2; w = int(p * .45); k[:, :c - w] = 0; k[:, c + w:] = 0; y, x = np.nonzero(k); m = (x.min(), y.min(), x.max(), y.max()); m = (max(m[0] - 6, 0), max(m[1] - 6, 0), m[2] + 6, m[3] + 6)
    q = [x.crop(m).resize((3 * (m[2] - m[0]), 3 * (m[3] - m[1])), 1) for x in q]; r = Image.new('RGB', (sum(x.width for x in q) + 12, q[0].height)); x0 = 0
    for x in q: r.paste(x, (x0, 0)); x0 += x.width + 6
    rows.append(r)
o = Image.new('RGB', (max(r.width for r in rows), sum(r.height + 6 for r in rows))); y = 0
for r in rows: o.paste(r, (0, y)); y += r.height + 6
o.save(out); print(o.size)
