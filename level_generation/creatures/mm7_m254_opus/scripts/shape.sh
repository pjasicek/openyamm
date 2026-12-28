#!/usr/bin/env bash
# shape.sh: the whole shape, step by step (about two minutes): base body -> limbs, hands/feet/face, trunk -> gear -> game mesh
set -e; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m254_opus; R=$P/scripts/run.sh
$R base.py > $P/work/logs/base.log; $R limbs.py > $P/work/logs/limbs.log & a=$!; $R ends.py > $P/work/logs/ends.log & b=$!; $R torso.py > $P/work/logs/torso.log & c=$!; wait $a; wait $b; wait $c
$R gear.py > $P/work/logs/gear.log; tail -n 3 $P/work/logs/gear.log
