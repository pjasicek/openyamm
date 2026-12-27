# c_uv.sh [out folder]: UV trial of both sets, on this PC (heavy3.sh). Not frozen before the lead's word. Logs work/tmp/uv_*.txt
export PYTHONDONTWRITEBYTECODE=1      # nothing outside this project, not even caches in claude_shared/
D=$(dirname $(readlink -f $0)); T=$D/../work/tmp; export TMPDIR=$T
for s in Head Body; do $D/../../opus_wave/heavy3.sh 8 /snap/bin/blender --background --factory-startup -t 6 --python-exit-code 1 --python $D/uv.py -- $s "$@" > $T/uv_$s.txt 2>&1; echo "$s exit $?"; grep -E "^UV |px per metre|FALLBACK|allback|Error" $T/uv_$s.txt; done
