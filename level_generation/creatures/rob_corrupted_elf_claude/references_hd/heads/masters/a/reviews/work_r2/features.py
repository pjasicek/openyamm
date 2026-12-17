from pathlib import Path
from PIL import Image, ImageDraw
import sys

PROJ = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads')
MAST = PROJ / 'masters/a/head'
BASE = PROJ / 'masters/a/base'
OUT = PROJ / 'masters/a/reviews/work_r2'

view = sys.argv[1]
x0, y0, x1, y1 = (int(v) for v in sys.argv[2:6])
scale = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
tiles = []
for src in (MAST, BASE):
    im = Image.open(src / f'{view}.png').convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    c = bg.crop((x0, y0, x1, y1)).convert('RGB')
    d = ImageDraw.Draw(c)
    for y in range((y0 // 20 + 1) * 20, y1, 20):
        col = (255, 0, 0) if y % 100 == 0 else (0, 255, 255)
        d.line([(0, y - y0), (8 if y % 100 else 20, y - y0)], fill=col)
        if y % 100 == 0:
            d.text((22, y - y0 - 6), str(y), fill=col)
    for x in range((x0 // 20 + 1) * 20, x1, 20):
        col = (255, 0, 0) if x % 100 == 0 else (0, 255, 255)
        d.line([(x - x0, 0), (x - x0, 8 if x % 100 else 20)], fill=col)
        if x % 100 == 0:
            d.text((x - x0 + 2, 22), str(x), fill=col)
    if scale != 1.0:
        c = c.resize((int(c.width * scale), int(c.height * scale)), Image.LANCZOS)
    tiles.append(c)
sheet = Image.new('RGB', (tiles[0].width * 2 + 10, tiles[0].height), (0, 0, 0))
sheet.paste(tiles[0], (0, 0))
sheet.paste(tiles[1], (tiles[0].width + 10, 0))
sheet.save(OUT / f'feat_{view}_{x0}_{y0}.png')
print(OUT / f'feat_{view}_{x0}_{y0}.png')
