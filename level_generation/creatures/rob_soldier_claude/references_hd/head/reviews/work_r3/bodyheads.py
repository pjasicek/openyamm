from pathlib import Path
import numpy as np
from PIL import Image

R = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude/references_hd')
OUT = R / 'head/reviews/work_r3'
tiles = []
for sub in ['', 'tier_b', 'tier_c']:
    for v in ['01_front.png', '00_three_quarter.png']:
        p = R / sub / v
        im = Image.open(p).convert('RGBA')
        a = np.asarray(im)[..., 3] > 127
        ys, xs = np.nonzero(a)
        top = ys.min()
        h = ys.max() - top
        # head = top ~14% of the figure; centre on the topmost columns
        row = a[top + int(0.05 * h)]
        cx = int(np.nonzero(row)[0].mean())
        s = int(0.16 * h)
        crop = im.crop((cx - s // 2 - 20, top - 10, cx + s // 2 + 20, top + s))
        bg = Image.new('RGBA', crop.size, (128, 128, 128, 255))
        bg.alpha_composite(crop)
        tiles.append(bg.convert('RGB').resize((400, int(400 * crop.size[1] / crop.size[0]))))
W = 400 * 6
H = max(t.size[1] for t in tiles)
sheet = Image.new('RGB', (W, H), (128, 128, 128))
for i, t in enumerate(tiles):
    sheet.paste(t, (i * 400, 0))
sheet.save(OUT / 'body_master_heads.png')
print(sheet.size, [Image.open(R / s / '01_front.png').size for s in ['', 'tier_b', 'tier_c']])
