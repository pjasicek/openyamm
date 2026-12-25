#!/usr/bin/env bash
# checks.sh <tag> <collapses> <budgets>: build, films, holes on every frame, all gates, real shadows, level switches; one heavy job after the other. Logs work/logs/reduce_*.log
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m222_opus; W=$P/work/reduce; S=$P/scripts/reduce; B=$P/work/before_reduce; L=$P/work/logs; t=$1; G=$W/mm7_m222.glb; H=$W/mm7_m222_sword_opus.glb; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"
bash $S/build.sh $t "$3" $P/$2; cp --remove-destination $W/cand/$t/mm7_m222.glb $G
python3 -B $S/shoot.py mm7_m222 $t $G weapon=$H
python3 -B $S/same.py $B/mm7_m222.glb $G > $L/reduce_same.log; python3 -B $P/../opus_wave/same_but_lods.py $B/mm7_m222.glb $G >> $L/reduce_same.log 2>&1; python3 -B $P/../opus_wave/same_but_lods.py $B/mm7_m222_sword_opus.glb $H >> $L/reduce_same.log 2>&1
for l in LOD1 LOD2 LOD3; do GB=5 bash $S/l.sh reduce/holes.py $B/mm7_m222.glb $G $l > $L/reduce_holes_$l.log 2>&1; done
bash $P/scripts/final_gates.sh $G > $L/reduce_gates.log 2>&1; $PY $P/../opus_wave/check_glb.py $H > $L/reduce_sword_check.log 2>&1
$PY $S/geomgate.py $B/mm7_m222.glb $G > $L/reduce_geom.log 2>&1
for h in 08 15; do python3 -B $S/shoot.py mm7_m222 s3old_$h $B/mm7_m222.glb weapon=$B/mm7_m222_sword_opus.glb views=sf,sb,ss,rn,au,bs shots=0:1000,1:500,2:200 shadows=1 set=video.shadows=true set=video.model_shadow_quality=3 time=$h:00; python3 -B $S/shoot.py mm7_m222 s3new_$h $G weapon=$H views=sf,sb,ss,rn,au,bs shots=0:1000,1:500,2:200 shadows=1 set=video.shadows=true set=video.model_shadow_quality=3 time=$h:00; done
python3 -B $P/scripts/switch_film.py $W/switch mm7_m222 --mount=$W/mount/$t/cooked; echo CHECKS done
