#!/usr/bin/env bash
# parts.sh [tunic|folds]: all modelling steps after body.py, each independent one beside the others; "tunic" hangs the cloth again first, "folds" lays its folds again
D=$(dirname "$(realpath "$0")"); T=(); [[ ${1:-} == tunic ]] && T=("tunic.py" "py:folds.py"); [[ ${1:-} == folds ]] && T=("py:folds.py")
TAIL=${TAIL:-6} bash "$D/bl.sh" "${T[@]}" "head.py" "armour.py" -- "limbs.py" && TAIL=24 bash "$D/bl.sh" "low.py"
