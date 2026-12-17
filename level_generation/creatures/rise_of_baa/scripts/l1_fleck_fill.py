#!/usr/bin/env python3
"""Lane L1, 2026-12-10 (winged priest B 00, review round 3): remove bright metal flecks left on dark cloth.

Inside each box, opaque pixels brighter than the value threshold (dilated 2 px) are refilled from the nearest dark
cloth pixel outside the mask, then the refill is blurred 1.5 px so it carries no blocks. Alpha is kept. The view
before the edit is kept in raw/prefleck/<view>; re-runs start from it.

    l1_fleck_fill.py <view.png> --thr 0.32 x0,y0,x1,y1 ...
"""
import argparse
import json
import shutil
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("view")
    ap.add_argument("boxes", nargs="+")
    ap.add_argument("--thr", type=float, default=0.32)
    a = ap.parse_args()
    view = Path(a.view)
    keep = view.parent / "raw/prefleck" / view.name
    if not keep.exists():
        keep.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(view, keep)
    img = np.array(Image.open(keep).convert("RGBA")).astype(np.float64)
    h, w = img.shape[:2]
    v = img[..., :3].max(-1) / 255
    op = img[..., 3] >= 128
    mask = np.zeros((h, w), bool)
    for b in a.boxes:
        x0, y0, x1, y1 = (int(t) for t in b.split(","))
        sub = np.zeros((h, w), bool)
        sub[y0:y1, x0:x1] = True
        mask |= sub & op & (v > a.thr)
    mask = ndimage.binary_dilation(mask, iterations=2) & op
    _, idx = ndimage.distance_transform_edt(mask, return_indices=True)
    fill = img[idx[0], idx[1], :3]
    soft = np.stack([ndimage.gaussian_filter(fill[..., c], 1.5) for c in range(3)], -1)
    out = img.copy()
    out[..., :3] = np.where(mask[..., None], soft, img[..., :3])
    Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGBA").save(view)
    rec = {"view": str(view), "source": str(keep), "boxes": a.boxes, "thr": a.thr, "pixels": int(mask.sum())}
    (view.parent / f"fleck_fill_{view.stem}.json").write_text(json.dumps(rec, indent=1) + "\n")
    print(f"{view.name}: refilled {int(mask.sum())} px")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
