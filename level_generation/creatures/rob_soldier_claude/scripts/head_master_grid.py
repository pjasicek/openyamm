"""Row-ruled sheet of a head master set (four views side by side, a line and label every 50 rows) to read the dome,
brim and coif rows per view. Usage: head_master_grid.py <masters dir> <out png>"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

D, OUT = Path(sys.argv[1]), sys.argv[2]
tiles = []
for name in ('01_front', '02_back', '03_left', '04_right'):
    m = Image.open(D / f'{name}.png').convert('RGBA')
    bg = Image.new('RGBA', m.size, (90, 120, 90, 255))
    bg.alpha_composite(m)
    d = ImageDraw.Draw(bg)
    for y in range(0, m.height, 50):
        d.line([(0, y), (m.width, y)], fill=(255, 0, 0, 255) if y % 100 == 0 else (255, 200, 0, 255), width=1)
        d.text((4, y + 2), str(y), fill=(255, 255, 0, 255))
    d.text((m.width // 2, 4), name, fill=(255, 255, 255, 255))
    tiles.append(bg.convert('RGB'))
w, h = tiles[0].size
sheet = Image.new('RGB', (4 * w, h))
for i, t in enumerate(tiles):
    sheet.paste(t, (i * w, 0))
sheet.resize((sheet.width * 2 // 5, h * 2 // 5)).save(OUT)
print('WROTE', OUT)
