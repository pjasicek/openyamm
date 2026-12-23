#!/usr/bin/env bash
# gates_any.sh <project> <new.glb>: the gates of a finished candidate, old (work/reduce/before) and new with the same tools, one after the other -> stdout. Works for every project with a work/reduce/config.json.
H=$(realpath "$(dirname "$0")"); C=$H/../../..; P=$(realpath $C/$1); n=${1%_opus}; W=$P/work/reduce; N=$2; O=$W/before/$n.glb; export REDUCE_PROJECT=$P TMPDIR=$P/work/tmp; PY="$C/claude_shared/gltf_venv/bin/python -W ignore"; V=$C/opus_wave/heavy3.sh; g=$W/gates; mkdir -p $g
echo "== same bytes"; $PY $H/samebytes.py $O $N; echo "== sane"; $PY $H/sane.py $O $N; echo "== check_glb"; $PY $C/opus_wave/check_glb.py $N | grep "FAIL\|LOOK\|RESULT" | cut -c1-240
echo "== uv"; python3 $(find $C -maxdepth 3 -name reduction_uv_audit.py | head -1) $N $O --json $g/uv.json | cut -c1-240
echo "== see-through"; for l in LOD0 LOD1 LOD2 LOD3; do for f in $O $N; do [[ $l == LOD0 && $f == "$N" ]] && continue; w=new; [[ $f == "$O" ]] && w=old; $V 5 /snap/bin/blender --background --factory-startup --threads 4 --python $C/opus_wave/see_through.py -- $f $l > $g/st_${l}_$w.txt 2>&1; echo "$l $w $(grep holes $g/st_${l}_$w.txt)"; grep "SEE    " $g/st_${l}_$w.txt | head -3 | cut -c1-200; done; done
echo GATESDONE
