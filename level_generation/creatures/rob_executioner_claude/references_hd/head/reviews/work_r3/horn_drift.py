import numpy as np
from PIL import Image
from scipy import ndimage

HEAD = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head'
OUT = HEAD + '/reviews/work_r3'


def hornmask(rgba):
    M = rgba.astype(np.float32)
    rgb = M[..., :3]
    lum = rgb.mean(axis=2)
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    sat = (mx - mn) / np.maximum(mx, 1)
    m = (M[..., 3] > 128) & (lum > 95) & (sat < 0.45) & (rgb[..., 0] >= rgb[..., 1]) & (rgb[..., 2] <= rgb[..., 1] + 5)
    m = ndimage.binary_closing(ndimage.binary_opening(m, iterations=2), iterations=3)
    m = ndimage.binary_fill_holes(m)
    lab, n = ndimage.label(m)
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    keep = np.zeros(n + 1, bool)
    keep[1:] = sizes > 3000
    return keep[lab]


for view in ['01_front', '00_three_quarter', '03_left', '04_right', '02_back']:
    M = np.asarray(Image.open(f'{HEAD}/{view}.png').convert('RGBA'))
    R = np.asarray(Image.open(f'{HEAD}/input_renders/{view}.png').convert('RGBA'))
    hm = hornmask(M)
    hr = hornmask(R)
    alpha_in = ndimage.binary_erosion(R[..., 3] > 128, iterations=4)  # ignore the outer rim
    d_out = ndimage.distance_transform_edt(~hr)  # distance of master horn px from render horn
    d_in = ndimage.distance_transform_edt(~hm)   # distance of render horn px from master horn
    extra = hm & alpha_in & (d_out > 4)
    missing = hr & alpha_in & (d_in > 4)
    print('%-17s horn px master %6d render %6d | master horn >4px outside render horn: %5d px, max %.0f px | '
          'render horn >4px from master horn: %5d px, max %.0f px' %
          (view, hm.sum(), hr.sum(), extra.sum(), d_out[hm & alpha_in].max(), missing.sum(),
           d_in[hr & alpha_in].max()))
    lab, n = ndimage.label(extra)
    if n:
        sizes = ndimage.sum(extra, lab, range(1, n + 1))
        boxes = ndimage.find_objects(lab)
        big = [(int(s), (b[1].start, b[0].start, b[1].stop, b[0].stop)) for s, b in zip(sizes, boxes) if s > 150]
        print('    extra blobs >150px (size, x0,y0,x1,y1):', big)
    lab, n = ndimage.label(missing)
    if n:
        sizes = ndimage.sum(missing, lab, range(1, n + 1))
        boxes = ndimage.find_objects(lab)
        big = [(int(s), (b[1].start, b[0].start, b[1].stop, b[0].stop)) for s, b in zip(sizes, boxes) if s > 150]
        print('    missing blobs >150px:', big)
