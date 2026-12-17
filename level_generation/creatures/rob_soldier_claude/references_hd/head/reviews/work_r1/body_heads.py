"""Reviewer 1: crop the head of each tier's body masters (front, three-quarter) beside the head masters' fronts."""
from pathlib import Path

import numpy as np
from PIL import Image

HD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude/references_hd')
WORK = HD / 'head/reviews/work_r1'
TIERS = [('A', HD, HD / 'head/clean'), ('B', HD / 'tier_b', HD / 'head/tier_b/clean'),
         ('C', HD / 'tier_c', HD / 'head/tier_c/clean')]


def on_grey(im):
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im.convert('RGBA'))
    return bg.convert('RGB')


def head_crop(path):
    im = Image.open(path).convert('RGBA')
    a = np.asarray(im)[..., 3] > 127
    ys, xs = np.nonzero(a)
    top = ys.min()
    h = int((ys.max() - top) * 0.15)
    row = a[top + h // 2]
    cx = int(np.nonzero(row)[0].mean())
    return on_grey(im).crop((cx - h // 2 - 40, top - 20, cx + h // 2 + 40, top + h + 20)).resize((400, 400))


sheet = Image.new('RGB', (3 * 400, 3 * 400), (128, 128, 128))
for r, (tier, body, head) in enumerate(TIERS):
    sheet.paste(head_crop(body / '01_front.png'), (0, r * 400))
    sheet.paste(head_crop(body / '00_three_quarter.png'), (400, r * 400))
    sheet.paste(on_grey(Image.open(head / '01_front.png')).crop((250, 140, 1010, 1120)).resize((400, 400)),
                (800, r * 400))
sheet.save(WORK / 'body_heads.png')
