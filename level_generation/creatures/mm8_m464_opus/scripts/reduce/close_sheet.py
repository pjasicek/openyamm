"""close_sheet.py <film folder of --close> <old> <new> <out.png>: old left, new right, one row per detail, with the mean difference of the two pictures"""
import json, sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
D = Path(sys.argv[1]); J = json.loads((D / 'info.json').read_text()); I = J['info']; views = list(dict.fromkeys(x['view'] for x in I)); W, H = 640, 480; C = 2; rows = (len(views) + C - 1) // C; o = Image.new('RGB', (C * (2 * W + 16), rows * (H + 6)))
def load(v, n): i = next(x['shot'] for x in I if x['variant'] == v and x['view'] == n); return Image.open(D / 'shots' / f"{i + 1:02d}-{J['shots'][i]}.png").convert('RGB')
for k, n in enumerate(views):
    a, b = load(sys.argv[2], n), load(sys.argv[3], n); d = np.abs(np.asarray(a).astype(int) - np.asarray(b)).max(-1)
    for j, q in enumerate((a, b)): o.paste(q.crop((400, 150, 1200, 750)).resize((W, H), 1), (k % C * (2 * W + 16) + j * (W + 4), k // C * (H + 6)))
    ImageDraw.Draw(o).text((k % C * (2 * W + 16) + 4, k // C * (H + 6) + 4), f'{n}: {sys.argv[2]} | {sys.argv[3]}   pixels over 40: {(d > 40).mean() * 100:.2f} %', fill=(255, 255, 0))
o.save(sys.argv[4]); print(sys.argv[4], o.size)
