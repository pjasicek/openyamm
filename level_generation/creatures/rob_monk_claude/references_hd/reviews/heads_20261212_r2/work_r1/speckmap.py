import numpy as np
from PIL import Image, ImageFilter, ImageDraw
from scipy import ndimage

H = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/tier_c/'
OUT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212_r2/work_r1/'
for v in ('01_front', '04_right'):
    im = Image.open(H + v + '.png').convert('RGBA')
    arr = np.array(im).astype(float)
    m = arr[:, :, 3] > 250
    inner = ndimage.binary_erosion(m, iterations=6)
    L = arr[:, :, :3].mean(axis=2)
    med = np.array(im.convert('L').filter(ImageFilter.MedianFilter(7))).astype(float)
    specks = inner & (np.abs(L - med) > 55)
    lab, n = ndimage.label(specks)
    out = im.convert('RGB')
    d = ImageDraw.Draw(out)
    pos = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        if (lab[sl] == i + 1).sum() <= 6:
            y, x = (sl[0].start + sl[0].stop) // 2, (sl[1].start + sl[1].stop) // 2
            pos.append((x, y))
            d.ellipse([x - 6, y - 6, x + 6, y + 6], outline=(0, 255, 255))
    out.save(OUT + f'specks_C_{v}.png')
    pos = np.array(pos)
    print(v, 'speck y hist', np.histogram(pos[:, 1], bins=[0, 430, 560, 760, 1254])[0],
          'x range', pos[:, 0].min(), pos[:, 0].max())
