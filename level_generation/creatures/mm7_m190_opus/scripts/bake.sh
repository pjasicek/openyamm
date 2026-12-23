#!/usr/bin/env bash
# bake.sh: both texture sets baked side by side, then mail rings and the normal maps the painting starts from
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m190_opus/work/tmp
D=$(dirname "$(realpath "$0")"); L=$D/../work/logs; W=$D/../../opus_wave; PY=$D/../../claude_shared/gltf_venv/bin/python
for s in ${@:-Head Body}; do ( b=(/snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$D/bake.py" -- $s); CAP=8 "$W/on_server.sh" "${b[@]}" > "$L/bake_$s.log" 2>&1 || "$W/heavy3.sh" 8 "${b[@]}" > "$L/bake_$s.log" 2>&1; echo "$s $?"; grep "BAKED\|NO HIGH\|Error" "$L/bake_$s.log" ) & done; wait
$PY "$D/detail.py" && $PY "$D/maps0.py"
