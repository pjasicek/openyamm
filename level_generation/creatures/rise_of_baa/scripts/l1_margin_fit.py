#!/usr/bin/env python3
"""Lane L1: give a master at least <margin> px of transparent margin on every side by a pure uniform resample.

Scales the figure down (never up) about its bounding-box centre just enough, keeps the canvas, and recentres it
horizontally; the vertical position keeps the figure's centre. Premultiplied resampling (no dark fringes). The
original is kept as raw/<name>_premargin.png; the transform is printed and appended to margin_fit.json.

    l1_margin_fit.py <png> [--margin 48]
"""
import argparse
import json
import os
from pathlib import Path

from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("png")
    ap.add_argument("--margin", type=int, default=48)
    args = ap.parse_args()
    path = Path(args.png)
    im = Image.open(path).convert("RGBA")
    W, H = im.size
    x0, y0, x1, y1 = im.getchannel("A").point(lambda v: 255 if v > 16 else 0).getbbox()
    bw, bh = x1 - x0, y1 - y0
    s = min(1.0, (W - 2 * args.margin) / bw, (H - 2 * args.margin) / bh)
    if s >= 1.0 and min(x0, y0, W - x1, H - y1) >= args.margin:
        print(f"{path}: margins already >= {args.margin}; unchanged")
        return
    crop = im.crop((x0, y0, x1, y1)).convert("RGBa")
    nw, nh = round(bw * s), round(bh * s)
    small = crop.resize((nw, nh), Image.LANCZOS).convert("RGBA")
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    nx = round(W / 2 - nw / 2)
    ny = round(min(max(cy - nh / 2, args.margin), H - args.margin - nh))
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.alpha_composite(small, (nx, ny))
    raw = path.parent / "raw"
    raw.mkdir(exist_ok=True)
    keep = raw / f"{path.stem}_premargin.png"
    if not keep.exists():
        im.save(keep)
    tmp = path.with_suffix(".tmp.png")
    out.save(tmp)
    os.replace(tmp, path)
    rec = {"file": path.name, "scale": round(s, 4), "bbox_before": [x0, y0, x1, y1],
           "bbox_after": [nx, ny, nx + nw, ny + nh], "kept_original": str(keep.name)}
    log = path.parent / "margin_fit.json"
    data = json.loads(log.read_text()) if log.exists() else []
    data.append(rec)
    log.write_text(json.dumps(data, indent=2) + "\n")
    print(f"{path}: {rec}")


if __name__ == "__main__":
    main()
