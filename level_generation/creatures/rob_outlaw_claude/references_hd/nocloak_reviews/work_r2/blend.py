import sys
from PIL import Image

HD = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd/'
OUT = HD + 'nocloak_reviews/work_r2/'

# usage: blend.py view x0 y0 x1 y1 scale name : base | A | B | base/A 50% | base/B 50%
v = sys.argv[1]
box = tuple(int(x) for x in sys.argv[2:6])
scale = float(sys.argv[6])
name = sys.argv[7]


def on_grey(path):
    im = Image.open(path).convert('RGBA')
    bg = Image.new('RGBA', im.size, (120, 120, 120, 255))
    bg.alpha_composite(im)
    return bg.convert('RGB')


base = on_grey(HD + 'nocloak_base/' + v + '.png')
a = on_grey(HD + 'nocloak_a/' + v + '.png')
b = on_grey(HD + 'nocloak_b/' + v + '.png')
ims = [base, a, b, Image.blend(base, a, 0.5), Image.blend(base, b, 0.5)]
w = int((box[2] - box[0]) * scale)
h = int((box[3] - box[1]) * scale)
sheet = Image.new('RGB', (w * len(ims) + 6 * (len(ims) - 1), h), (255, 0, 255))
for i, p in enumerate(ims):
    sheet.paste(p.crop(box).resize((w, h), Image.LANCZOS), (i * (w + 6), 0))
sheet.save(OUT + name + '.png')
print(sheet.size)
