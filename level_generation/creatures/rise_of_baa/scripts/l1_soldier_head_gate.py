#!/usr/bin/env python3
"""Lane L1, 2026-12-11: gate the Soldier's per-tier head masters against the mm6_gua head views: zero the RGB under
alpha 0, alpha IoU (threshold 128) per view, alpha holes, the low-alpha aura, and one sheet (base row, then each tier).

    l1_soldier_head_gate.py
"""
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
S = C / "rise_of_baa/scripts"
G = C / "mm6_gua_rebuild_claude/references_head"
H = C / "rob_soldier_claude/references_hd/head"
PAIRS = [("01_front", "00_front"), ("02_back", "03_back"), ("03_left", "02_left"), ("04_right", "04_right")]
TIERS = [(".", H), ("tier_b", H / "tier_b"), ("tier_c", H / "tier_c")]


def mask(p: Path) -> np.ndarray:
    return np.asarray(Image.open(p).convert("RGBA"))[:, :, 3] >= 128


def main() -> None:
    rows = [("base mm6_gua", [G / f"{b}.png" for _, b in PAIRS])]
    for name, d in TIERS:
        files = [d / f"{v}.png" for v, _ in PAIRS]
        subprocess.run(["python3", str(S / "zero_clear_rgb.py"), *[str(f) for f in files if f.exists()]],
                       capture_output=True)
        for (v, b), f in zip(PAIRS, files):
            if not f.exists():
                print(f"{name} {v}: MISSING")
                continue
            m, bm = mask(f), mask(G / f"{b}.png")
            iou = (m & bm).sum() / max((m | bm).sum(), 1)
            a = np.asarray(Image.open(f).convert("RGBA"))[:, :, 3]
            aura = int(((a > 0) & (a < 16)).sum())
            print(f"{name} {v}: {Image.open(f).size} IoU {iou:.3f} {'ok' if iou >= 0.95 else 'FAIL'}; aura {aura}")
        holes = subprocess.run(["python3", str(S / "alpha_holes.py"), *[str(f) for f in files if f.exists()]],
                               capture_output=True, text=True).stdout
        for ln in holes.splitlines():
            if ln.startswith("/") and "holes>=50px 0" not in ln:
                print("  " + ln.replace(str(C) + "/", ""))
        rows.append((name, files))
    t = 300
    sheet = Image.new("RGBA", (4 * (t + 6) + 6, len(rows) * (t + 24)), (128, 128, 128, 255))
    dr = ImageDraw.Draw(sheet)
    for r, (name, files) in enumerate(rows):
        y = r * (t + 24)
        dr.text((6, y + 4), name, fill=(0, 0, 0, 255))
        for i, f in enumerate(files):
            if f.exists():
                sheet.alpha_composite(Image.open(f).convert("RGBA").resize((t, t), Image.LANCZOS), (6 + i * (t + 6), y + 20))
    out = H / "gate_sheet_tiers.png"
    sheet.save(out)
    print(out)


main()
