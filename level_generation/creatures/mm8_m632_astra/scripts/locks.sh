#!/bin/bash
set -eu
p=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra
s=$p/scripts
r=$p/review/a
python3 "$s/export.py"
python3 "$s/changes.py"
/snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P "$s/touch.py" -- where > "$r/contact.log"
if grep '^first at' "$r/contact.log"; then exit 2; fi
python3 "$s/metrics.py" > "$r/metrics.log"
bash "$s/review.sh" blend look see
python3 "$s/checks/check_glb.py" "$p/export/mm8_m632.glb" "$p/export/mm8_m632_crossbow_astra.glb" > "$r/check.log"
if (( $# )); then bash "$s/uv.sh" "$@"; fi
