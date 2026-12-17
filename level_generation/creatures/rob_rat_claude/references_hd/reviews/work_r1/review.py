import sys
import os
import numpy as np
from PIL import Image

# usage: review.py <project_refs_dir> <base_refs_dir> <maestroA> <maestroC> <outdir>
refs, base, mA, mC, out = sys.argv[1:6]
views = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def onbg(im, col):
    bg = Image.new('RGBA', im.size, col)
    bg.alpha_composite(im)
    return bg.convert('RGB')


for tag, mpath in (('A', mA), ('C', mC)):
    m = Image.open(mpath).convert('RGBA')
    w, h = m.size
    m = onbg(m, (128, 128, 128, 255))
    half = w // 2
    m.crop((0, 0, half + 60, h)).resize(((half + 60) * 3, h * 3), Image.NEAREST).save(f'{out}/maestro_{tag}_l.png')
    m.crop((half - 60, 0, w, h)).resize(((w - half + 60) * 3, h * 3), Image.NEAREST).save(f'{out}/maestro_{tag}_r.png')

for tier, sub in (('A', ''), ('C', 'tier_c')):
    for v in views:
        p = os.path.join(refs, sub, v + '.png')
        b = Image.open(os.path.join(base, v + '.png')).convert('RGBA')
        n = Image.open(p)
        mode = n.mode
        n = n.convert('RGBA')
        na = np.array(n)
        ba = np.array(b)
        a = na[..., 3]
        bal = ba[..., 3]
        semi = ((a > 0) & (a < 255)).sum()
        inter = ((a > 127) & (bal > 127)).sum()
        union = ((a > 127) | (bal > 127)).sum()
        rgb0 = na[a == 0][:, :3]
        # halo: bright near-white pixels with partial alpha
        edge = (a > 0) & (a < 200)
        white_edge = (edge & (na[..., :3].min(axis=2) > 200)).sum()
        ys, xs = np.nonzero(a > 0)
        bbox = (xs.min(), ys.min(), xs.max(), ys.max())
        touch = xs.min() == 0 or ys.min() == 0 or xs.max() == n.width - 1 or ys.max() == n.height - 1
        print(f'{tier} {v}: size={n.size} mode={mode} iou={inter / union:.4f} semi={semi} '
              f'rgb_under_a0_max={rgb0.max() if len(rgb0) else 0} white_edge={white_edge} bbox={bbox} touch={touch}')
        side = Image.new('RGB', (n.width * 2, n.height), (128, 128, 128))
        side.paste(onbg(b, (128, 128, 128, 255)), (0, 0))
        side.paste(onbg(n, (128, 128, 128, 255)), (n.width, 0))
        side.save(f'{out}/{tier}_{v}_side.png')
        onbg(n, (255, 0, 255, 255)).save(f'{out}/{tier}_{v}_mag.png')
