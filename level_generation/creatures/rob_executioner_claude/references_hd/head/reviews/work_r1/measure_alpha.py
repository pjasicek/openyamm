"""Alpha and outline checks of the Executioner head masters against the input renders (reviewer 1)."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head')
OUT = HEAD / 'reviews/work_r1'
VIEWS = ('01_front', '00_three_quarter', '03_left', '02_back', '04_right')


def load(path: Path) -> np.ndarray:
    im = Image.open(path)
    print(f'  {path.parent.name}/{path.name}: size {im.size} mode {im.mode}')
    return np.asarray(im.convert('RGBA'))


def boundary(mask: np.ndarray) -> np.ndarray:
    return mask & ~ndimage.binary_erosion(mask)


for view in VIEWS:
    print(f'== {view}')
    m = load(HEAD / f'{view}.png')
    r = load(HEAD / 'input_renders' / f'{view}.png')
    am = m[..., 3]
    ar = r[..., 3]
    uniq_m = np.unique(am)
    partial_m = int(((am > 0) & (am < 255)).sum())
    partial_r = int(((ar > 0) & (ar < 255)).sum())
    print(f'  master alpha values: {len(uniq_m)} distinct, min {uniq_m.min()} max {uniq_m.max()}, '
          f'partial px {partial_m}; render partial px {partial_r}')
    zero = am == 0
    rgb_under_zero = m[..., :3][zero]
    print(f'  master RGB under alpha 0: max {rgb_under_zero.max() if rgb_under_zero.size else 0}, '
          f'nonzero px {int((rgb_under_zero.sum(axis=1) > 0).sum())}')
    # Opaque masks.
    mm = am >= 128
    mr = ar >= 128
    inter = int((mm & mr).sum())
    union = int((mm | mr).sum())
    print(f'  opaque px master {int(mm.sum())} render {int(mr.sum())}; IoU {inter / union:.5f}; '
          f'master-only {int((mm & ~mr).sum())} render-only {int((~mm & mr).sum())}')
    exact = int((am != ar).sum())
    print(f'  alpha pixels differing from render alpha: {exact}; max abs diff {int(np.abs(am.astype(int) - ar.astype(int)).max())}')
    # Boundary offsets (symmetric Hausdorff of the boundary pixel sets).
    bm = boundary(mm)
    br = boundary(mr)
    dist_to_br = ndimage.distance_transform_edt(~br)
    dist_to_bm = ndimage.distance_transform_edt(~bm)
    d1 = dist_to_br[bm]
    d2 = dist_to_bm[br]
    print(f'  boundary offset master->render max {d1.max():.2f} p99 {np.percentile(d1, 99):.2f} mean {d1.mean():.3f}; '
          f'render->master max {d2.max():.2f}')
    # Connected components (strays) of the master.
    lab, n = ndimage.label(mm, structure=np.ones((3, 3)))
    sizes = ndimage.sum(mm, lab, range(1, n + 1))
    order = np.argsort(sizes)[::-1]
    comp = []
    for idx in order[:8]:
        ys, xs = np.where(lab == idx + 1)
        comp.append(f'{int(sizes[idx])}px@x{xs.min()}-{xs.max()},y{ys.min()}-{ys.max()}')
    print(f'  master components {n}: {"; ".join(comp)}')
    labr, nr = ndimage.label(mr, structure=np.ones((3, 3)))
    sizesr = ndimage.sum(mr, labr, range(1, nr + 1))
    print(f'  render components {nr}: sizes {sorted([int(s) for s in sizesr], reverse=True)[:8]}')
    # Bounding box / crop check.
    ys, xs = np.where(am > 0)
    print(f'  master bbox x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()} (touches edge: '
          f'{xs.min() == 0 or ys.min() == 0 or xs.max() == 1023 or ys.max() == 1023})')
    # Edge-colour check: light halo pixels on the master's boundary (white matte left from generation).
    rgb = m[..., :3].astype(int)
    edge_rgb = rgb[bm]
    lum = edge_rgb.mean(axis=1)
    print(f'  master boundary px {int(bm.sum())}: mean lum {lum.mean():.1f}, >200 lum {int((lum > 200).sum())}, '
          f'>230 lum {int((lum > 230).sum())}')
    # Difference overlay: green master-only, magenta render-only.
    ov = np.zeros((1024, 1024, 3), np.uint8) + 255
    ov[mm & mr] = (200, 200, 200)
    ov[mm & ~mr] = (0, 170, 0)
    ov[~mm & mr] = (220, 0, 220)
    Image.fromarray(ov).save(OUT / f'outline_diff_{view}.png')
