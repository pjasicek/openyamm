import sys
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude/references_hd'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m282_claude/references_hd'
OUT = ROOT + '/reviews/work_r1'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
TIERS = {'A': ROOT, 'B': ROOT + '/tier_b', 'C': ROOT + '/tier_c'}


def base_mask(view):
    im = np.asarray(Image.open(f'{BASE}/{view}.png').convert('RGBA'))
    if im[..., 3].min() < 255:
        return im[..., 3] > 127
    return None


for tier, folder in TIERS.items():
    for view in VIEWS:
        img = Image.open(f'{folder}/{view}.png')
        a = np.asarray(img.convert('RGBA'))
        al = a[..., 3]
        h, w = al.shape
        corners = [al[0, 0], al[0, -1], al[-1, 0], al[-1, -1]]
        solid = al > 127
        semi = (al > 8) & (al < 248)
        ys, xs = np.nonzero(al > 8)
        bbox = (xs.min(), ys.min(), xs.max(), ys.max())
        margins = (bbox[0], bbox[1], w - 1 - bbox[2], h - 1 - bbox[3])
        lab, n = ndimage.label(al > 8)
        sizes = ndimage.sum(np.ones_like(al), lab, range(1, n + 1))
        main = sizes.max()
        stray = [(int(s)) for s in sizes if s < main]
        # semi-transparent px not adjacent to solid edge (floating haze)
        dil = ndimage.binary_dilation(solid, iterations=3)
        haze = semi & ~dil
        # white/bright halo along edge: edge ring pixels brightness
        ring = ndimage.binary_dilation(solid, iterations=2) & ~ndimage.binary_erosion(solid, iterations=2) & solid
        rgb = a[..., :3].astype(int)
        ringlum = rgb[ring].mean() if ring.any() else 0
        bodylum = rgb[ndimage.binary_erosion(solid, iterations=6)].mean()
        print(f'{tier} {view}: mode={img.mode} size={img.size} corners={corners} bbox={bbox} margins={margins} '
              f'solid={solid.sum()} semi={semi.sum()} haze={haze.sum()} comps={n} stray_px={sum(stray)} '
              f'largest_stray={max(stray) if stray else 0} ringlum={ringlum:.0f} bodylum={bodylum:.0f}')
        # composite on magenta for eyeballing
        bg = np.zeros_like(a[..., :3])
        bg[...] = (255, 0, 255)
        f = al[..., None] / 255.0
        comp = (a[..., :3] * f + bg * (1 - f)).astype(np.uint8)
        Image.fromarray(comp).save(f'{OUT}/{tier}_{view}_magenta.png')
        bm = base_mask(view)
        if bm is not None:
            inter = (bm & solid).sum()
            uni = (bm | solid).sum()
            ov = np.zeros((h, w, 3), np.uint8)
            ov[bm & solid] = (200, 200, 200)
            ov[bm & ~solid] = (255, 0, 0)
            ov[~bm & solid] = (0, 160, 255)
            Image.fromarray(ov).save(f'{OUT}/{tier}_{view}_overlay.png')
            ys2, xs2 = np.nonzero(solid)
            upper = np.zeros_like(solid)
            upper[: int(h * 0.47)] = True
            iu = ((bm & solid & upper).sum()) / max(1, ((bm | solid) & upper).sum())
            il = ((bm & solid & ~upper).sum()) / max(1, ((bm | solid) & ~upper).sum())
            print(f'    IoU full={inter / uni:.3f} upper(<0.47h)={iu:.3f} lower={il:.3f} '
                  f'base_only={(bm & ~solid).sum()} new_only={(~bm & solid).sum()}')
        else:
            print('    base has no alpha')
