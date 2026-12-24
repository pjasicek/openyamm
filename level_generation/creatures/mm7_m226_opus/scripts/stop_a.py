"""Report pictures for STOP A: masters above, detailed and game mesh below; native views against the stance; silhouettes at 96 and 200 px. Writes review/stopA_*.png."""
from pathlib import Path
from PIL import Image
import numpy as np
from scipy import ndimage as nd
P = Path(__file__).resolve().parents[1]; R = P / 'review'; M = P.parent / 'mm7_m226_claude'; BG = (77, 82, 89)
def cells(f, n): i = Image.open(f).convert('RGB'); w = i.width // n; return [i.crop((k * w, 0, (k + 1) * w, i.height)) for k in range(n)]
def flat(f): i = Image.open(f).convert('RGBA'); b = Image.new('RGBA', i.size, (*BG, 255)); b.alpha_composite(i); return b.convert('RGB')
def row(ims, h): return [i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in ims]
def sheet(rows, out):
    cols = max(map(len, rows)); w = max(i.width for r in rows for i in r); im = Image.new('RGB', (w * cols, sum(max(i.height for i in r) for r in rows)), BG); y = 0
    for r in rows:
        for k, i in enumerate(r): im.paste(i, (k * w + (w - i.width) // 2, y))
        y += max(i.height for i in r)
    im.save(R / out); print(R / out, im.size)
crop = lambda f: [i.crop((round(i.width * .16), 0, round(i.width * .84), i.height)) for i in cells(R / f, 4)]
sheet([row([flat(M / 'references_hd' / f) for f in ('01_front.png', '04_right.png', '02_back.png', '00_three_quarter.png')], 800), row(crop('high_body.png'), 800), row(crop('low_body.png'), 800)], 'stopA_turnaround.png')
sheet([row([flat(M / 'references_head/00_front.png')], 640), row(cells(R / 'high_head.png', 4), 640), row(cells(R / 'low_head.png', 4), 640)], 'stopA_head.png')
nat = cells(R / 'inputs/native_views.png', 5); G = cells(R / 'st_native.png', 5); s = (550 / 1.70) * 1.84 / G[0].height; G = [i.resize((round(i.width * s), round(i.height * s)), Image.LANCZOS) for i in G]; sheet([nat, G], 'stopA_native.png')
def mask(i):
    c = np.asarray(i).astype(int); m = np.abs(c - np.median(c[:, :6].reshape(-1, 3), 0)).max(2) > 9; m[-22:] = False; m = nd.binary_closing(m, iterations=2); l, n = nd.label(m); z = nd.sum(m, l, range(1, n + 1)); m = np.isin(l, 1 + np.nonzero(z > 250)[0]); y, x = np.nonzero(m); return Image.fromarray(np.where(m, 20, 205).astype('u1')[y.min():y.max() + 1])
rows = []
for h in (200, 96): rows += [[mask(i).convert('RGB') for i in q] for q in (nat, G)]; rows[-2:] = [[i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in q] for q in rows[-2:]]
sheet(rows, 'stopA_silhouette.png')
