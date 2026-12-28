#!/bin/bash
# export, gates, films of every clip, donors beside the chosen shot
p=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra; o=$p/review/claude/films
bash "$p/scripts/claude/measure.sh" "$@"
for c in Attack Standing Walking Walk2 Running Sprint Hit Fidget Death; do python3 "$p/scripts/claude/shotfilm.py" $c "$o" 400; done
python3 "$p/scripts/claude/donorfilm.py" "$o/donors.mp4"
python3 "$p/scripts/claude/limbs.py" "$p/work/tmp"
