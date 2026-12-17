"""Scale each boot/helmet part to the body's own drawn part (unconformed views / 00) by matching bbox height,
and draw the scaled part outline over the body so width agreement can be judged."""
import numpy as np
from PIL import Image
from scipy import ndimage

R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_zombie_claude/references_hd/'
W = R + 'reviews/work_r3/'

# body-part target boxes (x0, y0, x1, y1) read from the full-size views
jobs = [
    ('part_boot/01_front.png', 'unconformed/01_front.png', (590, 1110, 790, 1445)),
    ('part_boot/00_three_quarter.png', '00_three_quarter.png', (590, 1122, 822, 1492)),
    ('part_boot/03_left.png', 'unconformed/03_left.png', (450, 1060, 680, 1470)),
    ('part_helmet/01_front.png', 'unconformed/01_front.png', (420, 110, 610, 225)),
    ('part_helmet/00_three_quarter.png', '00_three_quarter.png', (405, 30, 605, 150)),
    ('part_helmet/03_left.png', 'unconformed/03_left.png', (395, 20, 610, 145)),
    ('part_shirt/01_front.png', 'unconformed/01_front.png', (300, 300, 695, 720)),
    ('part_shirt/00_three_quarter.png', '00_three_quarter.png', (270, 240, 695, 690)),
    ('part_shirt/02_back.png', 'unconformed/02_back.png', (300, 300, 725, 700)),
]
tiles = []
for part, body, box in jobs:
    p = Image.open(R + part).convert('RGBA')
    pa = np.array(p)[..., 3] > 128
    ys, xs = np.nonzero(pa)
    pw, ph = xs.max() - xs.min(), ys.max() - ys.min()
    bw, bh = box[2] - box[0], box[3] - box[1]
    s = bh / ph
    print(f'{part:34s} scale by height {s:.3f}, by width {bw / pw:.3f}, width ratio part/body at height fit '
          f'{pw * s / bw:.2f}')
    crop = p.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    crop = crop.resize((max(1, int(crop.size[0] * s)), max(1, int(crop.size[1] * s))), Image.LANCZOS)
    b = Image.open(R + body).convert('RGBA')
    bg = Image.new('RGBA', b.size, (128, 128, 128, 255))
    bg.alpha_composite(b)
    ca = np.array(crop)[..., 3] > 128
    edge = ca ^ ndimage.binary_erosion(ca, iterations=2)
    ov = np.zeros((*ca.shape, 4), np.uint8)
    ov[edge] = (0, 255, 255, 255)
    cx = (box[0] + box[2]) // 2 - crop.size[0] // 2
    bg.alpha_composite(Image.fromarray(ov), (cx, box[1]))
    pad = 60
    t = bg.crop((box[0] - pad - crop.size[0] // 3, box[1] - pad, box[2] + pad + crop.size[0] // 3, box[3] + pad))
    t = t.resize((int(t.size[0] * 400 / t.size[1]), 400), Image.LANCZOS)
    tiles.append(t.convert('RGB'))
sheet = Image.new('RGB', (sum(t.size[0] for t in tiles) + 10 * len(tiles), 400), (255, 255, 255))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.size[0] + 10
sheet.save(W + 'fit_by_height.png')
