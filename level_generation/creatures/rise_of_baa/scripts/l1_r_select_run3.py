#!/usr/bin/env python3
"""Lane L1 batch 2: select between the RUN 3 corrective draft and the previous selection of each corrected view.

For each view: candidates = raw/run3_*<view>* and the previous unfitted selection (raw/prefit/<view>, else the
current file). The one with the higher IoU after the uniform fit is copied to the master name; raw/prefit/<view> is
removed so the next l1_r_finish.py fits from the new selection. The choice goes to raw/run3_selection.json.

    l1_r_select_run3.py <family> <. | tier_b> <view stem> ... [--v-from F]   (--v-from: window fit, Prophet)
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
sys.path.insert(0, str(C / "rise_of_baa/scripts"))
import outline_fit as of  # noqa: E402
from l1_r_finish import base_dir  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("family")
    ap.add_argument("sub")
    ap.add_argument("views", nargs="+")
    ap.add_argument("--v-from", type=float)
    a = ap.parse_args()
    base = base_dir(a.family)
    ref = C / f"rob_{a.family}_claude/references_hd"
    if a.sub != ".":
        ref = ref / a.sub
    record = {}
    for stem in a.views:
        v = f"{stem}.png"
        prev = ref / "raw/prefit" / v
        prev_src = prev if prev.exists() else ref / v
        keep_prev = ref / "raw" / f"run2_selected_{v}"
        if not keep_prev.exists():
            shutil.copyfile(prev_src, keep_prev)
        cands = sorted(ref.glob(f"raw/run3_{stem[:2]}*.png")) + [keep_prev]
        b = of.mask(base / v)
        rows = of.row_window(b, a.v_from) if a.v_from else None
        scored = []
        for c in cands:
            m = of.mask(c)
            s, dx, dy = of.fit_transform(m, b, rows)
            fitted = of.iou(of.warp(m, s, dx, dy), b, rows)
            scored.append((fitted, of.iou(m, b, rows), c))
            print(f"  {v} {c.name}: raw {scored[-1][1]:.3f} fitted {fitted:.3f}")
        best = max(scored, key=lambda t: t[0])
        shutil.copyfile(best[2], ref / v)
        if prev.exists():
            prev.unlink()
        record[v] = {"selected": str(best[2].relative_to(ref)), "fitted_iou": round(best[0], 4),
                     "candidates": {str(c.relative_to(ref)): round(f, 4) for f, _, c in scored}}
        print(f"{v}: selected {best[2].name} ({best[0]:.3f})")
    out = ref / "raw/run3_selection.json"
    old = json.loads(out.read_text()) if out.exists() else {}
    old.update(record)
    out.write_text(json.dumps(old, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
