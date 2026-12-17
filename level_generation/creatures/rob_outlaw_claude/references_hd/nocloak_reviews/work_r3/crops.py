"""Reviewer 3: zoomed crops of masters over a mid-grey background, beside the base render of the same view."""
from pathlib import Path

from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd')
OUT = ROOT / 'nocloak_reviews' / 'work_r3'
NATIVE = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native')


def on_grey(p):
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    return bg.convert('RGB')


def crop_row(name, view, box, scale=2):
    ims = [on_grey(ROOT / 'nocloak_base' / f'{view}.png'), on_grey(ROOT / 'nocloak_a' / f'{view}.png'),
           on_grey(ROOT / 'nocloak_b' / f'{view}.png')]
    w = box[2] - box[0]
    h = box[3] - box[1]
    sheet = Image.new('RGB', (w * scale * 3 + 20, h * scale), (40, 40, 40))
    for i, im in enumerate(ims):
        c = im.crop(box).resize((w * scale, h * scale), Image.LANCZOS)
        sheet.paste(c, (i * (w * scale + 10), 0))
    sheet.save(OUT / f'crop_{name}.png')


def maestro(set_id, box, scale, name):
    im = Image.open(NATIVE / set_id / 'standing_views.png').convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    c = bg.convert('RGB').crop(box)
    c = c.resize((c.width * scale, c.height * scale), Image.NEAREST)
    c.save(OUT / f'maestro_{name}.png')


crop_row('front_head', '01_front', (380, 20, 660, 360))
crop_row('front_hands', '01_front', (250, 620, 780, 860), 1)
crop_row('front_torso', '01_front', (330, 280, 700, 800), 1)
crop_row('back_upper', '02_back', (330, 60, 720, 520), 1)
crop_row('back_lower', '02_back', (330, 520, 720, 880), 1)
crop_row('left_upper', '03_left', (340, 0, 680, 460), 1)
crop_row('right_upper', '04_right', (380, 20, 700, 480), 1)
crop_row('left_hand', '03_left', (380, 560, 640, 880), 1)
crop_row('right_hand', '04_right', (400, 560, 700, 880), 1)
crop_row('tq_head', '00_three_quarter', (330, 70, 640, 420), 1)
crop_row('tq_hands', '00_three_quarter', (300, 600, 760, 860), 1)
maestro('xm1209', (0, 0, 930, 300), 2, 'b_upper')
maestro('xm1208', (0, 0, 912, 300), 2, 'a_upper')
