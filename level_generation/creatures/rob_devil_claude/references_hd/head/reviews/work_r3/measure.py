import numpy as np
from PIL import Image, ImageDraw

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_devil_claude/references_hd/'
OUT = ROOT + 'head/reviews/work_r3/'
NAMES = ['01_front', '00_three_quarter', '03_left', '04_right', '02_back']

for n in NAMES:
    a = np.array(Image.open(ROOT + 'head/' + n + '.png')).astype(int)
    al = a[..., 3]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    eye = (al > 200) & (r > 200) & (g > 170) & (b < 120)
    ys, xs = np.nonzero(eye)
    edge = (al > 16) & (al < 200)
    er = a[edge][:, :3].mean(axis=0) if edge.any() else None
    # skin in a horizontal band: rows with red dominant
    skin = (al > 250) & (r > 120) & (g < 90) & (b < 90)
    sy, sx = np.nonzero(skin)
    # horn (grey): r,g,b close, mid
    horn = (al > 250) & (abs(r - g) < 25) & (abs(g - b) < 25) & (r > 50) & (r < 200)
    hy, hx = np.nonzero(horn)
    print(n)
    if len(ys):
        print('  eye px', len(ys), 'y range', ys.min(), ys.max(), 'mean y %.0f' % ys.mean(),
              'x range', xs.min(), xs.max())
    print('  skin top y', sy.min(), 'skin bottom', sy.max(), 'skin mean rgb', a[skin][:, :3].mean(axis=0).round())
    print('  horn top y', hy.min(), 'horn x range', hx.min(), hx.max(), 'horn mean rgb', a[horn][:, :3].mean(axis=0).round())
    print('  edge mean rgb', None if er is None else er.round(), 'edge count', edge.sum())
    # silhouette width per rows
    for y in (300, 400, 500, 600, 700, 800, 900, 1000, 1100):
        row = np.nonzero(al[y] > 128)[0]
        print('   row', y, (row.min(), row.max()) if len(row) else None)

# Overlay sheet: front | left | right | three-quarter with horizontal guide lines, on grey
ims = [Image.open(ROOT + 'head/' + n + '.png').convert('RGBA') for n in NAMES]
W = 1254
sheet = Image.new('RGBA', (W * 5, W), (128, 128, 128, 255))
for i, im in enumerate(ims):
    sheet.alpha_composite(im, (i * W, 0))
d = ImageDraw.Draw(sheet)
for y in range(0, W, 50):
    d.line([(0, y), (W * 5, y)], fill=(0, 255, 255, 120) if y % 100 else (0, 0, 255, 200), width=1)
sheet = sheet.resize((W * 5 // 2, W // 2), Image.LANCZOS)
sheet.save(OUT + 'guides_sheet.png')

# Body master head crops (top of image) vs head masters
crops = []
for n in NAMES:
    b = Image.open(ROOT + n + '.png').convert('RGBA')
    al = np.array(b)[..., 3]
    ys = np.nonzero(al.max(axis=1) > 128)[0]
    top = ys.min()
    xs = np.nonzero(al[top:top + 260].max(axis=0) > 128)[0]
    cx = (xs.min() + xs.max()) // 2
    c = b.crop((cx - 150, top - 10, cx + 150, top + 290)).resize((600, 600), Image.LANCZOS)
    crops.append(c)
cmp_sheet = Image.new('RGBA', (600 * 5, 1200), (128, 128, 128, 255))
for i, (c, im) in enumerate(zip(crops, ims)):
    cmp_sheet.alpha_composite(c, (i * 600, 0))
    cmp_sheet.alpha_composite(im.resize((600, 600), Image.LANCZOS), (i * 600, 600))
cmp_sheet.save(OUT + 'body_vs_head.png')
