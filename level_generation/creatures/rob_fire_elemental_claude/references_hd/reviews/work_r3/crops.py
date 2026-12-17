import sys
from PIL import Image

WORK = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude/references_hd/reviews/work_r3/'
# usage: crops.py name tierlist view x0 y0 x1 y1 [scale]
name, tiers, view, x0, y0, x1, y1 = sys.argv[1:8]
scale = float(sys.argv[8]) if len(sys.argv) > 8 else 1.0
box = tuple(int(v) for v in (x0, y0, x1, y1))
ims = [Image.open(WORK + f'grey_{t}_{view}.png').crop(box) for t in tiers]
w, h = ims[0].size
out = Image.new('RGB', (w * len(ims) + 10 * (len(ims) - 1), h), (40, 40, 40))
for i, im in enumerate(ims):
    out.paste(im, (i * (w + 10), 0))
if scale != 1.0:
    out = out.resize((int(out.width * scale), int(out.height * scale)), Image.LANCZOS)
out.save(WORK + name + '.png')
