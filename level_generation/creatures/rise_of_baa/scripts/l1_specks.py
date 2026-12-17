"""Find specks: small alpha islands (separate opaque pieces), and small edge pixels clusters whose colour stands out
from the 7x7 median of the opaque pixels around them (pale or dark dots along the hair edge, or inside).

    l1_specks.py <image.png> [--edge 6] [--thresh 70] [--maxarea 120] [--fix out.png]

--fix writes a copy with the islands removed (alpha 0, RGB 0) and the outlier clusters replaced by the median.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

ap = argparse.ArgumentParser()
ap.add_argument("image")
ap.add_argument("--edge", type=int, default=6, help="only look this close to the outline (0 = everywhere)")
ap.add_argument("--thresh", type=float, default=70)
ap.add_argument("--maxarea", type=int, default=120)
ap.add_argument("--fix", default="")
args = ap.parse_args()
im = np.asarray(Image.open(args.image).convert("RGBA")).astype(np.float32)
a = im[..., 3]
op = a >= 128
lab, n = ndimage.label(a > 0)
sizes = ndimage.sum(np.ones_like(a), lab, range(1, n + 1))
main = int(np.argmax(sizes)) + 1
islands = [(i + 1, int(s)) for i, s in enumerate(sizes) if i + 1 != main]
print(f"{args.image}: {len(islands)} alpha islands, {sum(s for _, s in islands)} px")
for i, s in sorted(islands, key=lambda t: -t[1])[:12]:
    ys, xs = np.nonzero(lab == i)
    print(f"   island {s} px at x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}")
med = np.stack([ndimage.median_filter(im[..., c], size=7) for c in range(3)], -1)
diff = np.abs(im[..., :3] - med).sum(-1)
cand = op & (diff > args.thresh)
if args.edge:
    near = ndimage.distance_transform_edt(op) <= args.edge
    cand &= near
cl, m = ndimage.label(ndimage.binary_dilation(cand, iterations=1) & op)
areas = ndimage.sum(np.ones_like(a), cl, range(1, m + 1))
small = [i + 1 for i, s in enumerate(areas) if s <= args.maxarea]
print(f"   {len(small)} outlier clusters (<= {args.maxarea} px) within {args.edge or 'any'} px of the edge")
for i in small[:40]:
    ys, xs = np.nonzero(cl == i)
    c = im[ys, xs, :3].mean(0)
    print(f"   cluster {len(ys)} px at ({int(xs.mean())},{int(ys.mean())}) colour {tuple(int(v) for v in c)}")
if args.fix:
    out = im.copy()
    for i, _ in islands:
        out[lab == i] = 0
    mask = np.isin(cl, small)
    out[mask, :3] = med[mask]
    Image.fromarray(np.round(np.clip(out, 0, 255)).astype(np.uint8)).save(args.fix)
    print(f"   wrote {args.fix}")
