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
    m = ndimage.binary_opening(m, iterations=2)
    m = ndimage.binary_closing(m, iterations=3)
    m = ndimage.binary_fill_holes(m)
    return m


def hairmask(rgba):
    M = rgba.astype(np.float32)
    mx = M[..., :3].max(axis=2)
    m = (M[..., 3] > 128) & (mx < 45)
    m = ndimage.binary_opening(m, iterations=2)
    m = ndimage.binary_closing(m, iterations=2)
    return m


JOBS = [
    ('01_front', (330, 400, 700, 620), 3),
    ('00_three_quarter', (380, 380, 820, 640), 2),
    ('04_right', (540, 380, 760, 640), 3),
]

for view, box, s in JOBS:
    M = np.asarray(Image.open(f'{HEAD}/{view}.png').convert('RGBA'))
    R = np.asarray(Image.open(f'{HEAD}/input_renders/{view}.png').convert('RGBA'))
    hr = hornmask(R)
    edge = hr & ~ndimage.binary_erosion(hr)
    edge = ndimage.binary_dilation(edge)
    img = M.copy()
    bg = np.array([110, 110, 110], np.float32)
    a = img[..., 3:4].astype(np.float32) / 255
    comp = (img[..., :3] * a + bg * (1 - a)).astype(np.uint8)
    comp[edge] = (0, 255, 255)
    x0, y0, x1, y1 = box
    c = Image.fromarray(comp[y0:y1, x0:x1])
    c = c.resize((c.width * s, c.height * s), Image.NEAREST)
    c.save(f'{OUT}/contour_horn_{view}.png')
    print(view, c.size)
