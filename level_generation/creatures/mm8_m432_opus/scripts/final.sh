#!/usr/bin/env bash
[[ -e /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m432_opus/work/PAUSE ]] && { echo "paused: work/PAUSE exists"; exit 0; }
# final.sh <run> [project|merge|compose]: the whole way from the paint to STOP B: maps, sword and scabbard, LODs, candidate, gates, game sequences, textured pictures. Installs nothing.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m432_opus; S=$P/scripts; L=$P/work/logs; export TMPDIR=$P/work/tmp; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; set -e
$PY $S/props_glb.py > $L/props_glb.log 2>&1; bash $S/paint.sh ${2:-compose} > $L/paint.log 2>&1; bash $S/reduce/build.sh $LV > $L/lods.log 2>&1; bash $S/candidate.sh > $L/candidate.log 2>&1; echo built
bash $S/final_gates.sh > $L/final_gates.log 2>&1 & bash $S/stop_b_game.sh $1 > $L/stop_b_game.log 2>&1; wait; bash $S/stop_b.sh > $L/stop_b.log 2>&1
{ $PY $P/../claude_shared/texture_quality.py $P/export/mm8_m432.glb $P/export/mm8_m432_sword_opus.glb; $PY $S/wax.py $P/export/mm8_m432.glb; for g in sword_opus; do $PY $P/../opus_wave/check_glb.py $P/export/mm8_m432_$g.glb; done; } > $L/texture.log 2>&1; echo done
