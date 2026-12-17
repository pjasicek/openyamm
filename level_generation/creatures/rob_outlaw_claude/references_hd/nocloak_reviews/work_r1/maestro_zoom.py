import sys
from pathlib import Path

from PIL import Image

NATIVE = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native')
WORK = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd/nocloak_reviews/work_r1')

# usage: maestro_zoom.py <set> <x0> <y0> <x1> <y1> <scale> <name>
s = sys.argv[1]
box = tuple(int(v) for v in sys.argv[2:6])
scale = int(sys.argv[6])
name = sys.argv[7]
im = Image.open(NATIVE / s / 'standing_views.png').convert('RGBA')
bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
bg.alpha_composite(im)
c = bg.crop(box)
c = c.resize((c.width * scale, c.height * scale), Image.NEAREST)
c.convert('RGB').save(WORK / f'maestro_{name}.png')
print(im.size, WORK / f'maestro_{name}.png')
