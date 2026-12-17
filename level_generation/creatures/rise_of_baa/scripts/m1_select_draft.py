#!/usr/bin/env python3
"""Lane M1 (T2R, 2026-12-12): Claude's gate picks a different Codex draft than Codex selected: copy the raw draft over
the selected master and record the override in generation_runs.json (key "claude_overrides").

    m1_select_draft.py <tier dir> <view.png> <raw draft name> "<reason>"
"""
import hashlib
import json
import shutil
import sys
from datetime import date
from pathlib import Path

tier, view, draft, reason = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
src = tier / "raw" / draft
dst = tier / view
shutil.copyfile(src, dst)
runs_path = tier / "generation_runs.json"
runs = json.loads(runs_path.read_text())
entry = {"date": str(date.today()), "view": view, "selected_raw": f"raw/{draft}",
         "sha256": hashlib.sha256(dst.read_bytes()).hexdigest(), "reason": reason}
if isinstance(runs, dict):
    runs.setdefault("claude_overrides", []).append(entry)
else:
    runs.append({"claude_override": entry})
runs_path.write_text(json.dumps(runs, indent=2) + "\n")
print(f"{dst} <- {src} ({entry['sha256'][:8]})")
