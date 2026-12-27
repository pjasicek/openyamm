"""switches.py <out.png> <tag old> <tag new>: the level switches at the size where the game makes them (550, 220, 88 px), finer | coarser, old pair left and new pair right, front, side and blow; enlarged to one height."""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
D = Path(__file__).resolve().parents[2] / 'work/reduce/film'; out, a, b = sys.argv[1:]; H = 520; rows = []
for px, f, c in ((550, 0, 1), (220, 1, 2), (88, 2, 3)):
    r = []
    for v in ('sf', 'ss', 'ab'):
        for t in (a, b):
            ims = [Image.open(D / t / f'{v}_{px}_L{l}.png').convert('RGB') for l in (f, c)]; m = np.asarray(Image.open(D / t / f'{v}_{px}_L{f}_m.png').convert('RGB')).astype(int); z = m.reshape(-1, 3); z = z[z.max(1) > 0]; bg = np.median(np.r_[z[:3000], z[-3000:]], 0); q = np.argwhere((abs(m - bg).max(2) > 12) & (m.max(2) > 0)); y0, x0 = q.min(0) - 3; y1, x1 = q.max(0) + 4
            for i in ims: i = i.crop((x0, y0, x1, y1)); r.append((f'{v} {t}', i.resize((round(i.width * H / i.height), H), Image.LANCZOS)))
    o = Image.new('RGB', (sum(i.width + 4 for _, i in r), H + 14)); x = 0; d = ImageDraw.Draw(o)
    for n, (s, i) in enumerate(r): o.paste(i, (x, 14)); d.text((x + 2, 1), f'{s} L{(f, c)[n % 2]} {px}px', fill='yellow'); x += i.width + 4
    rows.append(o)
s = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows))); y = 0
for r in rows: s.paste(r, (0, y)); y += r.height
s.save(out); print(out, s.size)
