import numpy as np
from PIL import Image
from scipy import ndimage

HEAD = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head'
OUT = HEAD + '/reviews/work_r3'
VIEWS = ['01_front', '00_three_quarter', '03_left', '02_back', '04_right']


def classes(rgba):
    rgb = rgba[..., :3].astype(np.float32)
    a = rgba[..., 3]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    lum = rgb.mean(axis=2)
    sat = (mx - mn) / np.maximum(mx, 1)
    inside = a >= 128
    cls = np.zeros(a.shape, np.uint8)
    hair = inside & (mx < 70) & (sat < 0.5)
    skin = inside & (r > 60) & (r > g * 1.6) & (r > b * 1.6) & ~hair
    horn = inside & (lum > 95) & (sat < 0.45) & (r >= g) & (g >= b * 0.95)
    fire = inside & (r > 200) & (g > 90) & (b < 120) & (sat > 0.5)
    cls[inside] = 9
    cls[hair] = 1
    cls[skin] = 2
    cls[horn] = 3
    cls[fire] = 4
    return cls


def smooth(mask, it=2):
    m = ndimage.binary_opening(mask, iterations=it)
    return ndimage.binary_closing(m, iterations=it)


pal = {0: (255, 255, 255), 1: (30, 30, 30), 2: (200, 40, 40), 3: (230, 210, 160), 4: (255, 150, 0), 9: (120, 120, 200)}

for v in VIEWS:
    M = np.asarray(Image.open(f'{HEAD}/{v}.png').convert('RGBA'))
    R = np.asarray(Image.open(f'{HEAD}/input_renders/{v}.png').convert('RGBA'))
    cm = classes(M)
    cr = classes(R)
    print('==', v)
    for c, name in [(1, 'hair'), (2, 'skin'), (3, 'horn')]:
        a = smooth(cm == c)
        b = smooth(cr == c)
        inter = (a & b).sum()
        union = (a | b).sum()
        iou = inter / max(union, 1)
        # boundary distance percentiles
        ba = a & ~ndimage.binary_erosion(a)
        bb = b & ~ndimage.binary_erosion(b)
        db = ndimage.distance_transform_edt(~bb)
        d = db[ba]
        print('  %-5s master %6d render %6d IoU %.3f  bdist p50 %.1f p95 %.1f max %.1f' %
              (name, a.sum(), b.sum(), iou, np.percentile(d, 50), np.percentile(d, 95), d.max()))
    for name, cc in [('master', cm), ('render', cr)]:
        img = np.zeros(cc.shape + (3,), np.uint8)
        for k, col in pal.items():
            img[cc == k] = col
        Image.fromarray(img).save(f'{OUT}/cls_{v}_{name}.png')
    # side by side horn mask diff
    a = smooth(cm == 3)
    b = smooth(cr == 3)
    ov = np.full((1024, 1024, 3), 255, np.uint8)
    ov[M[..., 3] > 0] = (225, 225, 225)
    ov[a & b] = (120, 120, 120)
    ov[a & ~b] = (255, 0, 0)
    ov[~a & b] = (0, 0, 255)
    Image.fromarray(ov).save(f'{OUT}/horn_diff_{v}.png')
    a = smooth(cm == 1)
    b = smooth(cr == 1)
    ov = np.full((1024, 1024, 3), 255, np.uint8)
    ov[M[..., 3] > 0] = (225, 225, 225)
    ov[a & b] = (120, 120, 120)
    ov[a & ~b] = (255, 0, 0)
    ov[~a & b] = (0, 0, 255)
    Image.fromarray(ov).save(f'{OUT}/hair_diff_{v}.png')

# eye positions: render yellow vs master bright cores
for v in ['01_front', '00_three_quarter', '03_left', '04_right']:
    M = np.asarray(Image.open(f'{HEAD}/{v}.png').convert('RGBA')).astype(np.int32)
    R = np.asarray(Image.open(f'{HEAD}/input_renders/{v}.png').convert('RGBA')).astype(np.int32)
    yr = (R[..., 0] > 180) & (R[..., 1] > 150) & (R[..., 2] < 80) & (R[..., 3] > 0)
    lab, n = ndimage.label(yr)
    cents = ndimage.center_of_mass(yr, lab, range(1, n + 1))
    sizes = ndimage.sum(yr, lab, range(1, n + 1))
    print(v, 'render yellow eye blobs:', [(tuple(int(x) for x in c[::-1]), int(s)) for c, s in zip(cents, sizes) if s > 15])
    # master hottest core: very bright yellow-orange
    core = (M[..., 0] > 240) & (M[..., 1] > 170) & (M[..., 3] > 0)
    lab, n = ndimage.label(core)
    cents = ndimage.center_of_mass(core, lab, range(1, n + 1))
    sizes = ndimage.sum(core, lab, range(1, n + 1))
    print(v, 'master hot cores:', [(tuple(int(x) for x in c[::-1]), int(s)) for c, s in zip(cents, sizes) if s > 15])
    # colour of fire
    fire = (M[..., 0] > 200) & (M[..., 1] > 60) & (M[..., 2] < 100) & (M[..., 3] > 0) & ((M[..., 0] - M[..., 2]) > 120)
    if fire.any():
        print('   fire px %d mean RGB %s' % (fire.sum(), M[fire][:, :3].mean(axis=0).round()))
        ys, xs = np.nonzero(fire)
        print('   fire bbox x %d-%d y %d-%d' % (xs.min(), xs.max(), ys.min(), ys.max()))
    if core.any():
        print('   core mean RGB %s' % M[core][:, :3].mean(axis=0).round())
