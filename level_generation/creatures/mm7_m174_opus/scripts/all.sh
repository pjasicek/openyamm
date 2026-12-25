#!/usr/bin/env bash
# all.sh: maps -> LOD0 with the clips of work/clips.npz -> light LODs (reduce/levels.sh; triangle lists of work/reduce/all as they are, a level named after the first word is collapsed again) -> second clip names -> export -> cooked candidate, all inside this project
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m174_opus; export TMPDIR=$P/work/tmp PYTHONDONTWRITEBYTECODE=1; set -e
bash $P/scripts/paint.sh ${1:-compose} > $P/work/logs/paint.log 2>&1; W=$P/work/reduce; $P/../claude_shared/gltf_venv/bin/python -W ignore -B $P/scripts/put_clips.py $P/work/lod0.glb $W/lod0_new.glb; mv $W/lod0_new.glb $W/lod0_src.glb
source $P/scripts/reduce/levels.sh; CAP_GB=16 LOD_WORKERS=4 BASE_LODS=$W/all bash $P/scripts/reduce/build.sh rebuild "${@:2}" > $P/work/logs/lods.log 2>&1; grep -q '^exit 0' $P/work/logs/lods.log
cp $W/rebuild/mm7_m174.glb $W/new.glb; mv $W/new.glb $W/mm7_m174.glb; bash $P/scripts/reduce/finish.sh $W/mm7_m174.glb $P/export/mm7_m174.glb
 bash $P/scripts/candidate.sh > $P/work/logs/candidate.log 2>&1; tail -1 $P/work/logs/lods.log; ls -la $P/export/mm7_m174.glb
