#!/bin/bash
set -eu
p=level_generation/creatures/mm6_fgt_rework_codex
s=level_generation/creatures/claude_shared
g=$p/review/gates
b=$p/export/mm6_fgt.glb
for entry in "$b" "$p/export/mm6_fgt_mace.glb"; do
 python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$entry"
done > "$g/winding.log"
python3 "$s/motion_audit.py" "$b" --out "$g" > "$g/motion.log"
python3 "$s/motion_audit.py" "$p/work/before_rework/mm6_fgt.glb" --out "$g/before" >> "$g/motion.log"
python3 "$s/texture_quality.py" "$b" --by-bone --json "$g/texture.json" --heatmap "$g/atlas" > "$g/texture.log"
python3 "$p/scripts/arm_hand_gate.py" "$b" "$g/hands.json" --side 'L= L ' --side 'R= R ' --outer-only --exact > "$g/hands.log"
