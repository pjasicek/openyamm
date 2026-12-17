import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

W = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_manticore_claude/references_hd/reviews/work_r2'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
sheet = Image.new('RGB', (5 * 512, 3 * 342), 'white')
for r, t in enumerate('ABC'):
    for c, v in enumerate(VIEWS):
        im = Image.open(f'{W}/diff_{t}_{v}.png')
        a = np.array(im)
        # largest connected blobs of disagreement after opening (ignore 1-3 px edge noise)
        dis = (a[..., 0] == 255) | (a[..., 2] == 255)
        op = ndimage.binary_opening(dis, iterations=3)
        lab, n = ndimage.label(op)
        if n:
            sizes = ndimage.sum(op, lab, range(1, n + 1))
            order = np.argsort(sizes)[::-1][:4]
            desc = []
            for i in order:
                ys, xs = np.nonzero(lab == i + 1)
                kind = 'new' if a[ys[0], xs[0], 0] == 255 else 'base'
                desc.append(f'{kind}{int(sizes[i])}@({xs.mean():.0f},{ys.mean():.0f})')
            print(t, v, ' '.join(desc))
        sm = im.resize((512, 342))
        sheet.paste(sm, (c * 512, r * 342))
        ImageDraw.Draw(sheet).text((c * 512 + 5, r * 342 + 5), f'{t} {v}', fill=(0, 0, 0))
sheet.save(f'{W}/diff_sheet.png')
