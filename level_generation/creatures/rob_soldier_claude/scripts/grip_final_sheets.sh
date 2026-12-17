#!/usr/bin/env bash
# Final grip sheets: the L7-gate (grip_sheet_bip.py) sheets of the v2 body become grip_sheet_<a|b|c>.png/.json
# (c = b: same body, clips and glaive); the earlier own-gate flat-colour sheets are kept as own_sheet_<t>_v2.png.
set -euo pipefail
O=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude/review/grip_audit
for t in a b c; do
    if [ ! -e "$O/own_sheet_${t}_v2.png" ]; then cp "$O/grip_sheet_${t}_v2.png" "$O/own_sheet_${t}_v2.png"; fi
done
cp "$O/l7_v2_a.png" "$O/grip_sheet_a.png"; cp "$O/l7_v2_a.json" "$O/grip_sheet_a.json"
cp "$O/l7_v2_b.png" "$O/grip_sheet_b.png"; cp "$O/l7_v2_b.json" "$O/grip_sheet_b.json"
cp "$O/l7_v2_b.png" "$O/grip_sheet_c.png"; cp "$O/l7_v2_b.json" "$O/grip_sheet_c.json"
ls -la "$O" | grep -E "grip_sheet_[abc]\.|own_sheet"
