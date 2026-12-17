#!/usr/bin/env bash
# Candidate v2 of the Water spirit from the v1 exports (0 credits, no rebuild; coordinator 2026-12-11: the tail fluke is
# far too small against Maestro's xm1046-1048, B's hip fins too): fluke_scale.py with work/fluke/final/p_<tier>.json
# on each tier's export and on its runtime LOD0 (the reduction audit's source), then winding, the per-tier checks
# (run_checks_ws.sh v2), the part gate on every clip and the plates drawn before and after.
set -euo pipefail
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
repo=/home/pjasicek/github/OpenYAMM
E=$W/export
for t in a b c; do
  "$P" "$W/scripts/fluke_scale.py" "$E/rob_water_spirit_${t}_v1.glb" "$E/rob_water_spirit_$t.glb" \
    "$W/work/fluke/final/p_$t.json" 2>&1 | grep -E "FLUKE|FIN|MIRROR|SAVED" | cut -c1-200
  "$P" "$W/scripts/fluke_scale.py" "$E/rob_water_spirit_${t}_runtime_lod0_v1.glb" "$E/rob_water_spirit_${t}_runtime_lod0.glb" \
    "$W/work/fluke/final/p_$t.json" 2>&1 | grep -E "SAVED" | cut -c1-200
  "$P" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$E/rob_water_spirit_$t.glb" | grep WINDING
done
"$P" "$W/scripts/fluke_plot.py" "$W/review/fluke_plates_v1.png" "$E/rob_water_spirit_a_v1.glb" "$E/rob_water_spirit_b_v1.glb" \
  "$E/rob_water_spirit_c_v1.glb" 2>&1 | grep png
"$P" "$W/scripts/fluke_plot.py" "$W/review/fluke_plates_v2.png" "$E/rob_water_spirit_a.glb" "$E/rob_water_spirit_b.glb" \
  "$E/rob_water_spirit_c.glb" 2>&1 | grep png
for t in a b c; do
  "$P" "$W/scripts/fluke_frame.py" "$E/rob_water_spirit_$t.glb" 2>&1 | grep -E "^plate" | sed "s/^/$t /"
done
for t in a b c; do
  bash "$W/scripts/run_checks_ws.sh" v2 "$t" > "$W/work/checks_v2_$t.log" 2>&1
  echo "== part gate $t" >> "$W/work/checks_v2_$t.log"
  "$P" "$W/scripts/part_gate.py" "$E/rob_water_spirit_$t.glb" 2>&1 | grep -v "Unexpected\|frozen" >> "$W/work/checks_v2_$t.log"
  grep -E "PART GATE|WINDING|escaping" "$W/work/checks_v2_$t.log" | cut -c1-120 | sed "s/^/$t /"
done
sha256sum "$E"/rob_water_spirit_?.glb
