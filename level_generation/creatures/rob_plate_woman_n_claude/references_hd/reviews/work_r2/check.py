import sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude/references_hd')
NATIVE = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native')
OUT = ROOT / 'reviews' / 'work_r2'

views = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
tiers = {'A': ROOT, 'B': ROOT / 'tier_b', 'C': ROOT / 'tier_c'}

# alpha / bbox stats
for t, d in tiers.items():
    for v in views:
        im = Image.open(d / f'{v}.png').convert('RGBA')
        a = np.array(im)[:, :, 3]
        rgb = np.array(im)[:, :, :3]
        ys, xs = np.nonzero(a > 16)
        semi = np.count_nonzero((a > 0) & (a < 255))
        zero_rgb_under0 = np.count_nonzero((a == 0) & (rgb.sum(axis=2) > 0))
        print(f'{t} {v}: bbox x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()} '
              f'h {ys.max()-ys.min()} cover {np.count_nonzero(a>16)/a.size:.3f} semi {semi} rgb_under_a0 {zero_rgb_under0} '
              f'corner_a {a[0,0]},{a[-1,-1]}')

# overlays of A vs B, A vs C alpha masks
for v in views:
    ma = np.array(Image.open(tiers['A'] / f'{v}.png').convert('RGBA'))[:, :, 3] > 128
    for t in ('B', 'C'):
        mt = np.array(Image.open(tiers[t] / f'{v}.png').convert('RGBA'))[:, :, 3] > 128
        img = np.zeros(ma.shape + (3,), np.uint8)
        img[ma & mt] = (200, 200, 200)
        img[ma & ~mt] = (255, 60, 60)
        img[~ma & mt] = (60, 160, 255)
        iou = np.count_nonzero(ma & mt) / np.count_nonzero(ma | mt)
        print(f'overlay A vs {t} {v}: IoU {iou:.3f}')
        Image.fromarray(img).resize((512, 768)).save(OUT / f'ov_A{t}_{v}.png')

# composite on grey for viewing
for t, d in tiers.items():
    ims = []
    for v in views:
        im = Image.open(d / f'{v}.png').convert('RGBA')
        bg = Image.new('RGBA', im.size, (128, 140, 128, 255))
        bg.alpha_composite(im)
        ims.append(bg.convert('RGB').resize((512, 768)))
    sheet = Image.new('RGB', (512 * 5, 768))
    for i, im in enumerate(ims):
        sheet.paste(im, (512 * i, 0))
    sheet.save(OUT / f'sheet_{t}.png')

# native upscales
for s in ('xm1055', 'xm1056', 'xm1057'):
    for f in ('standing_views', 'attack_front'):
        im = Image.open(NATIVE / s / f'{f}.png').convert('RGBA')
        bg = Image.new('RGBA', im.size, (128, 140, 128, 255))
        bg.alpha_composite(im)
        w, h = im.size
        bg.convert('RGB').resize((w * 2, h * 2), Image.LANCZOS).save(OUT / f'{s}_{f}_x2.png')
