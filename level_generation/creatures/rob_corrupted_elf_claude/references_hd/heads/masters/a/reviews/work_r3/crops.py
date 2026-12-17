import sys
from pathlib import Path

from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads')
HEAD = ROOT / 'masters/a/head'
BASE = ROOT / 'masters/a/base'
OUT = ROOT / 'masters/a/reviews/work_r3'


def on_grey(im):
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im.convert('RGBA'))
    return bg.convert('RGB')


# usage: crops.py name view x0 y0 x1 y1 [scale]
name, view = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = (int(s) for s in sys.argv[3:7])
scale = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0
m = on_grey(Image.open(HEAD / f'{view}.png')).crop((x0, y0, x1, y1))
b = on_grey(Image.open(BASE / f'{view}.png')).crop((x0, y0, x1, y1))
bl = Image.blend(m, b, 0.5)
w, h = m.size
sheet = Image.new('RGB', (w * 3 + 20, h), (40, 40, 40))
sheet.paste(b, (0, 0))
sheet.paste(m, (w + 10, 0))
sheet.paste(bl, (2 * w + 20, 0))
if scale != 1.0:
    sheet = sheet.resize((int(sheet.width * scale), int(sheet.height * scale)), Image.LANCZOS)
sheet.save(OUT / f'crop_{name}.png')
