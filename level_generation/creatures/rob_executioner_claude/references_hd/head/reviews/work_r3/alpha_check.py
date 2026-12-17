import numpy as np
from PIL import Image
from scipy import ndimage

HEAD = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head'
OUT = HEAD + '/reviews/work_r3'
VIEWS = ['01_front', '00_three_quarter', '03_left', '02_back', '04_right']


def boundary(mask):
    er = ndimage.binary_erosion(mask, border_value=0)
    return mask & ~er


def max_offset(a, b):
    # largest distance from a boundary pixel of a to the nearest boundary pixel of b, both ways
    ba = boundary(a)
    bb = boundary(b)
    db = ndimage.distance_transform_edt(~bb)
    da = ndimage.distance_transform_edt(~ba)
    ab = db[ba].max() if ba.any() else 0
    ba_ = da[bb].max() if bb.any() else 0
    return float(ab), float(ba_)


for v in VIEWS:
    m = Image.open(f'{HEAD}/{v}.png')
    r = Image.open(f'{HEAD}/input_renders/{v}.png')
    print('==', v, m.size, m.mode, '| render', r.size, r.mode)
    M = np.asarray(m.convert('RGBA')).astype(np.int32)
    R = np.asarray(r.convert('RGBA')).astype(np.int32)
    am = M[..., 3]
    ar = R[..., 3]
    vals_m = np.unique(am)
    semi_m = int(((am > 0) & (am < 255)).sum())
    semi_r = int(((ar > 0) & (ar < 255)).sum())
    print('  alpha values master: n=%d min=%d max=%d semi=%d | render semi=%d' %
          (len(vals_m), vals_m.min(), vals_m.max(), semi_m, semi_r))
    rgb_under0 = int((M[..., :3][am == 0] != 0).any(axis=1).sum())
    print('  master px alpha0 with RGB!=0:', rgb_under0)
    mm = am > 0
    rm = ar > 0
    inter = (mm & rm).sum()
    union = (mm | rm).sum()
    print('  area master %d render %d  IoU %.5f  xor %d' % (mm.sum(), rm.sum(), inter / union, (mm ^ rm).sum()))
    print('  identical alpha arrays:', bool((am == ar).all()))
    o1, o2 = max_offset(mm, rm)
    print('  max boundary offset master->render %.2f  render->master %.2f' % (o1, o2))
    # components
    lab, n = ndimage.label(mm)
    sizes = ndimage.sum(mm, lab, range(1, n + 1))
    order = np.argsort(sizes)[::-1]
    print('  components master:', n, 'sizes', [int(sizes[i]) for i in order[:8]])
    labr, nr = ndimage.label(rm)
    sizesr = ndimage.sum(rm, labr, range(1, nr + 1))
    orderr = np.argsort(sizesr)[::-1]
    print('  components render:', nr, 'sizes', [int(sizesr[i]) for i in orderr[:8]])
    # bbox
    ys, xs = np.nonzero(mm)
    print('  bbox master x %d-%d y %d-%d' % (xs.min(), xs.max(), ys.min(), ys.max()))
    ys, xs = np.nonzero(rm)
    print('  bbox render x %d-%d y %d-%d' % (xs.min(), xs.max(), ys.min(), ys.max()))
    # edge-touching
    print('  touches canvas edge:', bool(mm[0].any() or mm[-1].any() or mm[:, 0].any() or mm[:, -1].any()))
    # dark/near-black fringe on rim (inside, alpha 255, within 1px of boundary and very dark vs interior)
    b = boundary(mm)
    lum = M[..., :3].mean(axis=2)
    print('  rim px count %d, rim mean lum %.1f, rim frac lum<15: %.3f' % (b.sum(), lum[b].mean(), (lum[b] < 15).mean()))
    # diff overlay
    ov = np.zeros((1024, 1024, 3), np.uint8)
    ov[mm & rm] = (200, 200, 200)
    ov[mm & ~rm] = (255, 0, 0)
    ov[~mm & rm] = (0, 0, 255)
    Image.fromarray(ov).save(f'{OUT}/xor_{v}.png')

# mirror check 03 vs 04
L = np.asarray(Image.open(f'{HEAD}/03_left.png').convert('RGBA')).astype(np.int32)
Rr = np.asarray(Image.open(f'{HEAD}/04_right.png').convert('RGBA')).astype(np.int32)
Lf = L[:, ::-1]
both = (Lf[..., 3] > 0) & (Rr[..., 3] > 0)
best = None
for dx in range(-20, 21):
    sh = np.roll(Lf, dx, axis=1)
    both = (sh[..., 3] > 0) & (Rr[..., 3] > 0)
    d = np.abs(sh[..., :3] - Rr[..., :3])[both].mean()
    if best is None or d < best[1]:
        best = (dx, d, both.sum())
print('mirror 03 vs 04 best dx, mean abs RGB diff on overlap, overlap px:', best)
