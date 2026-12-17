from PIL import Image

base = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/references_hd/'
work = base + 'reviews/work_r2/'
jobs = [
    ('00_three_quarter', (820, 60, 1536, 560), 'crop00_topright.png'),
    ('00_three_quarter', (0, 60, 720, 560), 'crop00_topleft.png'),
]
for n, box, out in jobs:
    im = Image.open(base + n + '.png').convert('RGBA')
    bg = Image.new('RGBA', im.size, (200, 200, 200, 255))
    bg.alpha_composite(im)
    bg.crop(box).convert('RGB').save(work + out)

# tier C vs tier A overlay of 00: A alpha outline in red, C alpha in green
a = Image.open(base + '00_three_quarter.png').convert('RGBA')
c = Image.open(base + 'tier_c/00_three_quarter.png').convert('RGBA')
import numpy as np
aa = np.array(a)[:, :, 3] > 128
ca = np.array(c)[:, :, 3] > 128
out = np.full(aa.shape + (3,), 255, np.uint8)
out[aa & ca] = (120, 120, 120)
out[aa & ~ca] = (230, 30, 30)
out[~aa & ca] = (30, 170, 30)
Image.fromarray(out).save(work + 'overlay_A_vs_C_00.png')
inter = (aa & ca).sum()
union = (aa | ca).sum()
print('IoU A vs C 00: %.3f  A-only %d  C-only %d' % (inter / union, (aa & ~ca).sum(), (~aa & ca).sum()))
# side by side body crop
box = (500, 180, 950, 470)
sbs = Image.new('RGB', (900, 290), (200, 200, 200))
for i, im in enumerate((a, c)):
    bg = Image.new('RGBA', im.size, (200, 200, 200, 255))
    bg.alpha_composite(im)
    sbs.paste(bg.crop(box).convert('RGB'), (i * 450, 0))
sbs.save(work + 'abdomen_A_vs_C.png')
# blend C over A at 50% for abdomen region
bl = Image.blend(a.convert('RGB'), c.convert('RGB'), 0.5).crop(box)
bl.save(work + 'abdomen_blend.png')
