import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_archpriest_claude/references_hd/head')
OUT = HEAD / 'reviews' / 'work_r3'
names = ['01_front', '02_back', '03_left', '04_right']
ims = {}
for n in names:
    im = Image.open(HEAD / f'{n}.png')
    print(n, im.mode, im.size)
    a = np.array(im.convert('RGBA'))
    ims[n] = a
    al = a[..., 3]
    print('  alpha 0:', int((al == 0).sum()), ' 255:', int((al == 255).sum()),
          ' partial:', int(((al > 0) & (al < 255)).sum()), ' 1-15:', int(((al > 0) & (al < 16)).sum()))
    solid = al > 127
    filled = ndimage.binary_fill_holes(solid)
    holes = filled & ~solid
    lab, nh = ndimage.label(holes)
    sizes = ndimage.sum(holes, lab, range(1, nh + 1)) if nh else []
    big = sorted([int(s) for s in sizes], reverse=True)[:8]
    print('  interior holes px:', int(holes.sum()), ' count:', nh, ' largest:', big)
    if holes.any():
        ys, xs = np.nonzero(holes)
        print('  hole bbox x', xs.min(), xs.max(), 'y', ys.min(), ys.max())
    # concavities open to border are not holes; also check alpha<128 inside convex row spans
    # row-wise width profile
    rows = solid.any(axis=1)
    ys = np.nonzero(rows)[0]
    print('  bbox y', ys.min(), ys.max())
    for y in range(100, 1254, 100):
        xs = np.nonzero(solid[y])[0]
        if len(xs):
            gaps = int((~solid[y, xs.min():xs.max() + 1]).sum())
            print(f'   y{y}: x {xs.min()}-{xs.max()} w {xs.max()-xs.min()+1} gaps {gaps}')
    # semi-transparent pixels colour (fringe)
    edge = (al > 0) & (al < 255)
    if edge.any():
        print('  fringe mean rgb', a[edge][:, :3].mean(axis=0).round(1))
    # hole mask image
    vis = Image.fromarray((holes * 255).astype(np.uint8))
    vis.save(OUT / f'holes_{n}.png')

# composite on mid grey for viewing and a strip with guide lines
def on_grey(a, g=128):
    rgb = a[..., :3].astype(float)
    al = a[..., 3:4].astype(float) / 255
    return Image.fromarray((rgb * al + g * (1 - al)).astype(np.uint8))

strip = Image.new('RGB', (1254 * 4, 1254), (128, 128, 128))
for i, n in enumerate(['03_left', '01_front', '04_right', '02_back']):
    strip.paste(on_grey(ims[n]), (i * 1254, 0))
d = ImageDraw.Draw(strip)
for y in range(0, 1254, 50):
    d.line([(0, y), (1254 * 4, y)], fill=(255, 0, 0) if y % 100 == 0 else (0, 160, 255), width=1)
    d.text((2, y + 2), str(y), fill=(255, 255, 0))
strip.save(OUT / 'guides_strip.png')
# half-size for reading
strip.resize((1254 * 2, 627)).save(OUT / 'guides_strip_half.png')
# face crops at full res with guides
for n, box in [('01_front', (380, 250, 880, 780)), ('03_left', (180, 250, 680, 780)),
               ('04_right', (600, 250, 1100, 780))]:
    c = on_grey(ims[n]).crop(box)
    dc = ImageDraw.Draw(c)
    for y in range(box[1] - box[1] % 25, box[3], 25):
        yy = y - box[1]
        dc.line([(0, yy), (500, yy)], fill=(255, 0, 0) if y % 100 == 0 else (0, 200, 255), width=1)
        dc.text((2, yy + 1), str(y), fill=(255, 255, 0))
    c.save(OUT / f'face_{n}.png')
