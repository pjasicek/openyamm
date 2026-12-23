#!/usr/bin/env bash
# retry.sh <run> <view...>: shoot.sh, each view up to four times: on a loaded machine the game loses its text input and a console tour stops
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m312_opus; n=$1; shift
for v in "$@"; do for k in 1 2 3 4; do bash $D/scripts/shoot.sh $n $v > $D/work/logs/shoot_${n}_$v.log 2>&1; if grep -q "^exit 0" $D/work/logs/shoot_${n}_$v.log; then break; fi; sleep 5; done; echo "$n $v try $k: $(grep '^exit' $D/work/logs/shoot_${n}_$v.log | cut -c1-30)"; done
