#!/bin/bash
# films.sh: all films of STOP A into review/claude/films (before = the state handed over, rows on top)
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_7m452_astra; K=$P/scripts/claude; PY=$C/claude_shared/gltf_venv/bin/python; W1=$P/work/claude; O=$P/review/claude/films; export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
mkdir -p $O; NOW=$W1/rig.npz:$W1/bill.npz; OLD=$P/work/rig.npz:$P/work/bill.npz:$P/work/clips.npz:before; F="$PY $K/movie.py"
$F $O/attack_now.mp4 480 Attack $NOW:$W1/clips.npz --views 0:4,45:6,315:6,90:4,270:4,0:75 --eye --cols 4 --path --hit .8 &
$F $O/attack_before_after.mp4 460 Attack $OLD $NOW:$W1/clips.npz:now --views 0:4,270:4,45:6 --eye --path --hit .8 &
$F $O/attack_three_donors.mp4 460 Attack $NOW:$W1/try_ax1.npz:"A two-handed axe hew" $NOW:$W1/try_ax5.npz:"B two-handed axe, second" $NOW:$W1/try_sw5.npz:"C long sword" --views 0:4,315:6,270:4 --eye --path --hit .8 &
wait
for c in Standing:1:1 Walking:3:4 Jog:4:4 Hit:2:4; do IFS=: read n l s <<< "$c"; q=$(echo $n | tr A-Z a-z); $F $O/${q}_before_after.mp4 400 $n $OLD $NOW:$W1/clips.npz:now --views 0:4,45:6,90:4,270:4 --loops $l --slow $s & done; wait
$F $O/fidget_before_after.mp4 400 Fidget $OLD $NOW:$W1/clips.npz:now --views 0:4,45:6,315:6,270:4 --loops 1 --slow 2 &
$F $O/death_before_after.mp4 460 Death $OLD $NOW:$W1/clips.npz:now --views 0:4,90:4,300:30 --loops 2 --slow 4 --size 3.4 &
wait; ls -la $O
