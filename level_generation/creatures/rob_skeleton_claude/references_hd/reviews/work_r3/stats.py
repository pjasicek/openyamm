import sys, os
import numpy as np
from PIL import Image

C = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
HVIEWS = ['01_front', '02_back', '03_left', '04_right']

SETS = [
    ('skel A', C + 'mm7_m398_claude/references_hd/', C + 'rob_skeleton_claude/references_hd/', VIEWS),
    ('skel B', C + 'mm7_m398_claude/references_hd/', C + 'rob_skeleton_claude/references_hd/tier_b/', VIEWS),
    ('skel C', C + 'mm7_m398_claude/references_hd/', C + 'rob_skeleton_claude/references_hd/tier_c/', VIEWS),
    ('skel head A', C + 'rise_of_baa/work_l1/head_bases/mm7_m398_claude/', C + 'rob_skeleton_claude/references_hd/head/', HVIEWS),
    ('skel head B', C + 'rise_of_baa/work_l1/head_bases/mm7_m398_claude/', C + 'rob_skeleton_claude/references_hd/head/tier_b/', HVIEWS),
    ('skel head C', C + 'rise_of_baa/work_l1/head_bases/mm7_m398_claude/', C + 'rob_skeleton_claude/references_hd/head/tier_c/', HVIEWS),
    ('zomb A', C + 'mm7_m438_claude/references_hd/', C + 'rob_zombie_claude/references_hd/tier_a/', VIEWS),
    ('zomb B', C + 'mm7_m438_claude/references_hd/', C + 'rob_zombie_claude/references_hd/tier_b/', VIEWS),
    ('zomb head A', C + 'rise_of_baa/work_l1/head_bases/mm7_m438_claude/', C + 'rob_zombie_claude/references_hd/head/tier_a/', HVIEWS),
    ('zomb head B', C + 'rise_of_baa/work_l1/head_bases/mm7_m438_claude/', C + 'rob_zombie_claude/references_hd/head/tier_b/', HVIEWS),
]


def load(p):
    im = Image.open(p)
    return im.mode, im.size, np.array(im.convert('RGBA'))


def bbox(m):
    ys, xs = np.nonzero(m)
    if len(xs) == 0:
        return None
    return (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))


for name, base, tier, views in SETS:
    print('==', name)
    for v in views:
        bm, bs, b = load(base + v + '.png')
        tm, ts, t = load(tier + v + '.png')
        ba = b[..., 3] > 127
        ta = t[..., 3] > 127
        inter = (ba & ta).sum()
        uni = (ba | ta).sum()
        iou = inter / uni
        partial = ((t[..., 3] > 0) & (t[..., 3] < 255)).sum()
        rgb0 = (t[..., 3] == 0) & (t[..., :3].sum(axis=2) > 0)
        # light halo: partial-alpha pixels that are very light
        lum = t[..., :3].mean(axis=2)
        halo = ((t[..., 3] > 0) & (t[..., 3] < 200) & (lum > 200)).sum()
        bb = bbox(ta)
        h, w = ta.shape
        edge = bb is not None and (bb[0] <= 1 or bb[1] <= 1 or bb[2] >= w - 2 or bb[3] >= h - 2)
        onlyb = (ba & ~ta).sum()
        onlyt = (ta & ~ba).sum()
        # mean colour of opaque
        op = t[..., 3] > 250
        mean = t[op][:, :3].mean(axis=0).astype(int) if op.any() else None
        print(f'{v:17s} {tm} {ts} IoU {iou:.4f} onlyBase {onlyb} onlyNew {onlyt} partial {partial} '
              f'rgbUnderA0 {rgb0.sum()} lightHalo {halo} bbox {bb} baseBbox {bbox(ba)} edge {edge} mean {mean}')
