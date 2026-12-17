#!/usr/bin/env python3
"""L1 gate fix, 2026-12-10: tier C RUN 1 selected draft 2, but Codex's alpha post-process broke the file (74 % of the
canvas at alpha 1-127, the figure ghosted). The raw draft 2 return has clean alpha; it becomes 00_three_quarter.png
unchanged, and the broken file is kept in raw/ for the record."""
import hashlib
import json
import shutil
from pathlib import Path

D = Path(__file__).resolve().parent.parent / "references_hd" / "tier_c"
broken = D / "raw" / "00_three_quarter_broken_alpha.png"
if not broken.exists():
    shutil.move(D / "00_three_quarter.png", broken)
shutil.copyfile(D / "raw" / "00_three_quarter_draft2.png", D / "00_three_quarter.png")
sha = hashlib.sha256((D / "00_three_quarter.png").read_bytes()).hexdigest()
runs = json.loads((D / "generation_runs.json").read_text())
runs["output"]["sha256"] = sha
runs["output"]["postprocess"] = ("none: raw draft 2 copied unchanged by lane L1 (Claude) at its gate; Codex's alpha "
                                 "copy had ghosted the figure (alpha 1-127 over 74 % of the canvas), kept as "
                                 "raw/00_three_quarter_broken_alpha.png")
(D / "generation_runs.json").write_text(json.dumps(runs, indent=1) + "\n")
print(sha)
