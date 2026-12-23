"""shadow_sheet.py <film folder> <old> <new> <out.png> [half width px of the crop]: pictures taken with shadows on, old left, new right, ground included, and the share of pixels that differ outside the figure"""
import json, sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
D = Path(sys.argv[1]); J = json.loads((D / 'info.json').read_text()); I = J['info']; r = int(sys.argv[5]) if len(sys.argv) > 5 else 400; K = list(dict.fromkeys((x['pose'], x['view']) for x in I)); W = 480; H = int(W * .75); o = Image.new('RGB', (3 * (2 * W + 14), (len(K) + 2) // 3 * (H + 6)))
def load(v, k): i = next(x['shot'] for x in I if x['variant'] == v and (x['pose'], x['view']) == k); return Image.open(D / 'shots' / f"{i + 1:02d}-{J['shots'][i]}.png").convert('RGB')
for n, k in enumerate(K):
    a, b = load(sys.argv[2], k), load(sys.argv[3], k); d = np.abs(np.asarray(a).astype(int) - np.asarray(b)).max(-1); x, y = n % 3 * (2 * W + 14), n // 3 * (H + 6); h = int(r * .75); cy = min(max(500, h), 900 - h)
    for j, q in enumerate((a, b)): o.paste(q.crop((800 - r, cy - h, 800 + r, cy + h)).resize((W, H), 1 if r > 240 else 0), (x + j * (W + 4), y))
    ImageDraw.Draw(o).text((x + 4, y + 4), f'{k[0]} {k[1]}: {sys.argv[2]} | {sys.argv[3]}  over 40: {(d > 40).mean() * 100:.2f} %', fill=(255, 255, 0))
o.save(sys.argv[4]); print(sys.argv[4], o.size)
