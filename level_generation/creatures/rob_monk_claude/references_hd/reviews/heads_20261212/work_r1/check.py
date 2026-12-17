import numpy as np
from PIL import Image, ImageDraw

BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
C = A + 'tier_c/'
OUT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212/work_r1/'
views = ['01_front', '02_back', '03_left', '04_right']

for v in views:
    b = Image.open(BASE + v + '.png')
    print(v, 'base', b.mode, b.size)
    ba = np.array(b.convert('RGBA'))[:, :, 3]
    bm = ba > 127
    for name, d in (('A', A), ('C', C)):
        im = Image.open(d + v + '.png')
        arr = np.array(im.convert('RGBA'))
        a = arr[:, :, 3]
        m = a > 127
        outside = m & ~bm
        hole = bm & ~m
        partial = ((a > 0) & (a < 255)).sum()
        # residual paint in fully transparent area
        rgb_out = arr[~m][:, :3]
        # opaque but near-black pixels inside base (holes painted black)
        inside = arr[bm & m][:, :3].astype(int)
        nearblack = (inside.max(axis=1) < 12).sum()
        uniq = np.unique(a)
        print(' ', name, im.mode, im.size, 'outside', outside.sum(), 'hole', hole.sum(), 'partial', partial,
              'alpha levels', len(uniq), 'nearblack in', nearblack, 'iou %.5f' % ((m & bm).sum() / (m | bm).sum()))
        # diff image
        vis = np.zeros(bm.shape + (3,), np.uint8)
        vis[bm & m] = (90, 90, 90)
        vis[outside] = (255, 0, 0)
        vis[hole] = (0, 255, 255)
        Image.fromarray(vis).save(OUT + f'alpha_{name}_{v}.png')

# face crops
box = (470, 420, 770, 780)
crops = []
for d in (BASE, A, C):
    im = Image.open(d + '01_front.png').convert('RGBA').crop(box)
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    crops.append(bg.convert('RGB').resize((im.size[0] * 2, im.size[1] * 2), Image.NEAREST))
W, H = crops[0].size
sheet = Image.new('RGB', (W * 3, H), 'white')
for i, c in enumerate(crops):
    dr = ImageDraw.Draw(c)
    for y in range(0, H, 20):
        dr.line([(0, y), (6, y)], fill=(255, 0, 0))
    for y in range(0, H, 100):
        dr.line([(0, y), (W, y)], fill=(255, 0, 0))
        dr.text((8, y + 2), str(box[1] + y // 2), fill=(255, 255, 0))
    for x in range(0, W, 100):
        dr.line([(x, 0), (x, H)], fill=(0, 255, 0))
        dr.text((x + 2, H - 12), str(box[0] + x // 2), fill=(0, 255, 0))
    sheet.paste(c, (i * W, 0))
sheet.save(OUT + 'face_grid.png')

# blend overlay base edges on painted
for name, d in (('A', A), ('C', C)):
    b = np.array(Image.open(BASE + '01_front.png').convert('L')).astype(float)
    gy, gx = np.gradient(b)
    e = np.hypot(gx, gy) > 25
    p = np.array(Image.open(d + '01_front.png').convert('RGB'))
    p = p.copy()
    p[e] = (0, 255, 0)
    Image.fromarray(p).crop(box).resize((600, 720), Image.NEAREST).save(OUT + f'edges_{name}.png')
