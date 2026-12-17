import numpy as np
from PIL import Image

D = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_devil_claude/references_hd/head/'


def stats(path, label):
    im = Image.open(path).convert('RGBA')
    a = np.array(im).astype(int)
    al = a[..., 3]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    if al.min() == 255:
        # opaque: treat grey background as transparent
        print(label, 'opaque', im.size, 'corner', a[2, 2, :3])
    red = (r > 110) & (r > g * 1.6) & (r > b * 1.6)
    grey = (abs(r - g) < 30) & (abs(g - b) < 30) & (r > 40) & (r < 200) & (al > 128)
    # horn columns: grey pixels in upper half
    H = a.shape[0]
    gy, gx = np.nonzero(grey[: int(H * 0.5)])
    ry, rx = np.nonzero(red)
    # skull width: red row width at row where horn roots are (median grey row)
    yel = (r > 200) & (g > 170) & (b < 120)
    ey, ex = np.nonzero(yel)
    eyes_w = ex.max() - ex.min() if len(ex) else 0
    span = gx.max() - gx.min()
    print('%s size %s horn span %d  eye x-extent %d  span/eyes %.2f  red top %d eye y %d' % (
        label, im.size, span, eyes_w, span / max(eyes_w, 1), ry.min(), int(ey.mean()) if len(ey) else -1))


stats(D + 'raw/input_front_head.png', 'input_front')
stats(D + '01_front.png', 'head_front')
stats(D + '02_back.png', 'head_back')
