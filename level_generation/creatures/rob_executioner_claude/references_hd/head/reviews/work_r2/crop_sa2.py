from pathlib import Path
from PIL import Image

NATIVE = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native/xm1024/stand')
OUT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head/reviews/work_r2')
im = Image.open(NATIVE / 'xm1024sa2.png').convert('RGBA')
crop = im.crop((0, 20, 120, 130))
bg = Image.new('RGBA', crop.size, (128, 128, 128, 255))
bg.alpha_composite(crop)
bg.convert('RGB').resize((crop.width * 6, crop.height * 6), Image.NEAREST).save(OUT / 'maestro_xm1024sa2_x6.png')
