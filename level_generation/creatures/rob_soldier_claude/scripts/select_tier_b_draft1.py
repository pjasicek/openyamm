#!/usr/bin/env python3
"""L1 gate fix, 2026-12-10: tier B RUN 2 picked the corrective drafts of 01, 02 and 04 for a closer base outline, but
they drop the tall red boots, swap the plate pauldrons for mail and lose the sash end, so they no longer match the
frozen 00 and the selected 03 (paint must agree in all five views for the retexture). The draft-1 returns of 01, 02
and 04 match 00 and 03; they become the selected views unchanged. The superseded selections stay in raw/."""
import hashlib
import json
import shutil
from pathlib import Path

D = Path(__file__).resolve().parent.parent / "references_hd" / "tier_b"
VIEWS = {"01_front": "run2_b_01_front", "02_back": "run2_b_02_back", "04_right": "run2_b_04_right"}
for view, stem in VIEWS.items():
    old = D / "raw" / f"{view}_codex_selected_draft2.png"
    if not old.exists():
        shutil.move(D / f"{view}.png", old)
    shutil.copyfile(D / "raw" / f"{stem}_draft1.png", D / f"{view}.png")


def walk(node):
    if isinstance(node, dict):
        rid = node.get("id", "")
        for view, stem in VIEWS.items():
            if rid == f"{stem}_draft1":
                node["selected"] = True
                node["selected_by"] = "lane L1 (Claude) gate: consistent with 00 and 03 (boots, plate pauldrons, sash)"
                node["output_path"] = f"level_generation/creatures/rob_soldier_claude/references_hd/tier_b/{view}.png"
                node["sha256_selected"] = hashlib.sha256((D / f"{view}.png").read_bytes()).hexdigest()
            elif rid == f"{stem}_draft2_corrective":
                node["selected"] = False
                node["superseded_by_l1"] = ("drops the boots, pauldrons and sash end of the frozen 00; kept as "
                                            f"raw/{view}_codex_selected_draft2.png")
        for v in node.values():
            walk(v)
    elif isinstance(node, list):
        for v in node:
            walk(v)


runs = json.loads((D / "generation_runs.json").read_text())
walk(runs)
(D / "generation_runs.json").write_text(json.dumps(runs, indent=1) + "\n")
for view in VIEWS:
    print(view, hashlib.sha256((D / f"{view}.png").read_bytes()).hexdigest()[:8])
