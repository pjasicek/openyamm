#!/bin/bash
set -eu
p=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra
s=$p/scripts
for q in "$@"
do
    /snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P "$s/layout.py" -- "$q" > "$p/review/b/uv$q.log"
done
python3 "$s/uv_gate.py" | tee "$p/review/b/layout.log"
