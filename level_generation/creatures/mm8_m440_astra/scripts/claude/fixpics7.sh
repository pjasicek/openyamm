#!/usr/bin/env bash
# Before and after pictures of STOP C1b (F65 and later). Before = tiles of the boards of STOP C1 (review/claude/c1), after = the same camera on the present model; F71: the mesh of the morning of 27 December, first X harness (only parts above the belt, its skirt joints are gone).
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m440_astra; O=$P/review/claude/fixes; T=$P/work/d/fix; B=$P/review/claude/c1; C=$P/scripts/claude; M=$P/work/c/M440.npz; export OMP_NUM_THREADS=2
python3 $C/shots.py $M $T/arms.png size=600x600 width=760 cols=4 on=B_Spine2 off=0,-120,0 club=0 Standing:f0:0 Standing:f0:90 Standing:f0:-90 Standing:f0:180 &
python3 $C/shots.py $M $T/skirt.png club=0 size=560x560 width=1000 cols=2 on=B_Pelvis off=0,-120,0 Attack:f57:0 Walking:f22:0 & wait
for k in before after; do a=$T/arms.png; [ $k = before ] && a=$B/07_arms.png
convert \( $a -crop 600x600+0+0 +repage \) \( $a -crop 600x600+1800+0 +repage \) +append -quality 82 $O/F65_$k.jpg
convert \( $a -crop 600x600+0+0 +repage \) \( $a -crop 600x600+1200+0 +repage \) +append -quality 82 $O/F66_$k.jpg; done
convert $B/08_skirt_attack_walk.png -crop 560x560+0+0 +repage $T/s0.png; convert $B/08_skirt_attack_walk.png -crop 560x560+0+560 +repage $T/s1.png; convert $T/s0.png $T/s1.png +append -quality 82 $O/F68_before.jpg; convert $T/skirt.png -quality 82 $O/F68_after.jpg
convert $B/03_front_whole.png -crop 855x620+1710+560 +repage -quality 82 $O/F67_before.jpg; convert $P/review/claude/c1b/01_front.png -crop 855x620+1710+560 +repage -quality 82 $O/F67_after.jpg
convert $B/03_front_whole.png -crop 400x300+1950+540 +repage -resize 200% -quality 82 $O/F69_before.jpg; convert $P/review/claude/c1b/01_front.png -crop 400x300+1950+540 +repage -resize 200% -quality 82 $O/F69_after.jpg
pair() { n=$1; shift; python3 $C/shots.py $P/work/e/M440_pred.npz $T/${n}_before.png club=0 size=560x480 cols=2 "$@" & python3 $C/shots.py $M $T/${n}_after.png club=0 size=560x480 cols=2 "$@" & wait; for k in before after; do convert $T/${n}_$k.png -quality 82 $O/${n}_$k.jpg; done; }
pair F71 width=560 on=B_Spine2 off=0,150,60 Hit:f17:90 Hit:f17:20
for k in before after; do a=$P/review/claude/c1b/11_head_six_sides.png; [ $k = before ] && a=$B/05_head_six_sides.png
convert \( $a -crop 620x620+620+0 +repage \) \( $a -crop 620x620+0+620 +repage \) +append -quality 82 $O/F70_$k.jpg; done
