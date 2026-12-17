import sys
import numpy as np
from PIL import Image, ImageDraw

D = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_devil_claude/references_hd/head/'
W = D + 'reviews/work_r1/'
names = ['01_front', '00_three_quarter', '03_left', '04_right', '02_back']
ims = {}
for n in names:
    im = Image.open(D + n + '.png')
    print(n, im.mode, im.size)
    a = np.array(im.convert('RGBA'))
    al = a[..., 3]
    print('  alpha hist: 0=%d 1-15=%d 16-254=%d 255=%d' % ((al == 0).sum(), ((al > 0) & (al < 16)).sum(),
                                                         ((al >= 16) & (al < 255)).sum(), (al == 255).sum()))
    # border alpha
    print('  border max alpha', max(al[0].max(), al[-1].max(), al[:, 0].max(), al[:, -1].max()))
    # semi-transparent edge pixels brightness (white halo check)
    edge = (al > 0) & (al < 200)
    if edge.any():
        print('  edge mean rgb', a[edge][:, :3].mean(0).round(1))
    # yellow eye pixels: R>200,G>180,B<120
    rgb = a[..., :3].astype(int)
    yel = (rgb[..., 0] > 200) & (rgb[..., 1] > 170) & (rgb[..., 2] < 120) & (al > 200)
    ys, xs = np.nonzero(yel)
    if len(ys):
        print('  yellow px %d  y %d..%d  x %d..%d  ymean %.0f' % (len(ys), ys.min(), ys.max(), xs.min(), xs.max(), ys.mean()))
    # red skin row profile: per row, width of opaque
    rows = (al > 128).sum(1)
    ims[n] = im.convert('RGBA')

# composite strip with horizontal guide lines
lines = [int(x) for x in sys.argv[1:]] if len(sys.argv) > 1 else [200, 495, 545, 650, 725, 860]
s = 0.5
tile = int(1254 * s)
strip = Image.new('RGBA', (tile * 5, tile), (128, 128, 128, 255))
for i, n in enumerate(names):
    t = ims[n].resize((tile, tile))
    strip.alpha_composite(t, (i * tile, 0))
dr = ImageDraw.Draw(strip)
for y in lines:
    dr.line([(0, y * s), (tile * 5, y * s)], fill=(0, 255, 255, 255), width=1)
strip.convert('RGB').save(W + 'lines.png')
