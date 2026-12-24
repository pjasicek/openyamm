#!/usr/bin/env bash
# installed_game.sh: the installed files in the game beside the model before the install (from work/before_install) -> review/ingame/in_*, sheets by installed_sheets.py
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_opus; export TMPDIR=$P/work/tmp
run() { python3 -B $P/scripts/ingame.py $P "$1" --world mm7 --ids 250,251,252 "${@:2}" 2>&1 | grep "exit" || echo "FAILED $1"; grep -h -i "load failed\|refused\|not found" "$P/review/ingame/$1/game.log" | head -3; }
run in_new --face 95 & run in_old --old --face 95 & run in_fight --fight & wait
run in_oldfight --old --fight & run in_corpse --corpse & run in_oldcorpse --old --corpse & wait
