#!/bin/bash
# UVs of the sets given (default all three): uvs.sh [set ...]
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra; export TMPDIR=$P/work/tmp PYTHONDONTWRITEBYTECODE=1; [ $# -gt 0 ] || set -- Head Body Bow
python3 $P/scripts/paint/uv_in.py || exit 1
for s in "$@"; do /snap/bin/blender --background --factory-startup -t 6 --python-exit-code 1 --python $P/scripts/paint/uv.py -- $s > $P/work/uv2/log_$s.txt 2>&1; echo "$s exit $?"; grep -E "^  |^UV |FALLBACK|Error|error" $P/work/uv2/log_$s.txt; done
