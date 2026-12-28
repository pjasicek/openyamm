#!/usr/bin/env bash
# check_b.sh: everything STOP B needs from the finished candidate: GLB with part names, all gates, texture_quality, boards, films, candidate files and game pictures
export BOARDS=${BOARDS:-stop_b2}
T=$(dirname "$(realpath "$0")"); P=$(realpath $T/../../..); Q=$P/work/claude/gates_p; mkdir -p $Q; export OPENBLAS_NUM_THREADS=1
for w in Body Head Club; do ONLY=$w python3 -B $T/compose.py > $Q/compose_$w.txt 2>&1 & done; wait; python3 -B $T/ramps.py | grep b1; python3 -B $T/glb.py | tail -2 || exit 1
bash $T/gates_p.sh > $Q/all.log 2>&1; echo gates $?
R=$(realpath $P/..)/lod_repair_claude/export
python3 -B $P/scripts/texture_quality.py $P/export/mm7_m302_p.glb $P/export/mm7_m302_club_p.glb $R/mm6_dwa1.glb $P/work/before_claude/mm7_m302.glb > $Q/texture_quality.txt 2>&1; echo quality $?
for b in head body accepted materials looks attack; do python3 -B $T/stop_b.py $b & done; python3 -B $T/film_p.py & python3 -B $T/film_p.py Fidget -1 & python3 -B $P/scripts/claude/handview.py $P/export/mm7_m302_p.glb $P/review/claude/$BOARDS/hands_four_sides.jpg m302_b1 & python3 -B $P/scripts/claude/turned.py $P/export/mm7_m302_p.glb > $Q/turned.txt 2>&1 & python3 -B $T/mesh_b.py & wait
python3 -B $T/spot_cap.py $P/work/tmp/spot_cap.jpg; python3 -B $T/lessons.py; python3 -B $T/cap_round.py
python3 -B $P/scripts/claude/arm_in_hair.py $P/export/mm7_m302_p.glb > $Q/arm_in_hair.txt 2>&1
bash $T/cand.sh | tail -4
