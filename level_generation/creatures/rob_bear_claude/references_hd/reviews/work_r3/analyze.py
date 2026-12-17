import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

root = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_bear_claude/references_hd')
work = root / 'reviews' / 'work_r3'
names = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
for n in names:
    im = Image.open(root / f'{n}.png')
    a = np.array(im.convert('RGBA'))
    al = a[..., 3]
    h, w = al.shape
    solid = al > 128
    lab, cnt = ndimage.label(al > 0)
    sizes = ndimage.sum(np.ones_like(al), lab, range(1, cnt + 1)) if cnt else []
    main = int(np.argmax(sizes)) + 1 if cnt else 0
    stray = (lab > 0) & (lab != main)
    ys, xs = np.nonzero(solid)
    # floor: lowest solid rows per column clusters
    bottom = ys.max()
    print(n, im.mode, im.size,
          'clear %.3f semi %.3f' % ((al == 0).mean(), ((al > 0) & (al < 255)).mean()),
          'bbox x %d-%d y %d-%d' % (xs.min(), xs.max(), ys.min(), ys.max()),
          'margins L%d R%d T%d B%d' % (xs.min(), w - 1 - xs.max(), ys.min(), h - 1 - ys.max()),
          'components', cnt, 'stray px', int(stray.sum()), 'stray max alpha', int(al[stray].max()) if stray.any() else 0,
          'rgb under a0 max', int(a[al == 0][:, :3].max()))
    # body extents for consistency
    bw = xs.max() - xs.min()
    bh = ys.max() - ys.min()
    print('   w/h %d/%d ratio %.3f' % (bw, bh, bw / bh))
    # alpha visualisation: stray components in red on grey
    vis = np.full((h, w, 3), 128, np.uint8)
    vis[al > 0] = [255, 255, 255]
    vis[stray] = [255, 0, 0]
    Image.fromarray(vis).save(work / f'alpha_{n}.png')
    # lowest solid pixel per paw: columns bottom profile
    colbottom = np.where(solid.any(axis=0), h - 1 - np.argmax(solid[::-1], axis=0), -1)
    np.save(work / f'colbottom_{n}.npy', colbottom)

# paw crops at 2x
crops = {
    '00_three_quarter': [(240, 760, 680, 930), (760, 780, 1140, 930)],
    '01_front': [(450, 760, 1090, 910)],
    '02_back': [(540, 740, 1000, 900)],
    '03_left': [(400, 740, 720, 880), (880, 740, 1180, 880)],
    '04_right': [(330, 760, 630, 910), (830, 760, 1130, 910)],
}
for n, boxes in crops.items():
    im = Image.open(root / f'{n}.png').convert('RGBA')
    for i, b in enumerate(boxes):
        c = im.crop(b)
        bg = Image.new('RGBA', c.size, (150, 150, 150, 255))
        bg.alpha_composite(c)
        bg = bg.resize((c.width * 2, c.height * 2), Image.LANCZOS)
        bg.convert('RGB').save(work / f'paw_{n}_{i}.png')
