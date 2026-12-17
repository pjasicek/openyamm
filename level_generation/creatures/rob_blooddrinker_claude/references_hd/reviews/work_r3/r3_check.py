"""Reviewer 3 checks: alpha stats, specks, margins, and an overlay against a base master.

usage: python3 r3_check.py <out_dir> <master.png> [<base.png>]
Writes <out_dir>/<stem>_gray.png (master over mid grey, base outline in cyan if given)
and prints one stats line.
"""
import sys
import os
import numpy as np
from PIL import Image
from scipy import ndimage


def main():
    outDir = sys.argv[1]
    path = sys.argv[2]
    basePath = sys.argv[3] if len(sys.argv) > 3 else None
    os.makedirs(outDir, exist_ok=True)
    im = Image.open(path)
    mode = im.mode
    im = im.convert('RGBA')
    a = np.asarray(im)
    alpha = a[..., 3]
    h, w = alpha.shape
    n = alpha.size
    zero = alpha == 0
    full = alpha == 255
    semi = ~zero & ~full
    rgbUnderZero = int(np.count_nonzero(a[..., :3][zero].max(axis=1) > 8)) if zero.any() else 0
    solid = alpha > 32
    lab, cnt = ndimage.label(solid)
    sizes = ndimage.sum(solid, lab, range(1, cnt + 1)) if cnt else np.array([])
    order = np.argsort(sizes)[::-1]
    mainSize = int(sizes[order[0]]) if cnt else 0
    strays = [int(s) for s in sizes[order[1:]]]
    big = [s for s in strays if s >= 50]
    weak = (alpha > 0) & (alpha <= 32)
    ys, xs = np.nonzero(solid)
    if len(xs):
        bbox = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
        margins = (bbox[0], bbox[1], w - 1 - bbox[2], h - 1 - bbox[3])
    else:
        bbox = margins = None
    # interior holes: background pixels enclosed by the main body
    mainMask = lab == (order[0] + 1) if cnt else solid
    filled = ndimage.binary_fill_holes(mainMask)
    holes = filled & ~mainMask
    hl, hc = ndimage.label(holes)
    hsz = ndimage.sum(holes, hl, range(1, hc + 1)) if hc else np.array([])
    bigHoles = sorted([int(s) for s in hsz if s >= 40], reverse=True)[:6]
    iou = None
    if basePath:
        b = np.asarray(Image.open(basePath).convert('RGBA'))[..., 3] > 32
        if b.shape == solid.shape:
            iou = float((b & solid).sum() / max(1, (b | solid).sum()))
    print(f"{os.path.basename(os.path.dirname(path))}/{os.path.basename(path)} mode={mode} {w}x{h} "
          f"alpha0={zero.mean():.3f} semi={semi.mean():.4f} weak(1-32)={int(weak.sum())} "
          f"rgbUnder0={rgbUnderZero} main={mainSize} strays={len(strays)} strays>=50={big[:8]} "
          f"bbox={bbox} margins={margins} holes>=40={bigHoles} iouVsBase={iou if iou is None else round(iou, 4)}")
    rgb = a[..., :3].astype(np.float32)
    af = alpha[..., None].astype(np.float32) / 255.0
    bg = np.full_like(rgb, 128.0)
    comp = rgb * af + bg * (1 - af)
    # mark weak alpha (1..32) magenta so faint haze is visible
    comp[weak] = [255, 0, 255]
    if basePath and iou is not None:
        edge = b ^ ndimage.binary_erosion(b, iterations=2)
        comp[edge] = [0, 255, 255]
    stem = os.path.splitext(os.path.basename(path))[0]
    tag = os.path.basename(os.path.dirname(path))
    Image.fromarray(comp.clip(0, 255).astype(np.uint8)).save(os.path.join(outDir, f"{tag}_{stem}_gray.png"))


if __name__ == '__main__':
    main()
