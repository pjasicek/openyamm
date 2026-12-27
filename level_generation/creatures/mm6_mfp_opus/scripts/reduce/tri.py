"""tri.py <level> <px> <enlarge> <sheet.png> <view,view,...> <tag> <tag>...: the same views of several films side by side, shown size and enlarged; first column: the level above of the first tag"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
D = Path(__file__).resolve().parents[2] / "work/reduce/film"; l, px, k, out, vs, *tags = sys.argv[1:]; l, px, k = int(l), int(px), int(k); rows = []
for v in vs.split(','):
    src = [(tags[0], l - 1)] + [(t, l) for t in tags]; M = [np.asarray(Image.open(D / t / f'{v}_{px}_L{q}_m.png').convert('RGB')).astype(int) for t, q in src]; m = np.zeros(M[0].shape[:2], bool)
    for x in M: bg = np.median(x.reshape(-1, 3)[x.reshape(-1, 3).max(1) > 0][:3000], 0); m |= (np.abs(x - bg).max(2) > 12) & (x.max(2) > 0)
    e = np.argwhere(m); (a, b), (c, d) = np.maximum(e.min(0) - 3, 0), e.max(0) + 4; P_ = [Image.open(D / t / f'{v}_{px}_L{q}.png').convert('RGB').crop((b, a, d, c)) for t, q in src]; w, h = P_[0].size; r = Image.new('RGB', (len(src) * (w * k + 6), h * k + 14), (30, 30, 34)); dr = ImageDraw.Draw(r)
    for i, (p, (t, q)) in enumerate(zip(P_, src)): r.paste(p.resize((w * k, h * k), Image.LANCZOS), (i * (w * k + 6), 14)); dr.text((i * (w * k + 6) + 2, 1), f'{v} {t} LOD{q}', fill='white')
    rows.append(r)
W = 2400; x = y = hh = 0; pl = []
for r in rows:
    if x + r.width > W and x: x = 0; y += hh + 4; hh = 0
    pl.append((r, x, y)); x += r.width + 14; hh = max(hh, r.height)
o = Image.new('RGB', (max(p[1] + p[0].width for p in pl), y + hh), (20, 20, 22)); [o.paste(r, (x, y)) for r, x, y in pl]; o.save(out); print(out, o.size)
