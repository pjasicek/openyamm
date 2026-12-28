#!/bin/bash
set -eu
p=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra
python3 "$p/scripts/export.py"
/snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P "$p/scripts/touch.py" -- "$@" > "$p/work/touch.log"
cat "$p/work/touch.log"
python3 "$p/scripts/metrics.py" > "$p/review/a/metrics.log"
python3 "$p/scripts/checks/scan.py" "$p/export/mm8_m632.glb" > "$p/review/a/scan.log"
