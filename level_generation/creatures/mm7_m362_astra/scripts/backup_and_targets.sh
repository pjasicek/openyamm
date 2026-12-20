#!/bin/bash
# Back up the installed source GLB and the nine actors.yml rows; print the gait targets.
set -eu
R=/home/pjasicek/github/OpenYAMM
P=$R/level_generation/creatures/mm7_m362_astra
B=$P/work/before_install
mkdir -p "$B"
cp -p "$R/assets_source/worlds/mm7/models/mm7_m362.glb" "$B/mm7_m362.glb"
sed -n 4600,4825p "$R/assets_dev/worlds/mm7/models/actors.yml" > "$B/actors_rows.yml"
sha256sum "$B/mm7_m362.glb" "$R/assets_dev/worlds/mm7/models/mm7_m362.glb" > "$B/sha256.txt"
python3 "$R/level_generation/creatures/claude_shared/postprocess/gait_gate.py" --world mm7 --model mm7_m362.glb > "$P/review/inputs/gait_targets.txt" 2>&1 || true
tail -3 "$B/actors_rows.yml"
cat "$P/review/inputs/gait_targets.txt" | head -5
cat "$B/sha256.txt"
