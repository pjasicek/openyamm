from pathlib import Path
import numpy as np
from PIL import Image, ImageChops

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude/references_hd')
WORK = ROOT / 'reviews' / 'work_r3'


def leg_centre(al, y0, y1):
    rows = al[y0:y1] > 128
    xs = [np.nonzero(r)[0].mean() for r in rows if r.any()]
    return float(np.mean(xs))


for tier, d in [('A', ROOT), ('B', ROOT / 'tier_b'), ('C', ROOT / 'tier_c')]:
    left = Image.open(d / '03_left.png').convert('RGBA').transpose(Image.FLIP_LEFT_RIGHT)
    right = Image.open(d / '04_right.png').convert('RGBA')
    la = np.array(left)[..., 3]
    ra = np.array(right)[..., 3]
    # align by lower-leg centre (rows 1100-1350)
    dx = int(round(leg_centre(ra, 1100, 1350) - leg_centre(la, 1100, 1350)))
    left = ImageChops.offset(left, dx, 0)
    bg = Image.new('RGBA', right.size, (255, 255, 255, 255))
    l = np.array(Image.alpha_composite(bg, left).convert('RGB')).astype(np.float32)
    r = np.array(Image.alpha_composite(bg, right).convert('RGB')).astype(np.float32)
    # left-derived in red channel, right in cyan
    out = np.stack([l.mean(axis=2), r.mean(axis=2), r.mean(axis=2)], axis=2).astype(np.uint8)
    Image.fromarray(out).save(WORK / f'side_aligned_{tier}.png')
    print(tier, 'dx', dx)
