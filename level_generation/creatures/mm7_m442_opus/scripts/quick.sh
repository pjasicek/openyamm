#!/usr/bin/env bash
# quick.sh: rig (weights relaxed on the clips of the last run), clips, contacts and stretch only; result work/logs/_quick.txt
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus/work/tmp
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus; PY=$P/../claude_shared/gltf_venv/bin/python; export OPENBLAS_NUM_THREADS=2
{ $P/scripts/b.sh rig_mesh.py | grep -E "seam|RIG|rror|relax"; "$P/../opus_wave/on_server.sh" "$PY" -W ignore $P/scripts/clips.py > $P/work/logs/clips.log 2>&1; c=$?; [[ $c == 75 ]] && { $PY -W ignore $P/scripts/clips.py > $P/work/logs/clips.log 2>&1; c=$?; }
echo "clips $c"; grep "lift off Pony" $P/work/logs/clips.log; TAIL=80 $P/scripts/b.sh "hand_gate.py" | grep -E "in body|under|^==" | cut -c1-110; $PY -W ignore $P/scripts/stretch.py | grep "over 2.5: {"; echo FINISHED; } > $P/work/logs/_quick.txt 2>&1
