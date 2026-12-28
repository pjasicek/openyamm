#!/bin/bash
# au.sh <out name> <views> <first-last-step> <cell> <size> <keys...>: builds the attack from each key and lays the strips under each other
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_7m452_astra; K=$P/scripts/claude; PY=$C/claude_shared/gltf_venv/bin/python; o=$1; v=$2; f=$3; c=$4; z=$5; shift 5; L=()
for k in "$@"; do if [ "$k" = old ]; then L+=("$P/work/claude/clips0.npz"); else $PY $K/attack.py $k 2>&1 | tail -4; L+=("$P/work/claude/try_$k.npz"); fi; done
$PY $K/strip.py $P/work/tmp/$o.png $P/work/claude/rig.npz $P/work/claude/bill.npz $v $f $c $z "${L[@]}" --path 2>&1 | tail -3
