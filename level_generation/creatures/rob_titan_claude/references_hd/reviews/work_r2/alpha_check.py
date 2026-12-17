"""Alpha and canvas checks for master images.

usage: alpha_check.py IMG [IMG ...]
Prints size, alpha value counts, stray alpha>0 pieces outside the largest piece, RGB under alpha 0,
whether the figure touches the canvas edge, and a bright-halo measure on the outline.
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

for p in sys.argv[1:]:
    im = np.asarray(Image.open(p).convert('RGBA')).astype(np.int32)
    h, w = im.shape[:2]
    a = im[..., 3]
    rgb = im[..., :3]
    solid = a > 0
    lab, n = ndimage.label(solid)
    sizes = ndimage.sum(solid, lab, range(1, n + 1)) if n else []
    big = int(np.argmax(sizes)) + 1 if n else 0
    stray = int(solid.sum() - (sizes[big - 1] if n else 0))
    pieces = int(n - 1) if n else 0
    partial = int(((a > 0) & (a < 255)).sum())
    under0 = int(((a == 0) & (rgb.sum(-1) > 0)).sum())
    ys, xs = np.nonzero(a > 8)
    bbox = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if len(xs) else None
    touches = bbox is not None and (bbox[0] == 0 or bbox[1] == 0 or bbox[2] == w - 1 or bbox[3] == h - 1)
    # halo: mean luminance of outline pixels (alpha>128 bordering alpha<=128) vs interior
    op = a > 128
    edge = op & ~ndimage.binary_erosion(op, iterations=2)
    inner = ndimage.binary_erosion(op, iterations=12)
    lum = rgb @ np.array([0.299, 0.587, 0.114])
    le = float(lum[edge].mean()) if edge.any() else 0
    li = float(lum[inner].mean()) if inner.any() else 0
    white_edge = float((lum[edge] > 225).mean() * 100) if edge.any() else 0
    print(f"{p.split('/creatures/')[-1]}: {w}x{h} bbox={bbox} touches_edge={touches} "
          f"stray_px={stray} pieces={pieces} partial_alpha={partial} rgb_under_a0={under0} "
          f"edge_lum={le:.0f} inner_lum={li:.0f} white_edge%={white_edge:.1f}")
