import sys
from pathlib import Path
from PIL import Image
import numpy as np

R = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_zombie_claude/references_hd')
W = R / 'reviews/work_r2'
BASE = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_claude/references_hd')


def flat(src, dst, bg=(128, 128, 128)):
    im = Image.open(src).convert('RGBA')
    b = Image.new('RGBA', im.size, bg + (255,))
    b.alpha_composite(im)
    b.convert('RGB').save(dst)


for f in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    flat(R / f'{f}.png', W / f'm_{f}.png')
    if f != '00_three_quarter':
        flat(R / 'unconformed' / f'{f}.png', W / f'u_{f}.png')
    flat(BASE / f'{f}.png', W / f'b_{f}.png')
for part, views in [('part_shirt', ['00_three_quarter', '01_front', '02_back']),
                    ('part_helmet', ['00_three_quarter', '01_front', '03_left']),
                    ('part_boot', ['00_three_quarter', '01_front', '03_left']),
                    ('prop_pickaxe', ['00_three_quarter', '01_face', '02_edge'])]:
    ims = []
    for v in views:
        im = Image.open(R / part / f'{v}.png').convert('RGBA')
        b = Image.new('RGBA', im.size, (128, 128, 128, 255))
        b.alpha_composite(im)
        ims.append(b.convert('RGB'))
    sheet = Image.new('RGB', (1024 * len(ims), 1536))
    for i, im in enumerate(ims):
        sheet.paste(im, (1024 * i, 0))
    sheet.save(W / f'{part}_sheet.png')

# alpha stats
for f in sorted(R.glob('0*.png')):
    a = np.array(Image.open(f).convert('RGBA'))[..., 3]
    vals = np.unique(a)
    semi = ((a > 0) & (a < 255)).sum()
    edge = [a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max()]
    print(f.name, 'opaque', (a == 255).sum(), 'semi', semi, 'nvals', len(vals), 'edges', edge)
    ys, xs = np.nonzero(a)
    print('  bbox', xs.min(), ys.min(), xs.max(), ys.max())
for part in ['part_shirt', 'part_helmet', 'part_boot', 'prop_pickaxe']:
    for f in sorted((R / part).glob('0*.png')):
        a = np.array(Image.open(f).convert('RGBA'))[..., 3]
        ys, xs = np.nonzero(a > 8)
        print(part, f.name, 'bbox', xs.min(), ys.min(), xs.max(), ys.max(), 'semi', ((a > 0) & (a < 255)).sum())
