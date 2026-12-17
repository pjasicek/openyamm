import sys
from pathlib import Path
from PIL import Image

root = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_bear_claude/references_hd')
work = root / 'reviews' / 'work_r3'
name, x0, y0, x1, y1, scale, out = sys.argv[1], *map(int, sys.argv[2:7]), sys.argv[7]
im = Image.open(root / f'{name}.png').convert('RGBA').crop((x0, y0, x1, y1))
bg = Image.new('RGBA', im.size, (150, 150, 150, 255))
bg.alpha_composite(im)
bg.resize((im.width * scale, im.height * scale), Image.LANCZOS).convert('RGB').save(work / out)
