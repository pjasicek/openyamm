import numpy as np
from PIL import Image

NEW = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_cerberus_claude/references_hd/'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_hound_claude/references_hd/'
OUT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_cerberus_claude/references_hd/reviews/work_r2/'

CROPS = [
    ('01_front.png', (560, 0, 980, 420), 'front_head'),
    ('00_three_quarter.png', (60, 20, 560, 460), 'tq_head'),
    ('00_three_quarter.png', (1000, 380, 1500, 620), 'tq_tail'),
    ('02_back.png', (480, 0, 1060, 420), 'back_head'),
    ('03_left.png', (0, 60, 520, 480), 'left_head'),
    ('04_right.png', (1016, 100, 1536, 500), 'right_head'),
]


def comp(path, box):
    a = np.array(Image.open(path).convert('RGBA')).astype(float)
    al = a[..., 3:4] / 255.0
    g = a[..., :3] * al + np.array([200, 200, 200]) * (1 - al)
    return Image.fromarray(g.astype(np.uint8)).crop(box)


for v, box, name in CROPS:
    n = comp(NEW + v, box)
    b = comp(BASE + v, box)
    w, h = n.size
    sheet = Image.new('RGB', (w * 2 + 10, h), (255, 255, 255))
    sheet.paste(b, (0, 0))
    sheet.paste(n, (w + 10, 0))
    sheet = sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST) if w < 400 else sheet
    sheet.save(OUT + 'crop_' + name + '.png')
