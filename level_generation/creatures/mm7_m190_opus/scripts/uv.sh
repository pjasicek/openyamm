#!/usr/bin/env bash
# uv.sh [quick]: both texture sets side by side, here (PartUV)
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m190_opus/work/tmp
D=$(dirname "$(realpath "$0")"); R=$(realpath "$D/.."); W=$R/../opus_wave
for s in Head Body; do ( l=$R/work/logs/uv_$s.log; "$W/heavy3.sh" 6 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$D/uv.py" -- $s ${1:-} > "$l" 2>&1; echo "$s $?"; grep "FALLBACK\|^UV \|^GEO\|Error" "$l" | cut -c1-1500 ) & done; wait
