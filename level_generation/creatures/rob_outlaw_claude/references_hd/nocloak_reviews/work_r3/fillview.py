"""Reviewer 3: master crops beside their conform fill maps (yellow nearest, green texture) at 3x."""
from pathlib import Path

from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd')
OUT = ROOT / 'nocloak_reviews' / 'work_r3'


def on_grey(p):
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    return bg.convert('RGB')


def pair(name, view, box, s=3):
    ims = []
    for t in ['nocloak_a', 'nocloak_b']:
        ims.append(on_grey(ROOT / t / f'{view}.png').crop(box))
        ims.append(on_grey(ROOT / t / 'raw' / f'conform_fill_{view}.png').crop(box))
    w, h = ims[0].size
    sheet = Image.new('RGB', ((w * s + 8) * 4, h * s), (40, 40, 40))
    for i, im in enumerate(ims):
        sheet.paste(im.resize((w * s, h * s), Image.LANCZOS), (i * (w * s + 8), 0))
    sheet.save(OUT / f'fill_{name}.png')


pair('left_neck', '03_left', (400, 180, 560, 440), 2)
pair('right_shoulder', '04_right', (400, 260, 560, 560), 2)
pair('front_arm', '01_front', (260, 290, 440, 700), 1)
