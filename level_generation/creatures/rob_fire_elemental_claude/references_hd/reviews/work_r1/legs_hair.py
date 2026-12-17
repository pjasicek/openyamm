"""Leg gap rows and hair lean for tier A front/back."""
import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude/references_hd'
WORK = ROOT + '/reviews/work_r1'

for view in ('01_front', '02_back'):
    a = np.array(Image.open(f'{ROOT}/{view}.png'))[..., 3] >= 128
    print(view)
    for y in range(880, 1480, 20):
        row = a[y, 380:650]
        xs = np.nonzero(row)[0]
        if len(xs) == 0:
            continue
        span = xs.max() - xs.min() + 1
        gap = span - len(xs)
        print(f'  y{y}: body x{380 + xs.min()}-{380 + xs.max()} gap px {gap}')
    # hair lean: centroid x of top rows relative to the neck centre
    neck_y = 420
    neck = np.nonzero(a[neck_y])[0]
    neck_c = (neck.min() + neck.max()) / 2
    for y0, y1 in ((16, 120), (120, 220), (220, 320)):
        ys, xs = np.nonzero(a[y0:y1])
        print(f'  hair rows {y0}-{y1}: centroid x {xs.mean():.0f} (neck centre {neck_c:.0f}, offset {xs.mean() - neck_c:+.0f})')

# crop hands and feet of tier A front at full size for the finger count
im = Image.open(f'{ROOT}/01_front.png').convert('RGBA')
bg = Image.new('RGBA', im.size, (235, 235, 235, 255))
comp = Image.alpha_composite(bg, im)
hands = Image.new('RGB', (520, 260))
hands.paste(comp.crop((150, 730, 410, 990)).convert('RGB'), (0, 0))
hands.paste(comp.crop((610, 730, 870, 990)).convert('RGB'), (260, 0))
hands.resize((1040, 520)).save(f'{WORK}/A_front_hands.png')
for name in ('02_back', '00_three_quarter'):
    im = Image.open(f'{ROOT}/{name}.png').convert('RGBA')
    comp = Image.alpha_composite(Image.new('RGBA', im.size, (235, 235, 235, 255)), im)
    hands = Image.new('RGB', (520, 260))
    if name == '02_back':
        boxes = ((150, 720, 410, 980), (610, 720, 870, 980))
    else:
        boxes = ((190, 700, 450, 960), (600, 700, 860, 960))
    hands.paste(comp.crop(boxes[0]).convert('RGB'), (0, 0))
    hands.paste(comp.crop(boxes[1]).convert('RGB'), (260, 0))
    hands.resize((1040, 520)).save(f'{WORK}/A_{name}_hands.png')
