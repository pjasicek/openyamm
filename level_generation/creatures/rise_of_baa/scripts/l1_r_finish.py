#!/usr/bin/env python3
"""Lane L1 batch 2: finish an R tier after RUN 2 (Codex's selections, or Claude's after l1_r_gate.sh run2).

    l1_r_finish.py <family> <. | tier_b | tier_c> <maestro set> [--title T]

1. zero the RGB under alpha 0 in all five masters (zero_clear_rgb.py);
2. measure the raw alpha IoU of 01-04 against the base master; only the views below 0.95 get the coordinator's
   uniform scale + offset fit (outline_fit.py --apply --views ...; originals in raw/prefit/), so the passing views
   are not resampled;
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

BASES = {
    "servant": "mm7_m274_claude", "devotee": "mm6_sor1_codex", "prophet": "mm7_m174_claude",
    "recruit": "mm7_m226_claude", "crossbowman": "mm7_m154_claude", "swordsman": "mm7_m406_claude",
    "crusader": "mm6_kni_codex", "brute_goblin": "mm7_m246_claude", "cerberus": "hh_hound_claude",
    "zombie": "mm7_m438_claude",
    # batch 3 (wave 2)
    "plate_woman": "mm7_m230_claude", "corrupted_elf": "mm7_m154_claude", "druid": "mm7_m218_claude",
    "dwarf": "mm7_m190_claude", "outlaw": "mm6_thf_rebuild_claude", "troll": "mm8_m480_claude",
    "crimson_lord": "mm7_m422_claude", "ancient_vampire": "mm9_nosferatu_claude", "wraith": "mm7_m430_claude",
    "gorgon": "mm7_m282_claude",
    # batch 3 V families (body masters are edits of these)
    "fallen_angel": "mm7_m150_claude", "blooddrinker": "mm8_m468_claude", "manticore": "mm7_m278_claude",
    "water_spirit": "mm7_m282_claude", "eye": "mm9_eye_claude",
    # batch 3 N families: later tiers are edits of tier A's own masters
    "witch": "rob_witch_claude", "fire_elemental": "rob_fire_elemental_claude",
    # the Succubus is a V of the witch (N4): her body masters are edits of the witch's tier A masters
    "succubus": "rob_witch_claude",
    # L2's V families on the Baa devil (2026-12-11): body masters are edits of the devil's accepted masters
    "archdevil": "rob_devil_claude", "executioner": "rob_devil_claude",
}
# Bases whose masters sent to Meshy are not the plain names in <project>/references_hd: a copy under the standard
# names (the troglodyte's Meshy requests used the *_clean.png masters).
BASE_DIRS = {
    "troglodyte": "rob_troglodyte_claude/references_hd/base_masters",
    # T -> R phase (2026-12-12, lane M1): the installed mm7_m150 mesh is the v2 Smart Topology of references_hd/v2
    # (bare head, helmet a separate model), body retextured from v2 01-04; the top-level masters are v1.
    "corrupted_angel": "mm7_m150_claude/references_hd/v2",
    "titan": "mm7_m414_claude/references_hd",
    "monk": "mm6_mnk1_codex/references_hd",
    "ghoul": "mm7_m470_claude/references_hd",
    "harpy": "mm7_m262_claude/references_hd",
    "djinn": "mm6_djn_claude/references_hd",
    "storm_elemental": "mm6_djn_claude/references_hd",
    "skeleton": "mm7_m398_claude/references_hd",
}
GATED = ["01_front.png", "02_back.png", "03_left.png", "04_right.png"]


def base_dir(family: str) -> Path:
    if family in BASE_DIRS:
        return C / BASE_DIRS[family]
    return C / BASES[family] / "references_hd"


def sh(*cmd) -> str:
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    return r.stdout + r.stderr


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("family")
    ap.add_argument("sub")
    ap.add_argument("set")
    ap.add_argument("--title", default="")
    ap.add_argument("--no-fit", action="store_true", help="V: measure only, never resample (parts differ by design)")
    a = ap.parse_args()
    base = base_dir(a.family)
    ref = C / f"rob_{a.family}_claude/references_hd"
    if a.sub != ".":
        ref = ref / a.sub
    last = ref / "codex_last_message_run2.md"
    if not (last.exists() and last.stat().st_size > 0):
        print(f"  RUN 2 not finished ({last} empty): not touching the masters")
        return 1
    masters = sorted(ref.glob("0*.png"))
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
