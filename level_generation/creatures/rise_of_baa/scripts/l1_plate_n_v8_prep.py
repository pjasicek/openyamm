#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (plate woman N head_v8): copies each tier's v7 head renders (rise_of_baa/work_l1/plate_n_head/
render_<t>/) into rob_plate_woman_n_claude/references_hd/head_v8/<t>/base_views/ with cameras.json, and writes
grey_<view>.png beside them: the render over flat grey 128, no alpha (Codex's inputs; transparent inputs and returns
cut holes).

    python3 l1_plate_n_v8_prep.py
"""
import json
import shutil
from pathlib import Path

from PIL import Image

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
W = C / "rise_of_baa/work_l1/plate_n_head"
T = C / "rob_plate_woman_n_claude/references_hd/head_v8"
for t in "abc":
    out = T / t / "base_views"
    out.mkdir(parents=True, exist_ok=True)
    (T / t / "raw").mkdir(exist_ok=True)
    for v in ("01_front", "02_back", "03_left", "04_right"):
        src = W / f"render_{t}" / f"{v}.png"
        shutil.copy(src, out / f"{v}.png")
        im = Image.open(src).convert("RGBA")
        bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
        bg.alpha_composite(im)
        bg.convert("RGB").save(out / f"grey_{v}.png")
    cams = json.load(open(W / f"render_{t}" / "cameras.json"))
    cams["note"] = "L1 head_v8 base views: v7 LOD0 export frozen in rise_of_baa/work_l1/plate_n_head/src/"
    json.dump(cams, open(out / "cameras.json", "w"), indent=1)
    print(out)
