from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd')
WORK = ROOT / 'nocloak_reviews' / 'work_r1'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
GREY = (128, 128, 128, 255)


def on_grey(p):
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, GREY)
    bg.alpha_composite(im)
    return bg.convert('RGB')


def edges(img):
    g = img.convert('L').filter(ImageFilter.FIND_EDGES)
    return np.array(g).astype(float)


for view in VIEWS:
    base = on_grey(ROOT / 'nocloak_base' / f'{view}.png')
    a = on_grey(ROOT / 'nocloak_a' / f'{view}.png')
    b = on_grey(ROOT / 'nocloak_b' / f'{view}.png')
    for tier, img in (('a', a), ('b', b)):
        img.save(WORK / f'{view}_{tier}_grey.png')
        # top half and bottom half crops at full size
        w, h = img.size
        img.crop((200, 0, 824, 760)).save(WORK / f'{view}_{tier}_top.png')
        img.crop((200, 700, 824, 1480)).save(WORK / f'{view}_{tier}_bottom.png')
        # 50/50 blend with base to see interior feature alignment
        blend = Image.blend(base, img, 0.5)
        blend.crop((200, 0, 824, 1480)).save(WORK / f'{view}_{tier}_blend.png')
        # base edges in red over the master
        e = edges(base)
        arr = np.array(img).astype(float)
        mask = e > 40
        arr[mask] = arr[mask] * 0.3 + np.array([255, 0, 0]) * 0.7
        Image.fromarray(arr.astype(np.uint8)).crop((200, 0, 824, 1480)).save(WORK / f'{view}_{tier}_edges.png')
    base.save(WORK / f'{view}_base_grey.png')
    # side by side base | A | B
    w, h = base.size
    sheet = Image.new('RGB', (w * 3, h), GREY[:3])
    for i, img in enumerate((base, a, b)):
        sheet.paste(img, (w * i, 0))
    sheet.crop((0, 0, w * 3, h)).resize((w * 3 // 2, h // 2)).save(WORK / f'{view}_trio.png')
