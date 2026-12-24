# larger pictures of the attack, the hands and the paths
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m444_opus; S=$P/scripts; R=$P/review
N=1 bash $S/steps.sh "strip.py $R/pa_front.png Attack:front:7:0-13 Attack:front:7:15-27 Attack:tq:7:0-13 Attack:tq:7:15-27 zoom=2.0,1.9,.98 + $R/st_hands.png Standing:front@R,right@R,left@R,front@L,right@L,left@L:1 Attack:front@R,right@R,left@R,front@L,right@L,left@L:1:14-14 zoom=.42,.42,.95 | strip.py $R/pa_right.png Attack:right:7:0-13 Attack:right:7:15-27 zoom=2.0,1.9,.98 + $R/traj_attack.png traj=Attack:.467 zoom=2.15,2.6,.95"
