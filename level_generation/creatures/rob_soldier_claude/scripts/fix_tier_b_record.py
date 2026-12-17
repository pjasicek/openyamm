#!/usr/bin/env python3
"""Make tier B's generation_runs.json say what was selected and why (review round 1 note, 2026-12-10).

select_tier_b_draft1.py selected the draft-1 returns of 01, 02 and 04 over Codex's corrective picks but left Codex's
reason texts, so selected records read "Rejected ..." and unselected ones "Selected ...". Prefix each flipped record
with Claude's decision; keep Codex's text after it.
"""
import json
import os
from pathlib import Path

P = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude/references_hd/tier_b/"
         "generation_runs.json")
NOTE_SEL = ("SELECTED by Claude (scripts/select_tier_b_draft1.py): Codex's corrective draft of this view dropped "
            "the boots, pauldrons or sash end that 00 and 03 show. Codex's own note, superseded: ")
NOTE_UNSEL = ("NOT selected: Claude kept draft 1 instead (scripts/select_tier_b_draft1.py), for consistency with "
              "00 and 03. Codex's own note, superseded: ")

d = json.loads(P.read_text())
for r in d["runs"]:
    reason = r.get("reason") or ""
    if r.get("selected") and reason.startswith("Rejected"):
        r["reason"] = NOTE_SEL + reason
        print("fixed selected", r["id"])
    elif not r.get("selected") and reason.startswith("Selected"):
        r["reason"] = NOTE_UNSEL + reason
        print("fixed unselected", r["id"])
tmp = P.with_suffix(".json.tmp")
tmp.write_text(json.dumps(d, indent=2) + "\n")
os.replace(tmp, P)
