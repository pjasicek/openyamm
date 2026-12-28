#!/usr/bin/env bash
# views.sh: painted views of the final clips for the panel, two Blenders at a time: attack from the victim's eyes, attack from the sword side, corpse from above and as the player sees it, sprint -> review/stopB/9_* to 13_*
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_ske_opus; B=$P/review/stopB; V=$P/scripts/tv.sh
E=(); S=(); for f in 0 6 11 14 15 16 17 18 20 24 30 36; do E+=(Attack:$f:0:0:0,0,0:1); S+=(Attack:$f:-90:4:0,-.25,1.0:2.7); done
R=(); for f in 0 1 2 3 4 5 6 7 8; do R+=(Sprint:$f:-90:2:0,0,.88:1.95); done
D=(); for f in 4 8 12 16 19 22 25 27 29 34; do D+=(Death:$f:-35:14:-.1,.2,.6:2.0); done
grid() { convert "$1" -crop $2x$2 +repage miff:- | montage - -tile $3x -geometry +2+2 "$1"; }      # one long row -> rows of $3 pictures
EYE=1 $V 480 $B/9_attack_victims_eyes.png b "${E[@]}" & $V 480 $B/10_attack_sword_side.png b "${S[@]}" & wait
[[ -n ${ONLY_ATTACK:-} ]] || { $V 620 $B/11_corpse.png abc Dead:0:0:88:0,.2,.1:2.2 Dead:0:-20:35:0,.2,.1:2.1 Dead:0:60:28:0,.2,.1:2.1 & $V 480 $B/12_death.png b "${D[@]}" & wait; $V 480 $B/13_sprint.png b "${R[@]}"; }
grid $B/9_attack_victims_eyes.png 480 4; grid $B/10_attack_sword_side.png 480 4; [[ -n ${ONLY_ATTACK:-} ]] || { grid $B/12_death.png 480 5; grid $B/13_sprint.png 480 5; }
