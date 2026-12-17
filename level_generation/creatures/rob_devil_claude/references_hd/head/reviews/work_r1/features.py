import numpy as np
from PIL import Image

D = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_devil_claude/references_hd/head/'
for n in ['01_front', '00_three_quarter', '03_left', '04_right', '02_back']:
    a = np.array(Image.open(D + n + '.png').convert('RGBA')).astype(int)
    al = a[..., 3]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    red = (al > 128) & (r > 110) & (r > g * 1.6) & (r > b * 1.6)
    grey = (al > 128) & (abs(r - g) < 25) & (abs(g - b) < 25) & (r > 50) & (r < 200)
    ry, rx = np.nonzero(red)
    gy, gx = np.nonzero(grey)
    oy, ox = np.nonzero(al > 128)
    yel = (r > 200) & (g > 170) & (b < 120) & (al > 200)
    ey = np.nonzero(yel)[0]
    top = ry.min()
    bot = oy.max()
    # red pixels whose column ranges: skull top col
    print('%-17s skull_top %4d  base %4d  eye %4s  horn y %d..%d x %d..%d  red x %d..%d' % (
        n, top, bot, int(ey.mean()) if len(ey) else '-', gy.min(), gy.max(), gx.min(), gx.max(), rx.min(), rx.max()))
    # width of red per row at selected rows
    for y in (300, 400, 500, 600, 700, 800, 900, 1000):
        xs = np.nonzero(red[y])[0]
        if len(xs):
            print('     row %d red x %d..%d (w %d)' % (y, xs.min(), xs.max(), xs.max() - xs.min()))
