#!/usr/bin/env bash
# validate.sh: the game's own check of every actor model binding -> work/logs/validate.txt
P=$(realpath "$(dirname "$0")/.."); builtin cd "$P/../../.."; $P/../opus_wave/heavy3.sh 6 ./build/game/openyamm --headless-validate-actor-models --all-worlds > $P/work/logs/validate.txt 2>&1; echo "exit $?"; grep -i "m424\|Dark Elf Pesant" $P/work/logs/validate.txt | head -20 | cut -c1-250; tail -6 $P/work/logs/validate.txt | cut -c1-300
