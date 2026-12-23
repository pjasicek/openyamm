#!/usr/bin/env bash
# cavity.sh [Head Body]: cavity.py here
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m190_opus/work/tmp
D=$(dirname "$(realpath "$0")"); L=$D/../work/logs
for s in ${@:-Head Body}; do ( "$D/../../opus_wave/heavy3.sh" 6 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$D/cavity.py" -- $s > "$L/cav_$s.log" 2>&1; echo "$s $?"; grep "BAKED\|Error" "$L/cav_$s.log" ) & done; wait
