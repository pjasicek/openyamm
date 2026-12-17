#!/usr/bin/env bash
# Grip fixes: closer viewer shots of the zombie A/B fix (coordinator: Attack 0.900 read as an open hand): Attack 0.9 s
# and the contact frame 1.182 s at 0.2 m, plus the club at normal viewer distance (1.2 m). The default after-sheet is
# kept as zombie_ab_after_sheet.png; the close sheet goes to zombie_ab_after_close_sheet.png.
# Usage: zombie_close.sh [tag (default zombie_ab_after)]
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
F=$repo/level_generation/creatures/rise_of_baa/grip_audit/fixes
tag=${1:-zombie_ab_after}
cp "$F/${tag}_sheet.png" "$F/${tag}_sheet_default.png"
"$repo/tools/heavy.sh" 6 "$G" "$S/grip_audit_shots.py" "$tag" --dist 0.2 --at Attack:0.9 --at Attack:1.182 | tail -1
mv "$F/${tag}_sheet.png" "$F/${tag}_close_sheet.png"
"$repo/tools/heavy.sh" 6 "$G" "$S/grip_audit_shots.py" "$tag" --dist 1.2 --at Attack:1.182 | tail -1
mv "$F/${tag}_sheet.png" "$F/${tag}_far_sheet.png"
mv "$F/${tag}_sheet_default.png" "$F/${tag}_sheet.png"
ls -la "$F/${tag}_close_sheet.png" "$F/${tag}_far_sheet.png"
