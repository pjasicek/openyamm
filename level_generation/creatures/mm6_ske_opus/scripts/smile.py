"""smile.py <out png>: the sprite's head and ours at the same pixel size (skull 25 px wide), enlarged. Ours: work/tmp/smile/v0..v2.png (clay.py, eye red, ground dark)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; K = 14; BG = (150, 156, 168)
N = [(f'skesta{i}', b) for i, b in ((0, None), (1, None), (2, None), (4, None))]
def head(n):
    s = Image.open(P.parent / f'mm6_ske/native/{n}.png').convert('RGBA'); s = s.crop(s.getbbox()); a = np.asarray(s); r = a[:44]; m = a[4:22, :, 3] > 0; x = np.flatnonzero(m.any(0)); c = int(x.mean()); o = Image.new('RGB', s.size, BG); o.paste(s, (0, 0), s); return o.crop((c - 24, -2, c + 24, 44))
top = [head(n) for n, _ in N]; low = []; f = sorted((P / 'work/tmp/smile').glob('v*.png'))
for q in f:
    i = Image.open(q).convert('RGB'); a = np.asarray(i).astype(int); m = np.abs(a - a[2, 2]).max(2) > 14; y = np.flatnonzero(m.sum(1) > 1)[0]; w = i.width; low.append((i, y))
W = len(top) * 48 * K; o = Image.new('RGB', (W, 3 * 46 * K), BG)
for i, t in enumerate(top): o.paste(t.resize((48 * K, 46 * K), 0), (i * 48 * K, 0))
for i, (s, y) in enumerate(low):                      # rendered with .27 m picture height; 1 px of the sprite = 5.663 mm
    k = .27 / s.height; px = .005663 / k; b = s.crop((0, y - int(2 * px), s.width, y + int(44 * px))); q = b.resize((round(b.width / px), 46), Image.BOX); x = (q.width - 48) // 2; q = q.crop((x, 0, x + 48, 46)); o.paste(q.resize((48 * K, 46 * K), 0), (i * 48 * K, 46 * K)); h = s.crop(((s.width - s.height) // 2, y - int(2 * px), (s.width + s.height) // 2, y - int(2 * px) + s.height)).resize((46 * K, 46 * K), Image.LANCZOS); o.paste(h, (i * 48 * K, 92 * K))
o.save(P / sys.argv[1]); print(P / sys.argv[1], o.size)
