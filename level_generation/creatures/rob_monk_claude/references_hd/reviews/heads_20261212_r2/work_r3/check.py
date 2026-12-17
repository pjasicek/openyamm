import sys
import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
BASE = ROOT + 'rise_of_baa/work_l1/head_bases/rob_monk_hood/'
SETS = {'A': ROOT + 'rob_monk_claude/references_hd/head/',
        'C': ROOT + 'rob_monk_claude/references_hd/head/tier_c/'}
WORK = ROOT + 'rob_monk_claude/references_hd/reviews/heads_20261212_r2/work_r3/'
VIEWS = ['01_front', '02_back', '03_left', '04_right']

for v in VIEWS:
    b = np.array(Image.open(BASE + v + '.png').convert('RGBA'))
    ba = b[..., 3]
    print(v, 'base', b.shape, 'alpha vals', np.unique(ba)[:5], '...', len(np.unique(ba)))
    for s, p in SETS.items():
        im = Image.open(p + v + '.png')
        print('  ', s, im.mode, im.size)
        a = np.array(im.convert('RGBA'))
        aa = a[..., 3]
        bm = ba > 127
        am = aa > 127
        inter = (bm & am).sum()
        union = (bm | am).sum()
        out = (am & ~bm).sum()
        holes = (bm & ~am).sum()
        partial_diff = (np.abs(aa.astype(int) - ba.astype(int)) > 8).sum()
        print('     IoU %.5f  paint-outside %d  holes %d  alpha|diff|>8 %d' % (inter / union, out, holes,
                                                                             partial_diff))
        # transparent pixels with colour (halo check)
        rgb = a[..., :3].astype(int)
        lowa = (aa > 0) & (aa < 255)
        print('     partial alpha px %d' % lowa.sum())
        # near-black opaque pixels inside alpha (holes painted black)
        inside = am
        lum = rgb.mean(axis=2)
        print('     opaque lum<12 px %d (%.2f%%)' % (((lum < 12) & inside).sum(),
                                                   100.0 * ((lum < 12) & inside).sum() / inside.sum()))
        # diff image: red=outside, blue=hole
        d = np.zeros(b.shape[:2] + (3,), np.uint8)
        d[bm] = (90, 90, 90)
        d[am & ~bm] = (255, 0, 0)
        d[bm & ~am] = (0, 128, 255)
        Image.fromarray(d).save(WORK + 'alphadiff_%s_%s.png' % (s, v))
