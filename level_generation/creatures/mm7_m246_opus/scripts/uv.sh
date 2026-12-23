#!/usr/bin/env bash
# uv.sh [quick]: the three texture sets, side by side on the server (here when it is full)
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m246_opus/work/tmp
D=$(dirname "$(realpath "$0")"); R=$(realpath "$D/.."); W=$R/../opus_wave
for s in Head Body Sword; do ( a=(/snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$D/uv.py" -- $s ${1:-}); l=$R/work/logs/uv_$s.log; "$W/heavy3.sh" 6 "${a[@]}" > "$l" 2>&1; echo "$s $?"; grep "FALLBACK\|^UV \|^GEO\|Error" "$l" | cut -c1-1500 ) & done; wait
