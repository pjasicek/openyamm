import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; H = 760; M = 20; rows = []
def crop(f):
    a = np.asarray(Image.open(f).convert('RGB')).astype(int); m = np.abs(a - a[2, 2]).max(2) > 14; y = np.flatnonzero(m.sum(1) > 1); x = np.flatnonzero(m.sum(0) > 1); return Image.fromarray(a[y[0]:y[-1] + 1, x[0]:x[-1] + 1].astype('uint8'))
def nat(i): s = Image.open(P.parent / f'mm6_ske/native/skesta{i}.png').convert('RGBA'); s = s.crop(s.getbbox()); o = Image.new('RGB', s.size, (150, 156, 168)); o.paste(s, (0, 0), s); return o
for f in (nat, lambda i: crop(P / f'work/tmp/cmp/new/v{i}.png'), lambda i: crop(P / f'work/tmp/cmp/old/v{i}.png')):
    q = [f(i) for i in range(5)]; rows.append([s.resize((round(s.width * H / s.height), H), Image.NEAREST if s.height < 400 else Image.LANCZOS) for s in q])
w = [max(r[i].width for r in rows) + M for i in range(5)]; o = Image.new('RGB', (sum(w), (H + M) * 3), (150, 156, 168)); d = ImageDraw.Draw(o)
for j, (r, t) in enumerate(zip(rows, ('sprite', 'new game mesh', 'installed'))):
    x = 0
    for i, s in enumerate(r): o.paste(s, (x + (w[i] - s.width) // 2, j * (H + M))); x += w[i]
    d.text((4, j * (H + M) + 4), t, fill=(0, 0, 0))
o.save(sys.argv[1]); print(sys.argv[1], o.size)
