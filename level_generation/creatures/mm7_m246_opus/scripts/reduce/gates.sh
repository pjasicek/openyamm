#!/usr/bin/env bash
# gates.sh <name>: old against new with the same tools -> work/reduce/<name>/gates.txt
P=$(realpath "$(dirname "$0")/../.."); C=$P/..; W=$P/work/reduce; O=$W/$1; PY=$C/claude_shared/gltf_venv/bin/python; H=$C/opus_wave/heavy3.sh; export TMPDIR=$P/work/tmp; old=$W/before/mm7_m246.glb
echo "== sane"; $PY $P/scripts/reduce/sane.py $old $O/cand.glb 2>&1 | grep -v Warn; echo "== sword"; $PY $P/scripts/reduce/sane.py $W/before/mm7_m246_sword.glb $W/sword1.glb 2>&1 | grep -v Warn
echo "== check_glb"; $PY $C/opus_wave/check_glb.py $O/cand.glb $W/sword1.glb 2>&1 | grep "tri\|FAIL\|LOOK\|RESULT" | cut -c1-260
echo "== uv"; python3 $(find $C -maxdepth 3 -name reduction_uv_audit.py | head -1) $O/cand.glb $old --json $O/uv.json 2>&1 | cut -c1-240
for g in $old $O/cand.glb; do for l in LOD0 LOD1 LOD2 LOD3; do $H 5 /snap/bin/blender --background --factory-startup --threads 4 --python $P/scripts/see_through.py -- $g $l > $O/st.txt 2>&1; echo "$(basename $(dirname $g)) $(grep 'holes' $O/st.txt)"; grep "SEE    " $O/st.txt | head -3 | cut -c1-200; done; done
$PY $P/scripts/reduce/mix.py $old $O/cand.glb $O/mix.glb; echo "== bend"; for g in $old $O/mix.glb; do echo $g; $H 5 $PY $P/scripts/bend.py $g LOD1,LOD2,LOD3 Standing Jog Attack Death 2>&1 | grep -v "Warn\|waiting" | tail -14 | cut -c1-200; done
echo DONE
