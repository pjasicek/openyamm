#!/usr/bin/env python3
"""Lane L1, 2026-12-11: read-only inventory for the L1 handoff. For every rob_*_claude project: each folder under
references_hd that holds view masters (00_*.png .. 04_*.png), with the first 8 hex of each master's sha256 and its
modification date, and the project's creature_3d_progress.json references_hd status/review fields."""
import hashlib
import json
import time
from pathlib import Path

ROOT = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
for proj in sorted(ROOT.glob("rob_*_claude")):
    ref = proj / "references_hd"
    if not ref.is_dir():
        continue
    lines = []
    for d in sorted({p.parent for p in ref.rglob("0[0-4]_*.png")}):
        rel = d.relative_to(proj)
        if any(part in ("raw", "work", "input_renders", "codex_review", "warp_debug", "round1", "preconform",
                        "prewarp", "before") for part in rel.parts):
            continue
        views = sorted(d.glob("0[0-4]_*.png"))
        hs = []
        newest = 0.0
        for v in views:
            hs.append(f"{v.stem.split('_')[0]} {hashlib.sha256(v.read_bytes()).hexdigest()[:8]}")
            newest = max(newest, v.stat().st_mtime)
        lines.append(f"  {rel}: {', '.join(hs)} (newest {time.strftime('%m-%d %H:%M', time.localtime(newest))})")
    if not lines:
        continue
    print(proj.name)
    print("\n".join(lines))
    st = proj / "creature_3d_progress.json"
    if st.exists():
        try:
            data = json.loads(st.read_text())
        except json.JSONDecodeError:
            data = {}
        r = data.get("references_hd") or data.get("stages", {}).get("references_hd")
        if isinstance(r, dict):
            keep = {k: r[k] for k in r if k in ("status", "review", "reviewed", "gate", "owner", "note", "verdict")}
            print("  progress:", json.dumps(keep)[:300])
