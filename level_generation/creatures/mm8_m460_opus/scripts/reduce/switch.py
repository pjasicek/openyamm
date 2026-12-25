"""switch.py <tag> <out.png> [views]: what a level switch changes: the level above and the level itself at the size where the game switches, from film/<tag>; shown size and enlarged"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
D = Path(__file__).resolve().parents[2] / 'work/reduce/film' / sys.argv[1]; V = sys.argv[3:] or ['sf', 'sb', 'st', 'cs', 'rs', 'dd']; rows = []
def cut(v, px, l): return Image.open(D / f'{v}_{px}_L{l}.png').convert('RGB'), np.asarray(Image.open(D / f'{v}_{px}_L{l}_m.png').convert('RGB')).astype(int)
for v in V:
    r = []
    for l, k in ((1, 1), (2, 2), (3, 4)):
        px = sorted({int(f.name.split('_')[1]) for f in D.glob(f'{v}_*_L{l}.png') if (D / f.name.replace(f'_L{l}', f'_L{l - 1}')).exists()})[0]; a, b = cut(v, px, l - 1), cut(v, px, l); m = np.zeros(a[1].shape[:2], bool)
        for q in (a, b): z = q[1].reshape(-1, 3); z = z[z.max(1) > 0]; m |= (abs(q[1] - np.median(np.r_[z[:3000], z[-3000:]], 0)).max(2) > 12) & (q[1].max(2) > 0)
        c = m.shape[1] // 2; m[:, :max(0, c - px)] = 0; m[:, c + px:] = 0; y, x = np.where(m); bx = (max(0, x.min() - 4), max(0, y.min() - 4), x.max() + 5, y.max() + 5)
        for lv, q in ((l - 1, a), (l, b)): i = q[0].crop(bx); w = Image.new('RGB', (i.width * k, i.height * k + 14), (20, 20, 24)); w.paste(i.resize((i.width * k, i.height * k), 0), (0, 14)); ImageDraw.Draw(w).text((2, 1), f'{v} LOD{lv} at {px}', fill=(255, 255, 0)); r += [i, w]
    h = max(i.height for i in r); o = Image.new('RGB', (sum(i.width + 6 for i in r), h + 8), (20, 20, 24)); x = 0
    for i in r: o.paste(i, (x, 0)); x += i.width + 6
    rows.append(o)
o = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows)), (20, 20, 24)); y = 0
for r in rows: o.paste(r, (0, y)); y += r.height
o.save(sys.argv[2]); print(sys.argv[2], o.size)
