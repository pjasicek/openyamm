#!/usr/bin/env python3
"""Lane L1: rank candidate drafts of one view by outline fit against the base master (raw IoU and IoU after the
best uniform scale + offset; outline_fit.py's rule).

    l1_fit_candidates.py <base view png> <candidate png> [...] [--kind r|v] [--v-from 0.45]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import outline_fit as of  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("base")
ap.add_argument("cands", nargs="+")
ap.add_argument("--kind", choices=["r", "v"], default="r")
ap.add_argument("--v-from", type=float, default=0.45)
args = ap.parse_args()
b = of.mask(Path(args.base))
rows = of.row_window(b, args.v_from) if args.kind == "v" else None
for c in args.cands:
    m = of.mask(Path(c))
    raw = of.iou(m, b, rows)
    s, dx, dy = of.fit_transform(m, b, rows)
    fitted = of.iou(of.warp(m, s, dx, dy), b, rows)
    print(f"{Path(c).name}: raw {raw:.3f} fitted {fitted:.3f} (s {s:.4f} dx {dx:.1f} dy {dy:.1f})")
