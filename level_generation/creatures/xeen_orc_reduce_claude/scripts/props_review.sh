#!/usr/bin/env bash
# Before/after renders and sheets of the rigid attachments (LOD0 and LOD1), UV audit and winding per prop.
# Usage: props_review.sh   (reads work/props_list.txt: <part>:<candidate glb>)
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; cd "$here"; R=/home/pjasicek/github/OpenYAMM
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
BL="flock work/blender.lock scripts/cap.sh /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1"
while IFS=: read p c; do
  for lv in 0 1; do
    LEVEL=$lv $BL -P scripts/prop_shots.py -- $here/work/before/xeen_orc_$p.glb $here/review/props/installed_l$lv $p 400 2>&1 | grep -E "PROP|Error"
    LEVEL=$lv $BL -P scripts/prop_shots.py -- $here/$c $here/review/props/cand_l$lv $p 400 2>&1 | grep -E "PROP|Error"
  done
  $G $R/level_generation/creatures/claude_shared/reduction_uv_audit.py $c work/before/xeen_orc_$p.glb --json review/gates/uv_audit_$p.json 2>&1 | grep -E "LOD[01] "
  python3 $R/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py $c | tail -1
done < work/props_list.txt
