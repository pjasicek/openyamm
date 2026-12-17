import sys
import numpy as np
from PIL import Image
from scipy import ndimage

root = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_wolf_raider_claude/references_hd/'
out = root + 'reviews/work_r2/'
for name in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    im = Image.open(root + name + '.png')
    a = np.array(im.convert('RGBA'))
    al = a[:, :, 3]
    h, w = al.shape
    solid = al >= 128
    lab, n = ndimage.label(al > 0)
    sizes = ndimage.sum(np.ones_like(al), lab, range(1, n + 1))
    big = int(np.argmax(sizes)) + 1
    main = lab == big
    # pixels with alpha>0 outside the main component, and dilated main
    near = ndimage.binary_dilation(main, iterations=6)
    stray = (al > 0) & ~main
    far_stray = (al > 0) & ~near
    partial = (al > 0) & (al < 255)
    ys, xs = np.where(al > 0)
    sys_ = np.where(solid)
    print(name, im.mode, im.size,
          'bbox_any', xs.min(), ys.min(), w - 1 - xs.max(), h - 1 - ys.max(),
          'bbox_solid', sys_[1].min(), sys_[0].min(), w - 1 - sys_[1].max(), h - 1 - sys_[0].max())
    print('   comps', n, 'main px', int(sizes[big - 1]), 'stray px', int(stray.sum()),
          'stray>=32', int((stray & (al >= 32)).sum()), 'stray max a', int(al[stray].max()) if stray.any() else 0,
          'partial px', int(partial.sum()), 'partial frac of fg', round(partial.sum() / max(1, (al > 0).sum()), 3))
    # RGB under alpha 0
    zero = al == 0
    print('   rgb under a0 max', int(a[zero][:, :3].max()) if zero.any() else -1)
    # light halo: edge pixels (partial) brightness
    edge = partial & main
    if edge.any():
        lum = a[edge][:, :3].mean(axis=1)
        print('   edge lum mean', round(float(lum.mean()), 1), 'frac>200', round(float((lum > 200).mean()), 3))
    vis = np.zeros((h, w, 3), np.uint8)
    vis[al > 0] = (60, 60, 60)
    vis[solid] = (140, 140, 140)
    vis[stray & (al >= 1)] = (255, 0, 0)
    vis[ndimage.binary_dilation(stray, iterations=2) & ~solid] = (255, 0, 0)
    Image.fromarray(vis).save(out + 'alpha_' + name + '.png')
