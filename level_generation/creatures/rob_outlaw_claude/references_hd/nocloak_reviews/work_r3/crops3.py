"""Reviewer 3: shoulder band crops (base mantle extent vs painted mantle), 2x."""
from pathlib import Path

from PIL import Image, ImageEnhance

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd')
OUT = ROOT / 'nocloak_reviews' / 'work_r3'


def on_grey(p, bright=1.0):
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    rgb = bg.convert('RGB')
    if bright != 1.0:
        rgb = ImageEnhance.Brightness(rgb).enhance(bright)
    return rgb


def stack(name, view, box, scale=2):
    tiers = [('nocloak_base', 2.2), ('nocloak_a', 1.0), ('nocloak_b', 1.0)]
    w = box[2] - box[0]
    h = box[3] - box[1]
    sheet = Image.new('RGB', (w * scale, (h * scale + 10) * 3), (40, 40, 40))
    for i, (t, br) in enumerate(tiers):
        c = on_grey(ROOT / t / f'{view}.png', br).crop(box).resize((w * scale, h * scale), Image.LANCZOS)
        sheet.paste(c, (0, i * (h * scale + 10)))
    sheet.save(OUT / f's_{name}.png')


stack('front_shoulders', '01_front', (300, 220, 724, 420))
stack('tq_shoulders', '00_three_quarter', (300, 250, 650, 450))
stack('back_shoulders', '02_back', (300, 250, 724, 450))
