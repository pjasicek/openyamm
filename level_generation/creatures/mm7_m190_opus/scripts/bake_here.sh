#!/usr/bin/env bash
# bake_here.sh <sets>: like bake.sh, on this PC
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m190_opus/work/tmp
D=$(dirname "$(realpath "$0")"); L=$D/../work/logs; PY=$D/../../claude_shared/gltf_venv/bin/python
for s in ${@:-Head Body}; do ( "$D/../../opus_wave/heavy3.sh" 8 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$D/bake.py" -- $s > "$L/bake_$s.log" 2>&1; echo "$s $?" ) & done; wait
$PY "$D/detail.py" && $PY "$D/maps0.py" && bash "$D/render_sheets.sh"
