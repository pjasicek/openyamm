#!/usr/bin/env python3
"""Lane L1, 2026-12-10 (banner-crescent prop, review round 3): find and remove thin hanging parts (the finial-to-
valance chains, a Smart Topology risk).

Thin = opaque pixels that a morphological opening with a disk of the given radius removes. Only components of those
pixels inside the given boxes, taller than --min-h px, count. --apply makes them transparent (alpha 0, RGB 0); else
only a debug image (red = would be removed) is written. The view before the edit is kept in raw/prechain/<view>;
re-runs start from it.

    l1_thin_parts.py <view.png> <debug.png> [--r 4] [--min-h 25] [--apply] x0,y0,x1,y1 ...
"""
import argparse
import json
import shutil
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage


def disk(r):
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("view")
    ap.add_argument("debug")
    ap.add_argument("boxes", nargs="+")
    ap.add_argument("--r", type=int, default=4)
    ap.add_argument("--min-h", type=int, default=25)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    view = Path(a.view)
    keep = view.parent / "raw/prechain" / view.name
    if a.apply and not keep.exists():
        keep.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(view, keep)
    src = keep if keep.exists() else view
    img = np.array(Image.open(src).convert("RGBA"))
    h, w = img.shape[:2]
    op = img[..., 3] >= 128
    thin = op & ~ndimage.binary_opening(op, structure=disk(a.r))
    inbox = np.zeros((h, w), bool)
    for b in a.boxes:
        x0, y0, x1, y1 = (int(t) for t in b.split(","))
        inbox[y0:y1, x0:x1] = True
    lab, n = ndimage.label(thin & inbox)
    rm = np.zeros((h, w), bool)
    comps = []
    for k, sl in enumerate(ndimage.find_objects(lab), start=1):
        hh = sl[0].stop - sl[0].start
        if hh >= a.min_h:
            rm |= lab == k
            comps.append([sl[1].start, sl[0].start, sl[1].stop, sl[0].stop])
    rm = ndimage.binary_dilation(rm, iterations=1) & (img[..., 3] > 0) & inbox
    dbg = img.copy()
    dbg[rm] = [255, 0, 0, 255]
    bg = Image.new("RGBA", (w, h), (128, 128, 128, 255))
    bg.alpha_composite(Image.fromarray(dbg, "RGBA"))
    bg.convert("RGB").save(a.debug)
    if a.apply:
        out = img.copy()
        out[rm] = 0
        Image.fromarray(out, "RGBA").save(view)
        rec = {"view": str(view), "source": str(keep), "boxes": a.boxes, "r": a.r, "min_h": a.min_h,
               "components": comps, "pixels": int(rm.sum())}
        (view.parent / f"chains_{view.stem}.json").write_text(json.dumps(rec, indent=1) + "\n")
    print(f"{view.name}: {len(comps)} thin parts {comps}, {int(rm.sum())} px{' removed' if a.apply else ''}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
