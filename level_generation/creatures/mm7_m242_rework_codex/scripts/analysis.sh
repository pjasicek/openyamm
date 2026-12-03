#!/usr/bin/env bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
cd "$repo"
met="$p/review/metrics"; shared="$repo/level_generation/creatures/claude_shared"; file="$p/export/mm7_m242.glb"
python3 "$shared/motion_audit.py" "$file" --out "$met" > "$met/motion.log"
python3 "$p/scripts/measure.py" compare
python3 "$p/scripts/config.py"
python3 "$p/scripts/timing.py"
if [[ ! -s "$met/atlas-before.json" ]]; then
    python3 "$shared/texture_quality.py" "$p/work/before_rework/mm7_m242.glb" --by-bone --json "$met/atlas-before.json" > "$met/atlas-before.txt"
fi
python3 "$shared/texture_quality.py" "$file" --by-bone --json "$met/atlas.json" > "$met/atlas.txt"
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$file" > "$met/winding.txt"
python3 "$p/scripts/viewer.py"
python3 "$p/scripts/far_hands.py" > "$met/far-hands.txt"
python3 "$p/scripts/measure.py" all
python3 "$p/scripts/hood.py"
python3 "$p/scripts/measure.py" bindings
python3 "$repo/level_generation/creatures/mm9_ghost_claude/scripts/arm_hand_gate.py" "$file" "$met/arm-hand.json" --side L=_L_ --side R=_R_ --outer-only --exact > "$met/arm-hand.txt"
