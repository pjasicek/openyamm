#!/usr/bin/env python3
"""Lane M2 (T2R masters): finish a beast tier after RUN 2, as l1_r_finish.py but with the base from m2_families.py.

    m2_finish.py <family> <. | tier_c> <maestro set> [--title T] [--no-fit]

1. zero the RGB under alpha 0 in all five masters (zero_clear_rgb.py);
2. measure the raw alpha IoU of 00-04 against the base master; only the views below 0.95 get the uniform scale +
   offset fit (outline_fit.py --apply --views ...; originals in raw/prefit/), so passing views are not resampled;
3. outline_fit.py measure + overlay, alpha_holes.py, gate_sheet.py --fit.
"""
import argparse
import subprocess
import sys
from pathlib import Path

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
S = C / "rise_of_baa/scripts"
sys.path.insert(0, str(S))
import outline_fit  # noqa: E402
from m2_families import FAMILIES  # noqa: E402

GATED = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]


def sh(*cmd) -> str:
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    return r.stdout + r.stderr


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("family")
    ap.add_argument("sub")
    ap.add_argument("set")
    ap.add_argument("--title", default="")
    ap.add_argument("--no-fit", action="store_true")
    a = ap.parse_args()
    base = C / FAMILIES[a.family]["masters"]
    ref = C / f"rob_{a.family}_claude/references_hd"
    if a.sub != ".":
        ref = ref / a.sub
    masters = [ref / v for v in GATED if (ref / v).exists()]
    if len(masters) != 5:
        print(f"  only {len(masters)} masters in {ref}: not finishing")
        return 1
    sh("python3", S / "zero_clear_rgb.py", *masters)
    fails = []
    for v in GATED:
        prefit = ref / "raw/prefit" / v
        src = prefit if prefit.exists() else ref / v
        raw = outline_fit.iou(outline_fit.mask(src), outline_fit.mask(base / v), None)
        if raw < outline_fit.IOU_MIN:
            fails.append(v)
        print(f"  {v}: raw IoU {raw:.3f}{' -> fit' if raw < outline_fit.IOU_MIN else ''}")
    if fails and not a.no_fit:
        out = sh("python3", S / "outline_fit.py", "--masters", ref, "--base", base, "--kind", "r", "--apply",
                 "--views", *fails)
        print("\n".join("  " + ln for ln in out.splitlines() if "fitted" in ln))
    out = sh("python3", S / "outline_fit.py", "--masters", ref, "--base", base, "--kind", "r",
             "--overlay", ref / "raw/outline_fit_overlay.png")
    print("\n".join("  " + ln for ln in out.splitlines() if "IoU" in ln))
    out = sh("python3", S / "alpha_holes.py", *masters)
    print("\n".join("  " + ln.replace(str(ref) + "/", "") for ln in out.splitlines() if ln.startswith("/")))
    sh("python3", S / "gate_sheet.py", "--masters", ref, "--native", C / f"rise_of_baa/native/{a.set}/standing_views.png",
       "--base", base, "--fit", "--title", a.title or f"rob_{a.family} {a.sub} {a.set}")
    print(f"  sheet {ref / 'gate_sheet.png'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
