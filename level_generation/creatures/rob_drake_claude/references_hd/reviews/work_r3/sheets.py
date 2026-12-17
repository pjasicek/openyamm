import sys
from pathlib import Path

from PIL import Image

# sheets.py work_dir set... : each standing_views on grey, stacked, width 2400
N = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native')
work = Path(sys.argv[1])
for s in sys.argv[2:]:
    im = Image.open(N / s / 'standing_views.png').convert('RGBA')
    sc = 2400 / im.width
    im = im.resize((2400, int(im.height * sc)), Image.NEAREST)
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    bg.convert('RGB').save(work / f'sv_{s}.png')
