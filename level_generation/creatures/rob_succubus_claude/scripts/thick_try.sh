#!/usr/bin/env bash
# thick_try.sh <project dir> <pre-fist glb> <joint> <name> <k> [<fist_solve args...>]: grip_thicken -> prop_ref -> fist_try
set -euo pipefail
P=$1; IN=$2; J=$3; name=$4; k=$5; shift 5
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures
G=$R/claude_shared/gltf_venv/bin/python; S=$R/rob_succubus_claude/scripts; O=$P/work/probe
"$G" $S/grip_thicken.py "$IN" $O/thick_$name.glb --joint $J --k $k ${THICK_ARGS:-}
"$G" $S/prop_ref.py $O/thick_$name.glb $J $O/propref_$name.glb | tail -1
bash $S/fist_try.sh $P $O/thick_$name.glb $O/propref_$name.glb $J $name "$@" | grep -v "^RIG"
