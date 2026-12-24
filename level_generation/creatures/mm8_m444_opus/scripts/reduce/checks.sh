#!/usr/bin/env bash
# checks.sh <tag>: gates of a candidate: check_glb, UV charts of LOD1 against the installed model, see-through of LOD1 and LOD2, LOD1's shadow mesh forced into every slot and filmed at shadow quality 3 at two times of day, switch film of old and new
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m444_opus; C=$P/..; D=$P/scripts/reduce; W=$P/work/reduce; t=$1; G=$W/cand/$t/mm8_m444.glb; PY="$C/claude_shared/gltf_venv/bin/python -W ignore -B"; H=$C/opus_wave/heavy3.sh; export TMPDIR=$W/tmp OPENBLAS_NUM_THREADS=4
$PY $C/opus_wave/check_glb.py $G
$PY $C/claude_shared/reduction_uv_audit.py $G $W/before/source_mm8_m444.glb
for l in LOD1 LOD2; do bash $H 4 /snap/bin/blender --background --factory-startup --threads 4 --python $C/opus_wave/see_through.py -- $G $l > $W/tmp/see_$l.log 2>&1; grep "^SEE\|Error" $W/tmp/see_$l.log | cut -c1-230; done
mkdir -p $W/cand/s1old $W/cand/s1new; $PY $D/one_shadow.py $W/before/plain/mm8_m444.glb 1 $W/cand/s1old/mm8_m444.glb; $PY $D/one_shadow.py $G 1 $W/cand/s1new/mm8_m444.glb
for h in 08:00 15:30; do for x in s1old s1new; do $PY $D/film.py mm8_m444 $x $W/cand/$x/mm8_m444.glb weapon=$W/before/plain/mm8_m444_sword.glb views=sf,sb,ss,rn,at,ab shots=0:550,0:1000 shadows=1 set=video.shadows=true set=video.model_shadow_quality=3 time=$h; done
  for px in 550 1000; do echo "== sun $h, $px px"; $PY $D/s3sheet.py mm8_m444 s1old s1new $px 0 $W/sheets/shadow_${h%%:*}_$px.png; done; done
for x in old $t; do $PY $D/switch_film.py $W/film/switch_$x $W/mount/$x/cooked mm8_m444; done
