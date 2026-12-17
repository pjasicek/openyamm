import numpy as np
from PIL import Image
from scipy import ndimage

HEAD = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head'


def hornmask(path):
    M = np.asarray(Image.open(path).convert('RGBA')).astype(np.float32)
    rgb = M[..., :3]
    lum = rgb.mean(axis=2)
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    sat = (mx - mn) / np.maximum(mx, 1)
    m = (M[..., 3] > 128) & (lum > 95) & (sat < 0.45) & (rgb[..., 0] >= rgb[..., 1]) & (rgb[..., 2] <= rgb[..., 1] + 5)
    m = ndimage.binary_opening(m, iterations=2)
    m = ndimage.binary_closing(m, iterations=3)
    m = ndimage.binary_fill_holes(m)
    return m


def run(view, xs, y0, y1, label):
    hm = hornmask(f'{HEAD}/{view}.png')
    hr = hornmask(f'{HEAD}/input_renders/{view}.png')
    print('==', view, label)
    out = []
    for x in xs:
        cm = np.nonzero(hm[y0:y1, x])[0]
        cr = np.nonzero(hr[y0:y1, x])[0]
        tm = y0 + cm.min() if len(cm) else -1
        tr = y0 + cr.min() if len(cr) else -1
        bm = y0 + cm.max() if len(cm) else -1
        br = y0 + cr.max() if len(cr) else -1
        out.append((x, tr, tm, tm - tr, br, bm, bm - br))
    for o in out:
        print('  x %d  top render %d master %d (d %d)   bottom render %d master %d (d %d)' % o)


run('01_front', range(360, 470, 10), 400, 620, 'left horn (image left) near base')
run('01_front', range(560, 670, 10), 400, 620, 'right horn near base')
run('00_three_quarter', range(420, 660, 20), 380, 620, 'long horn')
run('04_right', range(560, 720, 15), 380, 620, 'near horn base')
run('03_left', range(300, 470, 15), 380, 620, 'near horn base')
