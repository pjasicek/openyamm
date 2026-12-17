#!/usr/bin/env python3
"""Lane M2, 2026-12-12: after the round-1 touch-ups, check that each touched view kept its alpha exactly
(raw/prefix1/<view> against the view) and append one record to the folder's generation_runs.json: what was
changed, by which script, the Codex fix edit used (if any) with its sha256, and the before/after sha256 per view.

    m2_fix1_record.py <tier folder> "<what was changed>" "<script(s)>" [codex fix edit dir or -] [run label] [backup dir]

Defaults: run label fix1, backup dir raw/prefix1 (review round 2 of griffin C: r2, raw/prer2).
"""
import datetime
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

d = Path(sys.argv[1])
what, script = sys.argv[2], sys.argv[3]
edit_dir = Path(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4] != "-" else None
label = sys.argv[5] if len(sys.argv) > 5 else "fix1"
backup = sys.argv[6] if len(sys.argv) > 6 else "raw/prefix1"
reason = ("orchestrator's targeted touch-ups after review round 1 (masters accepted 3/3 with fixes)" if label == "fix1"
          else f"orchestrator's correction, review round {label}")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


views = []
ok = True
for pre in sorted((d / backup).glob("0*.png")):
    cur = d / pre.name
    a0 = np.asarray(Image.open(pre).convert("RGBA"))[..., 3]
    a1 = np.asarray(Image.open(cur).convert("RGBA"))[..., 3]
    same = bool((a0 == a1).all())
    ok &= same
    rec = {"view": pre.name, "before_sha256": sha(pre), "after_sha256": sha(cur), "alpha_unchanged": same}
    if edit_dir and (edit_dir / pre.name).exists():
        rec["codex_fix_edit"] = str((edit_dir / pre.name).relative_to(d))
        rec["codex_fix_edit_sha256"] = sha(edit_dir / pre.name)
    views.append(rec)
    print(f"{pre.name}: alpha unchanged {same}, {rec['before_sha256'][:8]} -> {rec['after_sha256'][:8]}")
gp = d / "generation_runs.json"
g = json.loads(gp.read_text())
g.setdefault("runs", []).append({
    "run": label,
    "date": datetime.date.today().isoformat(),
    "by": "rob_t2r_M2 (Claude)",
    "reason": reason,
    "change": what,
    "scripts": script,
    "alpha": f"unchanged (checked against {backup})",
    "views": views,
})
tmp = gp.with_suffix(".json.tmp")
tmp.write_text(json.dumps(g, indent=1) + "\n")
os.replace(tmp, gp)
print("recorded in", gp, "" if ok else "  ALPHA CHANGED")
sys.exit(0 if ok else 1)
