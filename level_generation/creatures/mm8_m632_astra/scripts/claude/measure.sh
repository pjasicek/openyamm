#!/bin/bash
# Export, then every gate on export/, logs in review/claude/gates/. Blender steps go through the lane.
set -uo pipefail
p=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra; s=$p/scripts/checks; f=$p/export/mm8_m632.glb; w=$p/export/mm8_m632_crossbow_astra.glb; r=$p/review/claude/gates; mkdir -p "$r"
clips="Standing Walking Walk2 Running Sprint Attack Hit Fidget Death Dead"
[ "${1:-}" = keep ] || python3 "$p/scripts/export.py" || exit 1
python3 "$p/scripts/metrics.py" > "$r/metrics.log" 2>&1 & 
python3 "$s/check_glb.py" "$f" "$w" > "$r/check.log" 2>&1 &
python3 "$s/scan.py" "$f" > "$r/scan.log" 2>&1 &
python3 "$s/gait_gate.py" "$f" > "$r/sway.log" 2>&1 &
wait
g() { python3 "$s/postprocess/gait_gate.py" --world mm8 --model mm8_m632.glb --candidate "$f" --set stride_length=1.375 --set run_stride_length=2.565 --set sprint_stride_length=2.740 "$@"; }
g > "$r/gait.log" 2>&1 &
g --set walking=Walking > "$r/legacy.log" 2>&1 &
python3 "$s/attack_energy.py" mm8_m632_astra mm8_m632.glb mm8_m632_crossbow_astra.glb R 1.05 Attack Crossbow > "$r/attack.log" 2>&1 &
python3 "$s/arm_spin.py" > "$r/spin.log" 2>&1 &
wait
python3 "$s/energy.py" > "$r/energy.log" 2>&1 &
python3 "$s/robe_wobble.py" "$f" $clips > "$r/wobble.log" 2>&1 &
python3 "$s/cloth_motion.py" "$f" $clips > "$r/cloth.log" 2>&1 &
wait
for c in $clips; do python3 "$s/arm_in_body.py" "$c" 1.05; done > "$r/arm.log" 2>&1
bash "$p/scripts/claude/bl.sh" 6 grip.py > "$r/grip.log" 2>&1
bash "$p/scripts/claude/bl.sh" 6 touch.py -- > "$r/contact.log" 2>&1
echo done
