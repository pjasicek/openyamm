#!/usr/bin/env python3
"""Lane L1: drop stale transforms from outline_fit.json (a view whose transform has no raw/prefit/<view> source was
reselected after that fit and is not resampled), then re-measure and rebuild the gate sheet.

    l1_clean_fit_records.py <family> <. | tier_b | tier_c> <maestro set> [--v-from F]
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
S = C / "rise_of_baa/scripts"
sys.path.insert(0, str(S))
from l1_r_finish import base_dir  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("family")
    ap.add_argument("sub")
    ap.add_argument("set")
    ap.add_argument("--v-from", type=float)
    a = ap.parse_args()
    base = base_dir(a.family)
    ref = C / f"rob_{a.family}_claude/references_hd"
    if a.sub != ".":
        ref = ref / a.sub
    path = ref / "outline_fit.json"
    rec = json.loads(path.read_text())
    for v in rec.get("views", []):
        if "transform" in v and not (ref / "raw/prefit" / v["view"]).exists():
            print(f"  drop stale transform of {v['view']}: {v.pop('transform')}")
    path.write_text(json.dumps(rec, indent=2) + "\n")
    kind = ["--kind", "v", "--v-from", str(a.v_from)] if a.v_from else ["--kind", "r"]
    out = subprocess.run(["python3", S / "outline_fit.py", "--masters", ref, "--base", base, *kind,
                          "--overlay", ref / "raw/outline_fit_overlay.png"], capture_output=True, text=True).stdout
    print("\n".join("  " + ln for ln in out.splitlines() if "IoU" in ln))
    subprocess.run(["python3", S / "gate_sheet.py", "--masters", ref, "--native",
                    C / f"rise_of_baa/native/{a.set}/standing_views.png", "--base", base, "--fit", "--title",
                    f"rob_{a.family} {a.sub} {a.set}" + (f" (fit below v {a.v_from})" if a.v_from else "")],
                   capture_output=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
