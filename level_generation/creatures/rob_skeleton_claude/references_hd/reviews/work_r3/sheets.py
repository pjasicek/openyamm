import sys, os, json
import numpy as np
from PIL import Image, ImageDraw

C = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
HVIEWS = ['01_front', '02_back', '03_left', '04_right']
SK = C + 'rob_skeleton_claude/references_hd/reviews/work_r3/'
ZW = C + 'rob_zombie_claude/references_hd/reviews/work_r3/m1/'

SETS = [
    ('skA', SK, C + 'mm7_m398_claude/references_hd/', C + 'rob_skeleton_claude/references_hd/', VIEWS, 'xm1199'),
    ('skB', SK, C + 'mm7_m398_claude/references_hd/', C + 'rob_skeleton_claude/references_hd/tier_b/', VIEWS, 'xm1200'),
    ('skC', SK, C + 'mm7_m398_claude/references_hd/', C + 'rob_skeleton_claude/references_hd/tier_c/', VIEWS, 'xm1201'),
    ('skhA', SK, C + 'rise_of_baa/work_l1/head_bases/mm7_m398_claude/', C + 'rob_skeleton_claude/references_hd/head/', HVIEWS, None),
    ('skhB', SK, C + 'rise_of_baa/work_l1/head_bases/mm7_m398_claude/', C + 'rob_skeleton_claude/references_hd/head/tier_b/', HVIEWS, None),
    ('skhC', SK, C + 'rise_of_baa/work_l1/head_bases/mm7_m398_claude/', C + 'rob_skeleton_claude/references_hd/head/tier_c/', HVIEWS, None),
    ('zA', ZW, C + 'mm7_m438_claude/references_hd/', C + 'rob_zombie_claude/references_hd/tier_a/', VIEWS, 'xm1229'),
    ('zB', ZW, C + 'mm7_m438_claude/references_hd/', C + 'rob_zombie_claude/references_hd/tier_b/', VIEWS, 'xm1230'),
    ('zhA', ZW, C + 'rise_of_baa/work_l1/head_bases/mm7_m438_claude/', C + 'rob_zombie_claude/references_hd/head/tier_a/', HVIEWS, None),
    ('zhB', ZW, C + 'rise_of_baa/work_l1/head_bases/mm7_m438_claude/', C + 'rob_zombie_claude/references_hd/head/tier_b/', HVIEWS, None),
]


def on_grey(im):
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im.convert('RGBA'))
    return bg.convert('RGB')


for key, out, base, tier, views, maestro in SETS:
    if maestro:
        for f in ['standing_views.png', 'attack_front.png']:
            p = C + 'rise_of_baa/native/' + maestro + '/' + f
            im = Image.open(p).convert('RGBA')
            im = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
            on_grey(im).save(out + key + '_maestro_' + f)
    # per view: base | tier side by side at full size
    for v in views:
        b = Image.open(base + v + '.png').convert('RGBA')
        t = Image.open(tier + v + '.png').convert('RGBA')
        w, h = b.size
        sheet = Image.new('RGB', (w * 2, h), (128, 128, 128))
        sheet.paste(on_grey(b), (0, 0))
        sheet.paste(on_grey(t), (w, 0))
        sheet.save(out + key + '_pair_' + v + '.png')
        on_grey(t).save(out + key + '_full_' + v + '.png')
    # overview row of the tier
    ims = [on_grey(Image.open(tier + v + '.png')) for v in views]
    hh = 768
    row = [im.resize((int(im.width * hh / im.height), hh)) for im in ims]
    sheet = Image.new('RGB', (sum(r.width for r in row), hh), (128, 128, 128))
    x = 0
    for r in row:
        sheet.paste(r, (x, 0))
        x += r.width
    sheet.save(out + key + '_row.png')
print('ok')
