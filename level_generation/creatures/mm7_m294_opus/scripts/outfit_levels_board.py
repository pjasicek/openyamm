"""outfit_levels_board.py <shot prefix> <out.png>: LOD0-3 beside each other: legs near (forced level), then the whole figure at the distance where the level changes (shoot.sh <prefix> near0 near1 near2 near3, MOUNT set)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; G = P / 'review/ingame'; F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 24); q, out = sys.argv[1:3]
def cut(l, n, b, w, h, t): im = Image.open(G / f'{q}_near{l}/{n}.png').convert('RGB').crop(b).resize((w, h), Image.NEAREST if w / (b[2] - b[0]) > 3 else Image.LANCZOS); ImageDraw.Draw(im).text((8, 6), t, font=F, fill=(255, 235, 140), stroke_width=2, stroke_fill=(0, 0, 0)); return im
A = [cut(l, '13-all', (650, 340, 900, 810), 500, 940, f'LOD{l}, near (forced)') for l in range(4)]
B = [cut(l, n, b, 500, 500, f'LOD{l} at {d}') for l, n, b, d in ((0, '14-play', (670, 330, 930, 590 + 80), 580), (1, '14-play', (670, 330, 930, 670), 580), (1, '15-far1', (710, 370, 890, 550), 1170), (2, '15-far1', (710, 370, 890, 550), 1170))]
C = [cut(l, n, b, 500, 500, f'LOD{l} at {d}') for l, n, b, d in ((1, '17-far3', (730, 390, 870, 530), 1770), (2, '17-far3', (730, 390, 870, 530), 1770), (2, '18-far4', (740, 400, 860, 520), 2120), (3, '18-far4', (740, 400, 860, 520), 2120))]
o = Image.new('RGB', (2000, 1940))
for y, r in ((0, A), (940, B), (1440, C)): [o.paste(c, (500 * i, y)) for i, c in enumerate(r)]
o.save(out); print(out, o.size)
