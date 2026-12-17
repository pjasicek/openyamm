"""Reviewer 3: tier B skirt at the rear corners, side views vs back view, 2x."""
from pathlib import Path

from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd')
OUT = ROOT / 'nocloak_reviews' / 'work_r3'


def on_grey(p):
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    return bg.convert('RGB')


parts = [('03_left', (470, 560, 650, 810)), ('02_back', (350, 560, 690, 810)), ('04_right', (400, 560, 580, 810))]
ims = [on_grey(ROOT / 'nocloak_b' / f'{v}.png').crop(b) for v, b in parts]
W = sum(i.width for i in ims) * 2 + 20
H = max(i.height for i in ims) * 2
sheet = Image.new('RGB', (W, H), (40, 40, 40))
x = 0
for i in ims:
    sheet.paste(i.resize((i.width * 2, i.height * 2), Image.LANCZOS), (x, 0))
    x += i.width * 2 + 10
sheet.save(OUT / 'b_skirt_corners.png')
