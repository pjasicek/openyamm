import numpy as np
from PIL import Image

HD = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_manticore_claude/references_hd'
OUT = f'{HD}/reviews/work_r1'
ims = []
for v in ['00_three_quarter', '01_front', '02_back']:
    im = Image.open(f'{HD}/prop_wings/{v}.png').convert('RGBA')
    a = np.array(im)[:, :, 3]
    print(v, 'alpha hist 0/1-127/128-253/254:', int((a == 0).sum()), int(((a > 0) & (a < 128)).sum()),
          int(((a >= 128) & (a < 254)).sum()), int((a >= 254).sum()))
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    ims.append(bg.convert('RGB').resize((768, 512), Image.LANCZOS))
sheet = Image.new('RGB', (768 * 3, 512))
for i, im in enumerate(ims):
    sheet.paste(im, (i * 768, 0))
sheet.save(f'{OUT}/prop_on_grey.png')
