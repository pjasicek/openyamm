#!/usr/bin/env python3
"""Targeted edits of source/monsters.yml for the jester (run inside flock output/xeen_locks/bindings.lock, after
../xeen_tiers_claude/bind.py merged integration/actors.yml):
- madmen B (Mad Fool): `model: worlds/xeen/models/xeen_jester.glb, skin: xjst_a` (a record; the family keeps its
  PeasantM2 stand-in for A, C and D);
- spirits A (Polter-Fool): `model: worlds/xeen/models/xeen_jester.glb, skin: xjst_p` (was the MM6 sheet ghost gst_a),
  `fly: N` (Xeen's data: on foot), and the family's model comment.
Line edits only, so other sessions' changes in the file stay. Idempotent. Args: none"""
from pathlib import Path
P = Path(__file__).resolve().parents[4] / 'assets_dev/worlds/xeen/source/monsters.yml'
s = P.read_text()
EDITS = [
    ("      B: {name: Mad Fool, level: 8, bonus: Insane}",
     "      # D-243 (xeen_jester_claude): the jester of Clouds image 10, opaque tier\n"
     "      B: {name: Mad Fool, level: 8, model: worlds/xeen/models/xeen_jester.glb, skin: xjst_a, bonus: Insane}"),
    ("      A: {name: Polter-Fool, level: 18, skin: gst_a, bonus: Age}",
     "      # D-243 (xeen_jester_claude): the jester of Clouds image 10 in its see-through spectral tier (BLEND); on foot,\n"
     "      # as Xeen's own data has it (monster 78, flying 0), not the borrowed sheet ghost's flight\n"
     "      A: {name: Polter-Fool, level: 18, model: worlds/xeen/models/xeen_jester.glb, skin: xjst_p, bonus: Age, fly: N}"),
]
# the spirits family's model record (another agent moved D to xeen_kni_ghost the same day): A now on the jester
import re
fam = re.search(r"\n    model: worlds/mm6/models/mm6_gst\.glb  # A; B/C on xeen_m242, D on (\S+)\n", s)
if fam:
    s = s.replace(fam.group(0), f"\n    model: worlds/xeen/models/xeen_jester.glb  # A (D-243); B/C on xeen_m242, D on {fam.group(1)}\n")
done = 0
for old, new in EDITS:
    if new in s:
        continue
    if s.count(old) != 1:
        raise SystemExit(f'not found exactly once: {old}')
    s = s.replace(old, new); done += 1
tmp = P.with_name(P.name + '.tmp')                   # temp file + rename: assets_dev is hard-linked into snapshots
tmp.write_text(s); tmp.chmod(P.stat().st_mode & 0o777); tmp.replace(P)
print('MONSTERS edits applied', done)
