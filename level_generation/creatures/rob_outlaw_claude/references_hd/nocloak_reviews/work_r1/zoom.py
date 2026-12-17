import sys
from pathlib import Path

from PIL import Image

WORK = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd/nocloak_reviews/work_r1')

# usage: zoom.py <view> <x0> <y0> <x1> <y1> <scale> <name> tiers...
view = sys.argv[1]
box = tuple(int(v) for v in sys.argv[2:6])
scale = float(sys.argv[6])
name = sys.argv[7]
tiers = sys.argv[8:]
crops = []
for tier in tiers:
    im = Image.open(WORK / f'{view}_{tier}_grey.png').crop(box)
    im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    crops.append(im)
w = sum(c.width for c in crops) + 8 * (len(crops) - 1)
h = max(c.height for c in crops)
out = Image.new('RGB', (w, h), (40, 40, 40))
x = 0
for c in crops:
    out.paste(c, (x, 0))
    x += c.width + 8
out.save(WORK / f'zoom_{name}.png')
print(WORK / f'zoom_{name}.png', out.size)
