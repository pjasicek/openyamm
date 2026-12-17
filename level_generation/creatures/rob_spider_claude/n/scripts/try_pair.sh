#!/usr/bin/env bash
# One A-model try and one widow try in sequence (the project write lock allows one Blender step at a time).
# Usage: try_pair.sh <a tag> <w tag> "<env for A>" "<env for W>"
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/n
env $3 bash $n/scripts/gait_try.sh "$1" > $n/work/gait_$1.txt 2>&1; echo DONE >> $n/work/gait_$1.txt
env $4 bash $n/scripts/gait_try.sh "$2" > $n/work/gait_$2.txt 2>&1; echo DONE >> $n/work/gait_$2.txt
