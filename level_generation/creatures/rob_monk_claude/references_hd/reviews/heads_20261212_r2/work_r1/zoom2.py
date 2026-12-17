import numpy as np
from PIL import Image

BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
H = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
OUT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212_r2/work_r1/'


def strip(view, box, scale, name):
    tiles = []
    for p in (BASE, H, H + 'tier_c/'):
        im = Image.open(p + view + '.png').convert('RGBA')
        bg = Image.new('RGBA', im.size, (0, 128, 0, 255))
        bg.alpha_composite(im)
        t = bg.convert('RGB').crop(box)
        tiles.append(t.resize((t.size[0] * scale, t.size[1] * scale), Image.NEAREST))
    w, h = tiles[0].size
    s = Image.new('RGB', (w * 3 + 20, h), 'white')
    for i, t in enumerate(tiles):
        s.paste(t, (i * (w + 10), 0))
    s.save(OUT + name)


strip('04_right', (190, 760, 500, 1000), 2, 'zoom_c04_bottomleft.png')
strip('04_right', (820, 340, 1070, 560), 2, 'zoom_c04_front.png')
strip('04_right', (400, 140, 620, 260), 3, 'zoom_c04_specks.png')
