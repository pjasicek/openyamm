"""Alpha/cropping stats for master PNGs. Usage: python3 alpha_stats.py <png> [<png>...]"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage


def stats(path):
    im = Image.open(path)
    mode = im.mode
    im = im.convert('RGBA')
    a = np.asarray(im)[..., 3].astype(np.int32)
    rgb = np.asarray(im)[..., :3].astype(np.int32)
    h, w = a.shape
    n = a.size
    z = (a == 0).sum() / n
    f = (a == 255).sum() / n
    p = ((a > 0) & (a < 255)).sum() / n
    ys, xs = np.nonzero(a > 16)
    if len(xs) == 0:
        print(path, 'EMPTY')
        return
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    # main body component
    m = a > 128
    lab, k = ndimage.label(m)
    sizes = ndimage.sum(m, lab, range(1, k + 1)) if k else []
    big = int(np.argmax(sizes)) + 1 if k else 0
    body = lab == big
    bys, bxs = np.nonzero(body)
    # stray components (alpha > 16) not touching body
    m2 = a > 16
    lab2, k2 = ndimage.label(m2)
    bodylabels = set(np.unique(lab2[body])) - {0}
    stray = 0
    strayp = 0
    for i in range(1, k2 + 1):
        if i in bodylabels:
            continue
        stray += 1
        strayp += int((lab2 == i).sum()) if k2 < 3000 else 0
    # faint noise: 0<a<=16 far from body
    dist = ndimage.distance_transform_edt(~(a > 128))
    faint = ((a > 0) & (dist > 6)).sum()
    # fringe brightness: pixels with 0<a<255 within 3px of body; mean luminance vs interior edge
    ring = (a > 0) & (a < 255) & (dist <= 3)
    lum = rgb.mean(axis=2)
    fr = lum[ring].mean() if ring.any() else -1
    inner = body & (ndimage.binary_erosion(body, iterations=3) == 0)
    il = lum[inner].mean() if inner.any() else -1
    # rgb under alpha 0
    rgb0 = rgb[a == 0]
    rgb0max = int(rgb0.max()) if rgb0.size else 0
    print(f"{path.split('/references_hd/')[-1]}: mode={mode} {w}x{h} a0={z:.3f} a255={f:.3f} part={p:.4f} "
          f"bbox(a>16)=x{x0}-{x1} y{y0}-{y1} margins L{x0} R{w-1-x1} T{y0} B{h-1-y1} "
          f"body bbox x{bxs.min()}-{bxs.max()} y{bys.min()}-{bys.max()} h={bys.max()-bys.min()+1} "
          f"stray_comps={stray} stray_px={strayp} faint_far_px={faint} fringe_lum={fr:.0f} edge_lum={il:.0f} "
          f"rgb_under_a0_max={rgb0max}")


for p in sys.argv[1:]:
    stats(p)
