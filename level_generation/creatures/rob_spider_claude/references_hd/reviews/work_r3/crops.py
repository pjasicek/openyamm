import sys
from pathlib import Path

from PIL import Image

W = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/references_hd/reviews/work_r3')
# args: name x0 y0 x1 y1 scale out
name, x0, y0, x1, y1, scale, out = sys.argv[1:8]
im = Image.open(W / (name + '_magenta.png'))
c = im.crop((int(x0), int(y0), int(x1), int(y1)))
s = float(scale)
c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
c.save(W / out)
