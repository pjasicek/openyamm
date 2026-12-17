"""Lane L1, 2026-12-11 (item 22, Corrupted Elf tier A): how far a head master with new hair reaches past its base view.

For each view: the alpha IoU (alpha >= 128) against the base; the master-only pixels and how far they reach from the
base outline (distance transform, px), split at a height line: above it the skull (hair volume must stay thin,
--limit px), below it the hair may run down to the shoulders; the base-only pixels (what the master dropped), split
the same way, with the bounding box of the largest dropped piece. Also faint alpha (1-15) and semi-transparent
counts.

    l1_hair_extent.py --base DIR --masters DIR [--split 0.55] [--limit 55] views...

--split: the height line as a fraction of the base silhouette from its top (default 0.55, about the ear lobes).
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--masters", required=True)
    ap.add_argument("--split", type=float, default=0.55)
    ap.add_argument("--limit", type=float, default=55.0)
    ap.add_argument("views", nargs="+")
    args = ap.parse_args()
    for view in args.views:
        b = np.asarray(Image.open(Path(args.base) / view).convert("RGBA"))[..., 3]
        m_img = np.asarray(Image.open(Path(args.masters) / view).convert("RGBA"))
        m = m_img[..., 3]
        bm, mm = b >= 128, m >= 128
        iou = (bm & mm).sum() / max(1, (bm | mm).sum())
        rows = np.where(bm.any(axis=1))[0]
        top, bottom = int(rows[0]), int(rows[-1])
        split = top + int(args.split * (bottom - top))
        upper = np.zeros_like(bm)
        upper[:split] = True
        dist_out = ndimage.distance_transform_edt(~bm)
        extra = mm & ~bm
        lost = bm & ~mm
        parts = []
        for name, region in (("above", upper), ("below", ~upper)):
            e = extra & region
            far = float(dist_out[e].max()) if e.any() else 0.0
            p99 = float(np.percentile(dist_out[e], 99)) if e.any() else 0.0
            over = int((e & (dist_out > args.limit)).sum()) if name == "above" else 0
            lo = lost & region
            parts.append(f"{name}: extra {int(e.sum())} px (max {far:.0f}, p99 {p99:.0f}"
                         + (f", over {args.limit:.0f}: {over}" if name == "above" else "")
                         + f"), dropped {int(lo.sum())} px")
        labels, count = ndimage.label(lost)
        big = ""
        if count:
            sizes = ndimage.sum(lost, labels, range(1, count + 1))
            k = int(np.argmax(sizes)) + 1
            sl = ndimage.find_objects(labels)[k - 1]
            big = f"; largest dropped {int(sizes[k - 1])} px x {sl[1].start}-{sl[1].stop - 1} y {sl[0].start}-{sl[0].stop - 1}"
        faint = int(((m > 0) & (m < 16)).sum())
        semi = int(((m > 0) & (m < 255)).sum())
        print(f"{view}: IoU {iou:.3f}; split y {split}; " + "; ".join(parts) + big + f"; faint {faint} semi {semi}")


if __name__ == "__main__":
    main()
