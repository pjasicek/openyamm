#!/usr/bin/env bash
# Dead-pose candidates for the grown wings, with the wing-wing check: per candidate DEAD L and R (raise sweep fold wave)
# build the GLB, run the wing gate and wing_cross.py on Dead and Death, and draw the coloured Dead frame.
# Usage: wscale_dead2.sh <name> "<L r s k w>" "<R r s k w>" [...]
set -uo pipefail
M=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_manticore_claude
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
D='"DEATH": [[0.0, 0, 0, 0, 0], [0.25, -15, 15, 0, 5], [0.45, -20, 25, 15, 0], [0.62, 5, 20, 35, 0]]'
while [[ $# -ge 3 ]]; do
  n=$1; l=$2; r=$3; shift 3
  o="$M/work/wscale/$n.json"
  echo "{\"BASE_RAISE\": 20, \"DEAD\": {\"L\": [${l// /, }], \"R\": [${r// /, }]}, $D}" > "$o"
  "$P" "$M/scripts/wing_scale.py" "$M/export/rob_manticore.glb" "$M/work/wscale/$n.glb" 1.7 "$o" > /dev/null 2>&1
  echo "== $n L [$l] R [$r]"
  "$P" "$M/scripts/wing_gate.py" "$M/work/wscale/$n.glb" "$M/work/wscale/strip_$n.png" Dead Death 2>&1 | grep -v "Unexp\|frozen"
  "$P" "$M/scripts/wing_cross.py" "$M/work/wscale/$n.glb" Dead Death 2>&1 | grep -v "Unexp\|frozen"
  "$P" "$M/scripts/side_colours.py" "$M/work/wscale/$n.glb" Dead 0.0 "$M/work/wscale/col_$n.png" 2>&1 | grep -v "Unexp\|frozen"
done
