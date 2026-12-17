import sys
from PIL import Image

HD = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd/'
OUT = HD + 'nocloak_reviews/work_r2/'

# usage: crop.py view x0 y0 x1 y1 scale name [panels]
v = sys.argv[1]
box = tuple(int(x) for x in sys.argv[2:6])
scale = float(sys.argv[6])
name = sys.argv[7]
panels = sys.argv[8].split(',') if len(sys.argv) > 8 else ['nocloak_base', 'nocloak_a', 'nocloak_b']


def on_grey(path):
    im = Image.open(path).convert('RGBA')
    bg = Image.new('RGBA', im.size, (120, 120, 120, 255))
    bg.alpha_composite(im)
    return bg.convert('RGB')


w = int((box[2] - box[0]) * scale)
h = int((box[3] - box[1]) * scale)
sheet = Image.new('RGB', (w * len(panels) + 6 * (len(panels) - 1), h), (255, 0, 255))
for i, p in enumerate(panels):
    im = on_grey(HD + p + '/' + v + '.png').crop(box).resize((w, h), Image.LANCZOS)
    sheet.paste(im, (i * (w + 6), 0))
sheet.save(OUT + name + '.png')
print(sheet.size)
