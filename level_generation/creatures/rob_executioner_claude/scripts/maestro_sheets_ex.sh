#!/usr/bin/env bash
# Stand, head and clip sheets of tier ex_a beside Maestro xm1024 (the Executioner set; Maestro holds the scythe in his
# left hand, this model in the right as the brief asks; the set has no dead frames, so the last death frame stands in):
# review/maestro_{stand,head,clips}.png (the head boxes leave out the scythe blade above his head)
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude
N=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native/xm1024
S=$here/review/shots_ex_a; M="python3 $here/scripts/maestro_sheet.py"
$M $here/review/maestro_stand.png "stand 3/4=$S/st_q.png@200,20,836,740=$N/stand/xm1024sa1.png" "stand front=$S/st_f.png@200,20,836,740=$N/stand/xm1024sa0.png" \
  "stand side=$S/st_l.png@200,20,836,740=$N/stand/xm1024sa2.png" "stand back=$S/st_b.png@200,20,836,740=$N/stand/xm1024sa4.png"
$M $here/review/maestro_head.png "head front=$S/head_f.png=$N/stand/xm1024sa0.png@40,35,200,135" \
  "head 3/4=$S/head_q.png=$N/stand/xm1024sa1.png@20,35,180,135" "head side=$S/head_l.png=$N/stand/xm1024sa2.png@0,35,160,135"
$M $here/review/maestro_clips.png "swing windup 3/4=$S/att_w.png@200,20,836,740=$N/attack/xm1024ab1.png" \
  "swing sweep front=$S/att_f.png@200,20,836,740=$N/attack/xm1024ae0.png" "Death side=$S/die_l.png@200,20,836,740=$N/die/xm1024dc2.png" \
  "Dead 3/4=$S/dead_q.png@200,200,836,740=$N/die/xm1024dg1.png"
