#!/usr/bin/env bash
# Stand, head and clip sheets of tier ad_a beside Maestro xm1430 (the Archdevil set; it has no walk frames):
# review/maestro_{stand,head,clips}.png
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_archdevil_claude
N=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native/xm1430
S=$here/review/shots_ad_a; M="python3 $here/scripts/maestro_sheet.py"
$M $here/review/maestro_stand.png "stand 3/4=$S/st_q.png@310,20,726,740=$N/stand/xm1430sa1.png" "stand front=$S/st_f.png@310,20,726,740=$N/stand/xm1430sa0.png" \
  "stand side=$S/st_l.png@310,20,726,740=$N/stand/xm1430sa2.png" "stand back=$S/st_b.png@310,20,726,740=$N/stand/xm1430sa4.png"
$M $here/review/maestro_head.png "head front=$S/head_f.png=$N/stand/xm1430sa0.png@top0.27" \
  "head 3/4=$S/head_q.png=$N/stand/xm1430sa1.png@top0.27" "head side=$S/head_l.png=$N/stand/xm1430sa2.png@top0.27"
$M $here/review/maestro_clips.png "AttackMelee 3/4=$S/att_q.png@260,20,776,740=$N/attack/xm1430ae1.png" \
  "AttackMelee side=$S/att_l.png@260,20,776,740=$N/attack/xm1430ae2.png" "Death side=$S/die_l.png@260,20,776,740=$N/die/xm1430dc2.png" \
  "Dead 3/4=$S/dead_q.png@200,200,836,740=$N/dead/xm1430xa1.png"
