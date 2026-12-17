import numpy as np
from PIL import Image, ImageFilter

BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
C = A + 'tier_c/'
WORK = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212/work_r2/'

b = Image.open(BASE + '01_front.png').convert('RGB')
e = np.array(b.convert('L').filter(ImageFilter.FIND_EDGES)) > 25
out = []
for name, d, box in (('A', A, (460, 430, 620, 590)), ('C', C, (460, 430, 620, 590)),
                     ('A', A, (640, 430, 800, 590)), ('C', C, (640, 430, 800, 590))):
    p = np.array(Image.open(d + '01_front.png').convert('RGB'))
    p[e] = (0, 255, 0)
    bb = np.array(b).copy()
    bb[e] = (255, 0, 255)
    pc = Image.fromarray(p).crop(box).resize((480, 480), Image.NEAREST)
    bc = Image.fromarray(bb).crop(box).resize((480, 480), Image.NEAREST)
    out += [bc, pc]
sheet = Image.new('RGB', (480 * 4, 960))
for i, im in enumerate(out):
    sheet.paste(im, ((i % 4) * 480, (i // 4) * 480))
sheet.save(WORK + 'rimzoom.png')
