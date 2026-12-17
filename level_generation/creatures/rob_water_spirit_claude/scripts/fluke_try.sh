#!/usr/bin/env bash
# One try of the fluke and hip-fin growth on the v1 exports: params work/fluke/<tag>/p_<tier>.json, candidates
# work/fluke/<tag>/rob_water_spirit_<tier>.glb, the plates drawn in their planes, and the part gate on every clip.
# Usage: bash scripts/fluke_try.sh <tag> [tiers...]
set -euo pipefail
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
tag=$1; shift
tiers=${*:-a b c}
d=$W/work/fluke/$tag
for t in $tiers; do
  "$P" "$W/scripts/fluke_scale.py" "$W/export/rob_water_spirit_${t}_v1.glb" "$d/rob_water_spirit_$t.glb" "$d/p_$t.json" \
    2>&1 | grep -E "FLUKE|FIN|MIRROR|SAVED" | cut -c1-220
done
"$P" "$W/scripts/fluke_plot.py" "$d/plates.png" $(for t in $tiers; do echo "$d/rob_water_spirit_$t.glb"; done) 2>&1 | grep png
for t in $tiers; do
  echo "== part gate $t"
  "$P" "$W/scripts/part_gate.py" "$d/rob_water_spirit_$t.glb" 2>&1 | grep -v "Unexpected\|frozen"
done
