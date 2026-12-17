"""Comparison sheets for reviewer 2.

usage: sheets.py <project> <base> <outdir> <tier folders...>
Writes per view: base | tier A | tier B | tier C side by side on grey, plus a silhouette diff (red = tier only,
blue = base only) and the Maestro standing_views upscaled per tier.
"""
import sys
import os
import numpy as np
from PIL import Image

C = '/home/pjasicek/github/OpenYAMM/level_generation/creatures'


def on_grey(im, grey=(128, 128, 128)):
    bg = Image.new('RGBA', im.size, grey + (255,))
    bg.alpha_composite(im.convert('RGBA'))
    return bg.convert('RGB')


def row(ims, h):
    ims = [i.resize((int(i.width * h / i.height), h), Image.LANCZOS) for i in ims]
    w = sum(i.width for i in ims) + 8 * (len(ims) - 1)
    out = Image.new('RGB', (w, h), (40, 40, 40))
    x = 0
    for i in ims:
        out.paste(i, (x, 0))
        x += i.width + 8
    return out


def diff(a, b):
    am = np.asarray(a.convert('RGBA'))[..., 3] >= 128
    bm = np.asarray(b.convert('RGBA'))[..., 3] >= 128
    out = np.zeros(am.shape + (3,), np.uint8)
    out[am & bm] = (200, 200, 200)
    out[am & ~bm] = (255, 0, 0)
    out[~am & bm] = (0, 80, 255)
    return Image.fromarray(out)


def main():
    proj, base, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
    tiers = sys.argv[4:]
    os.makedirs(outdir, exist_ok=True)
    views = ['00_three_quarter.png', '01_front.png', '02_back.png', '03_left.png', '04_right.png']
    sub = 'references_hd'
    if base.startswith('head:'):
        views = views[1:]
        bdir = os.path.join(C, 'rise_of_baa', 'work_l1', 'head_bases', base[5:])
        sub = 'references_hd/head'
    else:
        bdir = os.path.join(C, base, 'references_hd')
    for v in views:
        b = Image.open(os.path.join(bdir, v))
        ims = [on_grey(b)]
        diffs = []
        for t in tiers:
            t2 = '' if t == 'A' else t
            m = Image.open(os.path.join(C, proj, sub, t2, v))
            ims.append(on_grey(m))
            diffs.append(diff(m, b))
        row(ims, 900).save(os.path.join(outdir, 'cmp_' + v))
        row(diffs, 600).save(os.path.join(outdir, 'diff_' + v))


main()
