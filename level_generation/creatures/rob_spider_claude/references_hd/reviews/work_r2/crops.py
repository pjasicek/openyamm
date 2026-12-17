import sys
from PIL import Image

base = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/references_hd/'
work = base + 'reviews/work_r2/'
# name, box, out, scale
jobs = [
    ('03_left', (300, 40, 1250, 560), 'crop03_top.png'),
    ('04_right', (300, 40, 1250, 560), 'crop04_top.png'),
    ('00_three_quarter', (350, 60, 1150, 520), 'crop00_body.png'),
    ('01_front', (350, 30, 1200, 520), 'crop01_body.png'),
    ('02_back', (350, 60, 1200, 520), 'crop02_body.png'),
]
for n, box, out in jobs:
    im = Image.open(base + n + '.png').convert('RGBA')
    bg = Image.new('RGBA', im.size, (200, 200, 200, 255))
    bg.alpha_composite(im)
    bg.crop(box).convert('RGB').save(work + out)
