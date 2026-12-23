"""STOP A sheets from the clay views: the turnaround under the master, the heads under theirs."""
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; R = P / 'review'
def cells(f, n): im = Image.open(R / f).convert('RGB'); w = im.width // n; return [im.crop((k * w, 0, k * w + w, im.height)) for k in range(n)]
def fit(im, w, h): s = min(w / im.width, h / im.height); q = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS); o = Image.new('RGB', (w, h), (14, 14, 16)); o.paste(q, ((w - q.width) // 2, (h - q.height) // 2)); return o
def sheet(out, rows, w, h):
    o = Image.new('RGB', (w * max(len(r) for _, r in rows), h * len(rows))); d = ImageDraw.Draw(o)
    for y, (t, r) in enumerate(rows): [o.paste(fit(im, w, h), (x * w, y * h)) for x, im in enumerate(r)]; d.text((8, y * h + 6), t, fill=(255, 255, 150))
    o.save(R / out); print(R / out, o.size)
M = lambda d, *n: [Image.open(P / d / f).convert('RGB') for x in n for f in [next(p.name for p in sorted((P / d).glob(x + '*.png')))]]
f, tq, l = cells('low.png', 3); b, tr, r = cells('low2.png', 3); F, TQ, L = cells('high.png', 3); B, TR, RR = cells('high2.png', 3)
sheet('stopA_turnaround.png', [('HD master', M('references_hd', '01', '03', '02', '00')), ('detailed surface (baked later)', [F, L, B, TR]), ('game mesh', [f, l, b, tr])], 640, 640)
h = cells('low_head.png', 4); H = cells('high_head.png', 4); sheet('stopA_heads.png', [('HD master', M('references_head', '00', '01', '02')), ('detailed surface', H[:3]), ('game mesh', h[:3])], 700, 640)
