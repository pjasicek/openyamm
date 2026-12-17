from pathlib import Path
from PIL import Image
import numpy as np

NAT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native/xm1049/stand')
OUT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads/'
           'masters/a/reviews/work_r2')
# hand-picked head boxes (x0, y0, x1, y1) per frame, covering head to upper back
boxes = {0: (35, 0, 110, 90), 1: (55, 0, 130, 90), 2: (40, 0, 125, 90), 3: (10, 0, 100, 90), 4: (30, 0, 115, 90)}
tiles = []
for i, box in boxes.items():
    im = Image.open(NAT / f'xm1049sa{i}.png').convert('RGBA')
    a = np.array(im)[:, :, 3]
    ys, xs = np.nonzero(a[:40] > 0)
    print(i, 'top rows x range', xs.min(), xs.max())
    crop = im.crop(box)
    bg = Image.new('RGBA', crop.size, (128, 128, 128, 255))
    bg.alpha_composite(crop)
    tiles.append(bg.resize((bg.width * 7, bg.height * 7), Image.NEAREST))
W = sum(t.width for t in tiles) + 10 * len(tiles)
sheet = Image.new('RGB', (W, tiles[0].height), (60, 60, 60))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.width + 10
sheet.save(OUT / 'maestro_heads_tight.png')
