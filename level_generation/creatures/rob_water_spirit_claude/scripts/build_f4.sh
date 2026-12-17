#!/usr/bin/env bash
# Audit fix F4 (2026-12-12, Route A, 0 credits): the base gorgon's leftovers off the Water spirit and its tail closed.
# Per tier: ws_f4.py on the locked skinned v1 (rods, snake heads and collar gone with the paint under them cloned,
# cuffs fitted to the forearm, the tail's open end grown into a closed taper, the scalp gaps closed, C's fluke forked)
# -> build_runtime_ws.sh f4 (splice, ws_clips.py with the mirrored left hand and the right arm off the belly, LODs,
# shadow feet) -> fluke_scale.py with work/fluke/final/p_<tier>.json (as build_v2.sh) -> winding, run_checks_ws.sh,
# part gate, hand gate. The exports before F4 are kept in export/pre_f4/.
# Usage: CREATURE_TOKEN=<lease> bash scripts/build_f4.sh [tiers...]
set -euo pipefail
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
if [[ ${1:-} != --in-slot ]]; then
  exec "$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16 bash "$0" --in-slot "$@"
fi
shift
E=$W/export
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning\|frozen site" ; }
tiers=("$@")
[[ ${#tiers[@]} -eq 0 ]] && tiers=(a b c)
if [[ ! -d "$E/pre_f4" ]]; then
  mkdir -p "$E/pre_f4"
  for t in a b c; do
    cp -p "$E/rob_water_spirit_$t.glb" "$E/rob_water_spirit_${t}_runtime_lod0.glb" "$E/pre_f4/"
  done
fi
for t in "${tiers[@]}"; do
  echo "== tier $t"
  Q "$G" "$W/scripts/ws_f4.py" "$W/work/skinned_v1_$t.glb" "$t" "$W/textures/rob_ws_$t" "$W/work/skinned_f4_$t.glb" \
    "$W/textures/rob_ws_${t}_f4" "$W/work/f4/report_$t.json" > "$W/work/f4/ws_f4_$t.log"
  # With the post-audit body both hip fins disappeared at the first LOD3 step.
  ladder=c0.2499/0.1249
  preserve=0
  if [[ $t == b ]]; then
    # 14% keeps both fins intact in colour and shadow. At 12.49% with
    # topology preservation the left plate breaks into multiple fragments.
    ladder=${FIN_LADDER:-c0.2499/0.14}
    preserve=${FIN_TOPOLOGY:-1}
  fi
  MAPS_SUFFIX=_f4 LADDER="$ladder" LOD_PRESERVE_TOPOLOGY="$preserve" \
    bash "$W/scripts/build_runtime_ws.sh" --in-slot f4 "$t"
  mv "$E/rob_water_spirit_$t.glb" "$E/rob_water_spirit_${t}_f4pre.glb"
  mv "$E/rob_water_spirit_${t}_runtime_lod0.glb" "$E/rob_water_spirit_${t}_runtime_lod0_f4pre.glb"
  Q "$G" "$W/scripts/fluke_scale.py" "$E/rob_water_spirit_${t}_f4pre.glb" "$E/rob_water_spirit_$t.glb" \
    "$W/work/fluke/final/p_$t.json" | grep -E "FLUKE|FIN|MIRROR|SAVED" | cut -c1-200
  Q "$G" "$W/scripts/fluke_scale.py" "$E/rob_water_spirit_${t}_runtime_lod0_f4pre.glb" \
    "$E/rob_water_spirit_${t}_runtime_lod0.glb" "$W/work/fluke/final/p_$t.json" | grep -E "SAVED" | cut -c1-200
  bash "$W/scripts/run_checks_ws.sh" f4 "$t" > "$W/work/checks_f4_$t.log" 2>&1
  { echo "== part gate"; Q "$G" "$W/scripts/part_gate.py" "$E/rob_water_spirit_$t.glb"; } >> "$W/work/checks_f4_$t.log"
  { echo "== hand gate"; Q "$G" "$W/scripts/hand_gate.py" "$E/rob_water_spirit_$t.glb"; } >> "$W/work/checks_f4_$t.log"
  grep -E "PART GATE|HAND GATE|WINDING|escaping" "$W/work/checks_f4_$t.log" | cut -c1-140 | sed "s/^/$t /"
  grep -q '^PART GATE PASS' "$W/work/checks_f4_$t.log"
  grep -q '^HAND GATE PASS' "$W/work/checks_f4_$t.log"
done
sha256sum "$E"/rob_water_spirit_?.glb
