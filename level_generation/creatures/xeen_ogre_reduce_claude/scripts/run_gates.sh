#!/usr/bin/env bash
# Gate blends (installed and candidate LOD0 on the creature project's rig_v6 master) and the project's gates on both.
# Usage: [MODEL=xeen_orc NODE=Orc PROJ=xeen_orc_claude ACTS="..."] run_gates.sh <candidate glb> <label>
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; cd "$here"
MODEL=${MODEL:-xeen_orc}; NODE=${NODE:-Orc}; PROJ=${PROJ:-xeen_orc_claude}
ACTS=${ACTS:-"Standing Walking Running Attack Cast Hit Death Fidget"}
BL="flock ../xeen_orc_reduce_claude/work/blender.lock scripts/cap.sh /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1"
mkdir -p work/gates
for pair in "installed:work/before/$MODEL.glb" "$2:$1"; do
  l=${pair%%:*}; g=${pair#*:}
  if [ ! -f work/gates/gate_$l.blend ]; then
    $BL -P scripts/gate_blend.py -- "$here/../$PROJ/work/rig_v6.blend" "$here/$g" $NODE "$here/work/gates/gate_$l.blend" 2>&1 | grep -E "MAP|GATE|Error|assert"
  fi
  scripts/gates.sh "$here/work/gates/gate_$l.blend" $l "$ACTS" > work/gates/gates_$l.txt 2>&1
done
diff work/gates/gates_installed.txt work/gates/gates_$2.txt > work/gates/gates_diff_$2.txt; echo "DIFF lines $(wc -l < work/gates/gates_diff_$2.txt)"
