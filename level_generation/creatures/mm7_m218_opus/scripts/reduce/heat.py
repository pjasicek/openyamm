"""heat.py <old> <new> <level> <out.png> [views]: per view: old, new, step to the level above of old and of new (x4 brighter)"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image
a, b, l, out = sys.argv[1:5]; l = int(l); D = Path(__file__).resolve().parents[2] / 'work/reduce/film'; vs = sys.argv[5].split(',') if len(sys.argv) > 5 else ['sf', 'ss', 'ab']; rows = []
for v in vs:
    px = {1: (550, 825), 2: (220, 330), 3: (88, 132)}[l][v == 'dd']; L = lambda t, k: np.asarray(Image.open(D / t / f'{v}_{px}_L{k}.png').convert('RGB')).astype(float); A, A0, B, B0 = L(a, l), L(a, l - 1), L(b, l), L(b, l - 1); m = np.asarray(Image.open(D / a / f'{v}_{px}_L{l}_m.png').convert('RGB')).astype(float); w = np.argwhere(np.abs(m - np.median(m[m.max(2) > 0], 0)).max(1 + 1) > 12); y0, x0 = np.maximum(w.min(0) - 6, 0); y1, x1 = w.max(0) + 6
    r = np.hstack([q[y0:y1, x0:x1] for q in (A, B, np.clip(4 * np.abs(A - A0), 0, 255), np.clip(4 * np.abs(B - B0), 0, 255))]).astype('u1'); rows.append(Image.fromarray(r))
    h = np.abs(B - B0).mean(2) - np.abs(A - A0).mean(2); print(v, 'extra step, share by height tenths', np.round([100 * s.sum() / h[y0:y1, x0:x1].sum() for s in np.array_split(h[y0:y1, x0:x1], 10)], 0))
k = {1: 1, 2: 2, 3: 4}[l]; rows = [r.resize((r.width * k, r.height * k), 0) for r in rows]; o = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows))); y = 0
for r in rows: o.paste(r, (0, y)); y += r.height
o.save(out); print(o.size)
