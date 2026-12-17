#!/usr/bin/env python3
"""Lane L1, 2026-12-10 (banner-crescent prop, review round 3): cut the thin finial-to-valance chains (a Smart Topology
risk; L5 attaches the banners to the rods).

Per box (x0,y0,x1,y1 = the chain's column, from below the finial ring to the valance top) and per row, every opaque
run (looking 30 px beyond the box on both sides) that overlaps the box and is at most --max-w px wide is made
transparent (alpha 0, RGB 0); wider runs (rod, ring, valance, tassel) stay. The view before the cut is kept in
raw/prechain/<view>; re-runs start from it. A debug image marks the cut pixels red.

    l1_chain_cut.py <view.png> <debug.png> [--max-w 22] x0,y0,x1,y1[,max_w] ...  (small pieces left touching a box
    after the cut, under 300 px, go too)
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
    ap.add_argument("debug")
    ap.add_argument("boxes", nargs="+")
    ap.add_argument("--max-w", type=int, default=22)
    ap.add_argument("--erase", action="append", default=[], help="x0,y0,x1,y1: clear everything (chain stubs)")
    a = ap.parse_args()
    view = Path(a.view)
    keep = view.parent / "raw/prechain" / view.name
    if not keep.exists():
        keep.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(view, keep)
    img = np.array(Image.open(keep).convert("RGBA"))
    h, w = img.shape[:2]
    op = img[..., 3] > 0
    cut = np.zeros((h, w), bool)
    for b in a.boxes:
        vals = [int(t) for t in b.split(",")]
        x0, y0, x1, y1 = vals[:4]
        maxw = vals[4] if len(vals) > 4 else a.max_w
        lo, hi = max(0, x0 - 30), min(w, x1 + 30)
        for y in range(y0, y1):
            row = op[y, lo:hi]
            x = 0
            while x < len(row):
                if not row[x]:
                    x += 1
                    continue
                s = x
                while x < len(row) and row[x]:
                    x += 1
                a0, a1 = lo + s, lo + x
                if a1 > x0 and a0 < x1 and (a1 - a0) <= maxw:
                    cut[y, a0:a1] = True
    # specks left between the cut rows: small opaque pieces touching a box
    strong = img[..., 3] >= 64
    for b in a.boxes:  # faint pixels inside a box go (they join specks to the rod)
        x0, y0, x1, y1 = [int(t) for t in b.split(",")][:4]
        cut[y0:y1, x0:x1] |= op[y0:y1, x0:x1] & ~strong[y0:y1, x0:x1]
    lab, _ = ndimage.label(strong & ~cut)
    for k, sl in enumerate(ndimage.find_objects(lab), start=1):
        piece = lab[sl] == k
        if piece.sum() >= 300:
            continue
        for b in a.boxes:
            x0, y0, x1, y1 = [int(t) for t in b.split(",")][:4]
            if sl[1].start < x1 and sl[1].stop > x0 and sl[0].start < y1 and sl[0].stop > y0:
                cut[sl] |= piece
                break
    for b in a.erase:
        x0, y0, x1, y1 = (int(t) for t in b.split(","))
        cut[y0:y1, x0:x1] |= op[y0:y1, x0:x1]
    out = img.copy()
    out[cut] = 0
    Image.fromarray(out, "RGBA").save(view)
    dbg = img.copy()
    dbg[cut] = [255, 0, 0, 255]
    bg = Image.new("RGBA", (w, h), (128, 128, 128, 255))
    bg.alpha_composite(Image.fromarray(dbg, "RGBA"))
    bg.convert("RGB").save(a.debug)
    rec = {"view": str(view), "source": str(keep), "boxes": a.boxes, "max_w": a.max_w, "pixels": int(cut.sum())}
    (view.parent / f"chain_cut_{view.stem}.json").write_text(json.dumps(rec, indent=1) + "\n")
    print(f"{view.name}: cut {int(cut.sum())} px")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
