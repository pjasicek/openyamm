#!/usr/bin/env bash
# checkall.sh: every test of cand/final against work/reduce/before: films and numbers of LOD1 to LOD3, same bytes, UV audit, see-through, faces against normals, outside of the shadow, check_glb -> work/reduce/check_final/
S=$(builtin cd "$(dirname "$0")" && pwd); P=$(builtin cd "$S/../.." && pwd); W=$P/work/reduce; O=$W/check_final; mkdir -p $O; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; m=$W/cand/final/mm8_m428.glb; b=$W/before/source_mm8_m428.glb; export TMPDIR=$W/tmp
$PY $S/verify.py $b $m > $O/verify.txt 2>&1; for x in final:$m before:$b; do $PY $P/../claude_shared/reduction_uv_audit.py ${x#*:} $b > $O/uv_${x%%:*}.txt 2>&1; done; $PY $S/geomgate.py $b $W/cand/final_shadow.glb > $O/geom.txt 2>&1
$PY $P/../opus_wave/check_glb.py $m > $O/check_glb.txt 2>&1
bash $S/gates.sh $m final > $O/see.txt 2>&1
timeout 900 python3 -B $S/film.py mm8_m428 final $m levels=1,2,3 $FILM > $O/film.txt 2>&1
for l in 1 2 3; do python3 -B $S/cmp.py mm8_m428 old final $l $W/sheets/mm8_m428_LOD$l.png > $O/num_L$l.txt 2>&1; echo LOD$l; tail -2 $O/num_L$l.txt | grep mean; done; grep -h SEE $O/see.txt; tail -3 $O/check_glb.txt; echo CHECKED
