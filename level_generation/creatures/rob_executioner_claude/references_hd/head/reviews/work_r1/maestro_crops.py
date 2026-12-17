"""Enlarge Maestro's xm1024 stand head (frames sa0, sa1, sa2) with nearest neighbour for review."""
from pathlib import Path

from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
SRC = ROOT / 'rise_of_baa/native/xm1024/stand'
OUT = ROOT / 'rob_executioner_claude/references_hd/head/reviews/work_r1'

for name in ('xm1024sa0', 'xm1024sa1', 'xm1024sa2'):
    im = Image.open(SRC / f'{name}.png').convert('RGBA')
    print(name, im.size, im.mode)
    crop = im.crop((40, 35, 200, 135))
    big = crop.resize((crop.width * 6, crop.height * 6), Image.NEAREST)
    bg = Image.new('RGBA', big.size, (128, 128, 128, 255))
    bg.alpha_composite(big)
    bg.convert('RGB').save(OUT / f'maestro_{name}_x6.png')
