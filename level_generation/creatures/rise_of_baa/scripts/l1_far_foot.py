#!/usr/bin/env python3
"""Lane L1, 2026-12-10 (winged priest tier C 03, review round 3): draw the far foot the drawing lacks.

The base's side view has two staggered feet; the drawing has one. A copy of the drawing's own near foot (box in the
conformed view), shifted to the base's far foot and darkened a little, is put BEHIND the near foot: only inside the
base alpha, outside the near foot as drawn (the preconform alpha below a row) and below a top row. The view keeps
its alpha. The view before the paste is kept in raw/prefoot/<view> on the first run; re-runs start from it.

    l1_far_foot.py <view.png> <preconform.png> <base.png> x0,y0,x1,y1 dx,dy [--gain 0.85] [--near-from 1330]
                   [--top 1285]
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
    ap.add_argument("preconform")
    ap.add_argument("base")
    ap.add_argument("box")
    ap.add_argument("shift")
    ap.add_argument("--gain", type=float, default=0.85)
    ap.add_argument("--near-from", type=int, default=1330)
    ap.add_argument("--top", type=int, default=1285)
    a = ap.parse_args()
    view = Path(a.view)
    keep = view.parent / "raw/prefoot" / view.name
    if not keep.exists():
        keep.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(view, keep)
    img = np.array(Image.open(keep).convert("RGBA")).astype(np.float32)
    pre = np.array(Image.open(a.preconform).convert("RGBA"))[..., 3] >= 128
    base = np.array(Image.open(a.base).convert("RGBA"))[..., 3] >= 128
    x0, y0, x1, y1 = (int(v) for v in a.box.split(","))
    dx, dy = (int(v) for v in a.shift.split(","))
    h, w = img.shape[:2]
    patch = np.zeros_like(img)
    patch[y0 + dy:y1 + dy, x0 + dx:x1 + dx] = img[y0:y1, x0:x1]
    near = pre.copy()
    near[:a.near_from] = False
    near = ndimage.binary_dilation(near, iterations=1)
    rows = np.arange(h)[:, None] >= a.top
    m = (patch[..., 3] >= 128) & base & ~near & rows
    soft = ndimage.gaussian_filter(m.astype(np.float32), 1.0) * m
    out = img.copy()
    rgb = patch[..., :3] * a.gain
    out[..., :3] = out[..., :3] * (1 - soft[..., None]) + rgb * soft[..., None]
    Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGBA").save(view)
    rec = {"view": str(view), "source": str(keep), "box": a.box, "shift": a.shift, "gain": a.gain,
           "near_from": a.near_from, "top": a.top, "pixels": int(m.sum())}
    (view.parent / f"far_foot_{view.stem}.json").write_text(json.dumps(rec, indent=1) + "\n")
    print(f"{view.name}: far foot {int(m.sum())} px")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
