#!/usr/bin/env bash
# gates.sh [clip ...]: hand_gate.py, four clips at a time in one heavy slot (each is one light thread)
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m226_opus/work/tmp; D=$(dirname "$(realpath "$0")"); L=$D/../work/logs; [[ $# -gt 0 ]] || set -- Standing Walking Running Sprint Attack Hit Fidget Death
if [[ -z "${IN_SLOT:-}" ]]; then IN_SLOT=1 exec bash "$D/../../opus_wave/heavy3.sh" 6 bash "$D/gates.sh" "$@"; fi
printf "%s\n" "$@" | xargs -P 4 -I{} sh -c "timeout 500 /snap/bin/blender --background --factory-startup --threads 1 --python-exit-code 1 --python $D/hand_gate.py -- {} > $L/hg_{}.log 2>&1"
for k in "$@"; do grep "^==\|^   \|Error" $L/hg_$k.log | cut -c1-420; done
