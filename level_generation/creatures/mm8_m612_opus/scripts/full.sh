#!/bin/bash
# parts to boards in one go (after a change of parts.json, stand.json or a clip): game mesh, rig, clips, folds, GLB, all gates, films, boards. About 10 min; `full.sh clips` leaves mesh and rig alone, 5 min
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m612_opus; S=$P/scripts; export OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4
if [ "$1" = clips ]; then L=$P/work/logs/gates; python3 $S/clips2.py && python3 $S/folds.py fix && python3 $S/export_clay.py | tail -1 && python3 $S/motion.py > $L/motion.txt && python3 $S/look_turn.py > $L/look.txt && bash $S/gates.sh || exit 1
else bash $S/s6.sh || exit 1; fi
python3 /home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/postprocess/gait_gate.py --world mm8 --model mm8_m612.glb --candidate $P/export/clay.glb > $P/work/logs/gates/stride_floor.txt 2>&1
export OPENBLAS_NUM_THREADS=3 OMP_NUM_THREADS=3
bash $S/see_through.sh & (O=/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave; export TMPDIR=$P/work/tmp; STEP=1 $O/leadh_film.sh mm8_m612 $P/export/clay.glb $P/work/film/blow Attack,Cast; STEP=2 $O/leadh_film.sh mm8_m612 $P/export/clay.glb $P/work/film/rest Walking,Hit,Death,Fidget) &
python3 $S/boards.py > $P/work/logs/heights.txt & (python3 $S/compare.py; python3 $S/heights.py; python3 $S/audit_board.py; python3 $S/boards2.py) &
wait; python3 $S/measure.py > $P/work/logs/measure.txt; echo FULLDONE
