#!/usr/bin/env python3
"""Lane M2: record the selected T2R masters' sha256 in a project's creature_3d_progress.json, section
references_hd.selected (set names t2r_tier_<x>), recorded_by rob_t2r_M2. Atomic write; other keys are kept.

    m2_record.py <project dir> <set name>=<subdir> [...] [--note key=value ...]
"""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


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
    sets[name] = {str(p.relative_to(project)): sha(p) for p in sorted(folder.glob("0*.png"))}
    i += 1

state_path = project / "creature_3d_progress.json"
state = json.loads(state_path.read_text())
ref = state.setdefault("references_hd", {})
ref.setdefault("selected", {}).update(sets)
ref.update(notes)
ref["recorded_by"] = "rob_t2r_M2"
ref["recorded_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
tmp = state_path.with_suffix(".json.m2tmp")
tmp.write_text(json.dumps(state, indent=2) + "\n")
tmp.replace(state_path)
for name, files in sets.items():
    print(name)
    for f, h in files.items():
        print(f"  {h[:8]}  {f}")
