#!/usr/bin/env bash
# validate.sh <before|after>: the game's own check of every actor model binding -> work/logs/validate_$1.txt
P=$(realpath "$(dirname "$0")/.."); builtin cd "$P/../../.."; $P/../opus_wave/heavy3.sh 6 ./build/game/openyamm --headless-validate-actor-models --all-worlds > $P/work/logs/validate_$1.txt 2>&1; echo "exit $?"; grep -i "m428\|Pesant Female" $P/work/logs/validate_$1.txt | head -20; tail -8 $P/work/logs/validate_$1.txt | cut -c1-300
