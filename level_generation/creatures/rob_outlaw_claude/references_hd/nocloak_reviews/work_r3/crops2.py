"""Reviewer 3: close crops (hands, neck holes, skirt) at 3x."""
from pathlib import Path

from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd')
OUT = ROOT / 'nocloak_reviews' / 'work_r3'


def on_grey(p):
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    return bg.convert('RGB')


def row(name, view, box, scale=3, tiers=('nocloak_base', 'nocloak_a', 'nocloak_b')):
    w = box[2] - box[0]
    h = box[3] - box[1]
    sheet = Image.new('RGB', ((w * scale + 10) * len(tiers), h * scale), (40, 40, 40))
    for i, t in enumerate(tiers):
        c = on_grey(ROOT / t / f'{view}.png').crop(box).resize((w * scale, h * scale), Image.LANCZOS)
        sheet.paste(c, (i * (w * scale + 10), 0))
    sheet.save(OUT / f'z_{name}.png')


row('front_rhand', '01_front', (265, 690, 380, 850))
row('front_lhand', '01_front', (650, 690, 765, 850))
row('left_neck', '03_left', (440, 240, 660, 340))
row('right_neck', '04_right', (390, 250, 600, 350))
row('back_neck', '02_back', (380, 280, 660, 400))
row('front_skirt', '01_front', (330, 560, 700, 800), 2)
row('back_skirt', '02_back', (360, 560, 680, 820), 2)
row('left_skirt', '03_left', (380, 540, 640, 800), 2)
row('tq_lhand', '00_three_quarter', (630, 640, 740, 840))
row('tq_rhand', '00_three_quarter', (320, 660, 440, 840))
