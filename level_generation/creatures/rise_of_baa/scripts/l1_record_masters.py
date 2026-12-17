#!/usr/bin/env python3
"""Lane L1: record the selected masters' sha256 in a project's creature_3d_progress.json (references_hd section).

    python3 l1_record_masters.py <project dir> <set name>=<subdir> [...] [--note key=value ...]

Example: l1_record_masters.py level_generation/creatures/rob_soldier_claude tier_a=. tier_b=tier_b tier_c=tier_c
"""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

NAMES = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


project = Path(sys.argv[1]).resolve()
sets = {}
notes = {}
args = sys.argv[2:]
i = 0
while i < len(args):
    if args[i] == "--note":
        k, v = args[i + 1].split("=", 1)
        notes[k] = v
        i += 2
        continue
    name, sub = args[i].split("=", 1)
    folder = project / "references_hd" / sub
    files = {}
    # every master PNG of the folder (body views, head views, prop views); sheets are not masters
    for p in sorted(folder.glob("0*.png")):
        if p.name not in ("gate_sheet.png", "selected_views_review.png"):
            files[str(p.relative_to(project))] = sha(p)
    sets[name] = files
    i += 1

state_path = project / "creature_3d_progress.json"
state = json.loads(state_path.read_text())
ref = state.setdefault("references_hd", {})
ref.setdefault("selected", {}).update(sets)
ref.update(notes)
ref["recorded_by"] = "rob_L1"
ref["recorded_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
tmp = state_path.with_suffix(".json.tmp")
tmp.write_text(json.dumps(state, indent=2) + "\n")
tmp.replace(state_path)
for name, files in sets.items():
    print(name)
    for f, h in files.items():
        print(f"  {h[:8]}  {f}")
