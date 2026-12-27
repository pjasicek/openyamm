#!/usr/bin/env bash
# stop_b_films.sh: slow films of one body in the game (candidate mounted) and their sheets review/stopb/film_*.png: its attack from the player's eye (looking level, looking 18 degrees down), killed in the thrust, Attack cut by Hit, ordinary hits
set -uo pipefail; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m410_opus; V=$P/../claude_shared/gltf_venv/bin/python
r() { n=$1; shift; python3 -B $P/scripts/ingame.py $P $n --world mm7 --cand --slow .12 "$@" 2>&1 | grep "^exit" || echo "FAILED $n"; }
r b_level --ids 406 --eye 240 & r b_eye --ids 406 --eye 240 --pitch -18 & wait
r b_kill --ids 406 --eye 240 --pitch -18 --kill 28 & r b_cut --ids 406 --cut 19 --pitch -18 & r b_hits --ids 408 --eye 240 --hits 6 --pitch -18 & wait
s() { $V $P/scripts/film_sheet.py "$@"; }
s b_eye 13 53 2 5 review/stopb/film_attack.png 300,100,1300,900 .5; s b_level 24 36 1 4 review/stopb/film_attack_level.png 0,0,1600,900 .4
s b_kill 25 43 1 6 review/stopb/film_killed_in_attack.png 300,100,1300,900 .42; s b_cut 13 31 1 6 review/stopb/film_attack_cut_by_hit.png 300,100,1300,900 .42; s b_hits 1 91 3 6 review/stopb/film_ordinary_hits.png 300,100,1300,900 .42
