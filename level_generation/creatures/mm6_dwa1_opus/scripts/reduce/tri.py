"""tri.py <level> <px> <enlarge> <sheet.png> <view,view,...> <tag> <tag>...: the same views of several films side by side, enlarged. Crop from the outlines of all."""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
D = Path(__file__).resolve().parents[2] / 'work/reduce/film'; l, px, k, out, vs, *tags = sys.argv[1:]; l, k = int(l), float(k); rows = []; W = int(__import__('os').environ.get('WIDE', 2000))
for v in vs.split(','):
    p_ = {'1': 825, '2': 330, '3': 132}[str(l)] if v == 'dd' else px; M = [np.asarray(Image.open(D / t / f'{v}_{p_}_L{l}_m.png').convert('RGB')).astype(int) for t in tags]; m = np.zeros(M[0].shape[:2], bool)
    for x in M: z = x.reshape(-1, 3); z = z[z.max(1) > 0]; bg = np.median(np.r_[z[:3000], z[-3000:]], 0); m |= (np.abs(x - bg).max(2) > 12) & (x.max(2) > 0)
    e = np.argwhere(m); (a, b), (c, d) = np.maximum(e.min(0) - 3, 0), e.max(0) + 4; P_ = [Image.open(D / t / f'{v}_{p_}_L{l}.png').convert('RGB').crop((b, a, d, c)) for t in tags]; w, h = [int(x * k) for x in P_[0].size]; r = Image.new('RGB', (len(tags) * (w + 6), h + 14), (30, 30, 34)); dr = ImageDraw.Draw(r)
    for i, (p, t) in enumerate(zip(P_, tags)): r.paste(p.resize((w, h), Image.LANCZOS), (i * (w + 6), 14)); dr.text((i * (w + 6) + 2, 1), f'{v} {t} LOD{l}', fill='white')
    rows.append(r)
x = y = hh = 0; pl = []
for r in rows:
    if x + r.width > W and x: x = 0; y += hh + 4; hh = 0
    pl.append((r, x, y)); x += r.width + 14; hh = max(hh, r.height)
o = Image.new('RGB', (max(p[1] + p[0].width for p in pl), y + hh), (20, 20, 22)); [o.paste(r, (x, y)) for r, x, y in pl]; o.save(out); print(out, o.size)
