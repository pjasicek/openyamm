"""Reviewer 2 helper: composites and alpha statistics for an R master set.

usage: python3 review_tool.py <master_dir> <base_dir> <out_dir> <maestro set ids comma separated>
"""
import os
import sys

import numpy as np
from PIL import Image

NATIVE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def onGrey(im, grey=(128, 128, 128)):
    bg = Image.new('RGBA', im.size, grey + (255,))
    bg.alpha_composite(im.convert('RGBA'))
    return bg.convert('RGB')


def main():
    masterDir, baseDir, outDir, sets = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(',')
    os.makedirs(outDir, exist_ok=True)

    # Maestro sheets stacked, upscaled x2 nearest
    sheets = []
    for s in sets:
        p = os.path.join(NATIVE, s, 'standing_views.png')
        im = Image.open(p).convert('RGBA')
        sheets.append(onGrey(im.resize((im.width * 2, im.height * 2), Image.NEAREST)))
        att = os.path.join(NATIVE, s, 'attack_front.png')
        if os.path.exists(att):
            a = Image.open(att).convert('RGBA')
            onGrey(a.resize((a.width * 3, a.height * 3), Image.NEAREST)).save(os.path.join(outDir, 'attack_%s.png' % s))
    w = max(s.width for s in sheets)
    h = sum(s.height for s in sheets)
    stack = Image.new('RGB', (w, h), (128, 128, 128))
    y = 0
    for s in sheets:
        stack.paste(s, (0, y))
        y += s.height
    stack.save(os.path.join(outDir, 'maestro_stack.png'))

    for v in VIEWS:
        m = Image.open(os.path.join(masterDir, v + '.png'))
        b = Image.open(os.path.join(baseDir, v + '.png'))
        ma = np.asarray(m.convert('RGBA'))
        ba = np.asarray(b.convert('RGBA'))
        print('==', v, 'master', m.size, m.mode, 'base', b.size, b.mode)
        if ma.shape != ba.shape:
            print('   SIZE MISMATCH')
            continue
        am = ma[..., 3].astype(int)
        ab = ba[..., 3].astype(int)
        mm = am > 127
        mb = ab > 127
        inter = np.logical_and(mm, mb).sum()
        union = np.logical_or(mm, mb).sum()
        print('   IoU %.4f  master-only %d  base-only %d  maxAlphaDiff %d  alphaDiff>8 px %d' % (
            inter / union, np.logical_and(mm, ~mb).sum(), np.logical_and(~mm, mb).sum(),
            np.abs(am - ab).max(), (np.abs(am - ab) > 8).sum()))
        semi = np.logical_and(am > 0, am < 255).sum()
        print('   semi-transparent px %d; rgb under alpha0 nonzero px %d' % (
            semi, (ma[..., :3][am == 0].sum(axis=1) > 0).sum()))
        border = np.concatenate([am[0, :], am[-1, :], am[:, 0], am[:, -1]])
        print('   opaque px on canvas border %d' % (border > 0).sum())
        rgb = ma[..., :3][mm].astype(float)
        print('   mean rgb in figure %s; very bright (>235 all) %d; very dark (<20 all) %d' % (
            np.round(rgb.mean(axis=0), 1), (rgb.min(axis=1) > 235).sum(), (rgb.max(axis=1) < 20).sum()))
        # side by side base | master on grey, plus checker
        pair = Image.new('RGB', (m.width * 2, m.height), (128, 128, 128))
        pair.paste(onGrey(b), (0, 0))
        pair.paste(onGrey(m), (m.width, 0))
        pair.save(os.path.join(outDir, 'pair_%s.png' % v))
        onGrey(m, (255, 0, 255)).save(os.path.join(outDir, 'magenta_%s.png' % v))
        # alpha diff map
        diff = np.zeros(am.shape + (3,), np.uint8)
        diff[np.logical_and(mm, mb)] = (90, 90, 90)
        diff[np.logical_and(mm, ~mb)] = (255, 0, 0)
        diff[np.logical_and(~mm, mb)] = (0, 160, 255)
        Image.fromarray(diff).save(os.path.join(outDir, 'alphadiff_%s.png' % v))


main()
