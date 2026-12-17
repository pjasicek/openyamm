import numpy as np
from PIL import Image
from scipy import ndimage

HEAD = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head'
OUT = HEAD + '/reviews/work_r3'


def masks(rgba):
    M = rgba.astype(np.float32)
    rgb = M[..., :3]
    lum = rgb.mean(axis=2)
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    sat = (mx - mn) / np.maximum(mx, 1)
    inside = M[..., 3] > 128
    horn = inside & (lum > 95) & (sat < 0.45) & (rgb[..., 0] >= rgb[..., 1]) & (rgb[..., 2] <= rgb[..., 1] + 5)
    horn = ndimage.binary_fill_holes(ndimage.binary_closing(ndimage.binary_opening(horn, iterations=2), iterations=3))
    hair = inside & (mx < 45)
    hair = ndimage.binary_closing(ndimage.binary_opening(hair, iterations=2), iterations=2)
    return horn, hair


def edge(m):
    e = m & ~ndimage.binary_erosion(m)
    return ndimage.binary_dilation(e)


for view in ['01_front', '00_three_quarter', '03_left', '04_right', '02_back']:
    M = np.asarray(Image.open(f'{HEAD}/{view}.png').convert('RGBA'))
    R = np.asarray(Image.open(f'{HEAD}/input_renders/{view}.png').convert('RGBA'))
    horn, hair = masks(R)
    a = M[..., 3:4].astype(np.float32) / 255
    comp = (M[..., :3] * a + 110 * (1 - a)).astype(np.uint8)
    comp[edge(hair)] = (0, 255, 0)
    comp[edge(horn)] = (0, 255, 255)
    ys, xs = np.nonzero(M[..., 3] > 0)
    box = (max(xs.min() - 10, 0), max(ys.min() - 10, 0), min(xs.max() + 10, 1023), min(ys.max() + 10, 1023))
    Image.fromarray(comp).crop(box).save(f'{OUT}/contours_{view}.png')
    print(view, box)
