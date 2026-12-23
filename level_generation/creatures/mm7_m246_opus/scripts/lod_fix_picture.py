"""lod_fix_picture.py: review/lod_fix_before_after.png: belt, strap and boot tops on LOD2 and LOD3 before and after 23 December, frozen frames in the game (froz.py), LOD0 beside them."""
from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; F = ImageFont.truetype('DejaVuSans.ttf', 22); W = 480; rows = []
C = [('sprint', 'back', (300, 420, 540, 760)), ('sprint', 'front', (1080, 440, 1340, 800)), ('attack', 'back', (290, 430, 540, 780)), ('attack', 'side', (750, 440, 1010, 830)), ('death', 'side', (640, 460, 1000, 620)), ('death', 'head first', (380, 460, 600, 640))]
for t, n, b in C:
    h = round(W * (b[3] - b[1]) / (b[2] - b[0])); r = Image.new('RGB', (5 * (W + 4), h + 4))
    for i, (p, l, x) in enumerate([('fz', 0, ''), ('fz', 2, 'before'), ('fz_new', 2, 'after'), ('fz', 3, 'before'), ('fz_new', 3, 'after')]): im = Image.open(P / f'review/ingame/{p}_{t}_L{l}/01-close.png').convert('RGB').crop(b).resize((W, h), Image.LANCZOS); ImageDraw.Draw(im).text((8, 6), f'{t}, {n}, LOD{l} {x}', font=F, fill='yellow', stroke_width=2, stroke_fill='black'); r.paste(im, (i * (W + 4), 0))
    rows.append(r)
s = Image.new('RGB', (rows[0].width, sum(r.height for r in rows))); y = 0
for r in rows: s.paste(r, (0, y)); y += r.height
s.save(P / 'review/lod_fix_before_after.png'); print(s.size)
