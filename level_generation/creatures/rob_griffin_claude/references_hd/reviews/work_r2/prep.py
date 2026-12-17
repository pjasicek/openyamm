"""Reviewer 2 prep: alpha checks against base masters, base|master pairs, Maestro upscales, crops.

Usage: python3 prep.py <tier_dir> <base_dir> <maestro_set_dir> <out_dir>
"""
import os
import sys

import numpy as np
from PIL import Image

VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def load(path):
    return Image.open(path).convert('RGBA')


def on_grey(im):
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    return Image.alpha_composite(bg, im)


def main():
    tier, base, maestro, out = sys.argv[1:5]
    os.makedirs(out, exist_ok=True)
    lines = []
    for v in VIEWS:
        p = os.path.join(tier, v + '.png')
        b = os.path.join(base, v + '.png')
        raw = Image.open(p)
        im = load(p)
        bi = load(b)
        a = np.array(im)[..., 3].astype(int)
        ba = np.array(bi)[..., 3].astype(int)
        m = a > 127
        bm = ba > 127
        iou = (m & bm).sum() / max(1, (m | bm).sum())
        partial = ((a > 0) & (a < 255)).sum() / max(1, (a > 0).sum())
        rgb0 = np.array(im)[..., :3][a == 0]
        maxrgb0 = int(rgb0.max()) if rgb0.size else 0
        alpha_eq = int((a != ba).sum())
        border = int(m[0, :].sum() + m[-1, :].sum() + m[:, 0].sum() + m[:, -1].sum())
        lines.append(f'{v}: mode {raw.mode} size {raw.size} iou {iou:.4f} alpha_px_diff {alpha_eq} '
                     f'partial {partial:.4f} maxRGB@a0 {maxrgb0} border_px {border}')
        w, h = im.size
        pair = Image.new('RGBA', (w, h // 2), (128, 128, 128, 255))
        pair.paste(on_grey(bi).resize((w // 2, h // 2), Image.LANCZOS), (0, 0))
        pair.paste(on_grey(im).resize((w // 2, h // 2), Image.LANCZOS), (w // 2, 0))
        pair.convert('RGB').save(os.path.join(out, f'pair_{v}.png'))
        on_grey(im).convert('RGB').save(os.path.join(out, f'full_{v}.png'))
    sv = load(os.path.join(maestro, 'standing_views.png'))
    sv = sv.resize((sv.width * 4, sv.height * 4), Image.NEAREST)
    on_grey(sv).convert('RGB').save(os.path.join(out, 'maestro_x4.png'))
    af = load(os.path.join(maestro, 'attack_front.png'))
    af = af.resize((af.width * 4, af.height * 4), Image.NEAREST)
    on_grey(af).convert('RGB').save(os.path.join(out, 'maestro_attack_x4.png'))
    with open(os.path.join(out, 'stats.txt'), 'w') as f:
        f.write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
