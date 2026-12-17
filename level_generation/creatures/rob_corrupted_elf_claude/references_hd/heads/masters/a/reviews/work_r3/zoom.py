import sys
from pathlib import Path

from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads')
OUT = ROOT / 'masters/a/reviews/work_r3'

# usage: zoom.py out_name src_path x0 y0 x1 y1 scale [src_path2 ...] (same crop from every source, side by side)
name = sys.argv[1]
x0, y0, x1, y1 = (int(s) for s in sys.argv[3:7])
scale = float(sys.argv[7])
srcs = [sys.argv[2]] + sys.argv[8:]
tiles = []
for s in srcs:
    im = Image.open(s).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    c = bg.convert('RGB').crop((x0, y0, x1, y1))
    c = c.resize((int(c.width * scale), int(c.height * scale)), Image.LANCZOS)
    tiles.append(c)
w = sum(t.width for t in tiles) + 10 * (len(tiles) - 1)
sheet = Image.new('RGB', (w, tiles[0].height), (30, 30, 30))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.width + 10
sheet.save(OUT / f'zoom_{name}.png')
