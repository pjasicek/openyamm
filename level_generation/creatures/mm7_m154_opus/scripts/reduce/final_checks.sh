#!/usr/bin/env bash
# final_checks.sh: every check of the final candidate against the installed model. Logs in work/reduce/tmp/final/.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_m154_opus; W=$P/work/reduce; S=$P/scripts/reduce; L=$W/tmp/final; F=$W/cand/final/mm7_m154.glb; V="$C/claude_shared/gltf_venv/bin/python -B -W ignore"; mkdir -p $L
for t in final old; do g=$F; [[ $t == old ]] && g=$W/before/plain/mm7_m154.glb
  for l in LOD1 LOD2 LOD3; do $C/opus_wave/heavy3.sh 6 blender -b -P $C/opus_wave/see_through.py -- $g $l > $L/see_${t}_$l.log 2>&1; done; done      # one heavy job at a time
$V $C/opus_wave/check_glb.py $F > $L/check.log 2>&1
$V $C/claude_shared/reduction_uv_audit.py $F $P/work/lod0.glb > $L/uv.log 2>&1
$C/lod_repair_claude/venv/bin/python -B -W ignore $S/light.py old $W/build/final > $L/light.log 2>&1
FILM="levels=1" bash $S/films.sh final
FILM="levels=2,3" bash $S/films.sh final
for l in 1 2 3; do $V $S/cmp.py mm7_m154 old final $l > $L/cmp_$l.log 2>&1; done
$V $S/tri.py 1 550 2 $W/sheets/final_L1.png sf,sb,at,rn,dh old final; $V $S/tri.py 1 550 3 $W/sheets/final_L1big.png ss,wk old final
for x in old final; do python3 -B $S/switch_film.py $W/film/switch_$x $W/mount/$x/cooked mm7_m154; done
