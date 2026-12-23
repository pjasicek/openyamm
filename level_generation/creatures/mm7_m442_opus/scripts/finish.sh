#!/usr/bin/env bash
# finish.sh [low]: (game mesh,) rig, clips, rig again with weights relaxed on these clips, clips, then every gate and report picture. Result: work/logs/_finish.txt
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus/work/tmp
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus; PY=$P/../claude_shared/gltf_venv/bin/python; export OPENBLAS_NUM_THREADS=2; T=$P/work/tmp; L=$P/work/logs/_finish.txt
CL() { "$P/../opus_wave/on_server.sh" "$PY" -W ignore $P/scripts/clips.py > "$1" 2>&1; c=$?; [[ $c == 75 ]] && { $PY -W ignore $P/scripts/clips.py > "$1" 2>&1; c=$?; }; return $c; }      # the second machine first
{ if [[ ${1:-} == low ]]; then LIMIT=900 TAIL=40 $P/scripts/b.sh "seq.py low.py + rig_mesh.py" | grep -E "rror|LOW|collar|relax|-> 1" | cut -c1-260; CL $P/work/logs/clips0.log || exit 1; fi
bash $P/work/patch/fin2.sh
$P/scripts/b.sh "seq.py film.py $T/sil_stand.png views Standing 0 0,-45,-90 .9 2.1 + film.py $T/sil_wind.png views Attack 16 0,-45,-90 .9 2.1 + film.py $T/sil_blow.png views Attack 27 0,-45,-90 .9 2.1 + film.py $T/sil_jog.png views Jog 5 0,-45,-90 .9 2.1 + film.py $T/silm_stand.png mask Standing 0 0,-45,-90 .9 2.1 + film.py $T/silm_wind.png mask Attack 16 0,-45,-90 .9 2.1 + film.py $T/silm_blow.png mask Attack 27 0,-45,-90 .9 2.1 + film.py $T/silm_jog.png mask Jog 5 0,-45,-90 .9 2.1" | grep -E "rror|-> 1"
$PY $P/scripts/silhouette.py; echo FINISHED; } > $L 2>&1
