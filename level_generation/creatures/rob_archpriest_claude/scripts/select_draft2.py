#!/usr/bin/env python3
"""L1 gate fix, 2026-12-10: the corrective run's selected 00 was draft 1's RGB with Codex's own threshold alpha, which
keyed out white areas inside the figure (both eyes, the bodice top, an arm band, silver highlights:
scripts in rise_of_baa/scripts/alpha_holes.py). The corrective image-generation return itself (raw draft 2) has clean
alpha, no haze and full margins; it becomes 00_three_quarter.png unchanged. The rejected file stays in raw/."""
import hashlib
import json
import shutil
from pathlib import Path

D = Path(__file__).resolve().parent.parent / "references_hd"
rejected = D / "raw" / "00_three_quarter_codex_alpha_holes.png"
if not rejected.exists():
    shutil.move(D / "00_three_quarter.png", rejected)
shutil.copyfile(D / "raw" / "00_three_quarter_run1_draft2.png", D / "00_three_quarter.png")
sha = hashlib.sha256((D / "00_three_quarter.png").read_bytes()).hexdigest()
runs = json.loads((D / "generation_runs.json").read_text())
items = runs if isinstance(runs, list) else runs.get("runs", [])
for r in items:
    if r.get("id") == "00_three_quarter_run1_corrective":
        r["postprocessing"] = ("Lane L1 (Claude) gate: Codex's threshold alpha on draft 1's RGB punched holes in the "
                               "eyes, bodice and arm wraps (kept as raw/00_three_quarter_codex_alpha_holes.png). The "
                               "selected file is the unchanged image-generation return, raw draft 2.")
        r["sha256"] = sha
(D / "generation_runs.json").write_text(json.dumps(runs, indent=1) + "\n")
print(sha)
