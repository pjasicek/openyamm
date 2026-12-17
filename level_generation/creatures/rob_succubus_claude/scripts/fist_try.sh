#!/usr/bin/env bash
# fist_try.sh <project dir> <pre-fist glb (Bip01 names)> <prop ref glb> <socket> <name> <fist_solve_rob args...>
# One fist solve on a build's pre-fist GLB (names mirrored so the wand/staff hand, MM9's raw Bip01 L, is the right
# hand that fist_solve_rob.py and grip_audit_gate.py --side R expect), then the validated grip gate on Standing and
# AttackMelee (the fist is one constant pose). Review probe, not a build step.
set -euo pipefail
P=$1; IN=$2; PROP=$3; SOCK=$4; name=$5; shift 5
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures
G=$R/claude_shared/gltf_venv/bin/python; S=$R/rob_succubus_claude/scripts; O=$P/work/probe
"$G" $S/mirror_names.py "$IN" $O/fistin_$name.glb > /dev/null
"$G" $R/rise_of_baa/scripts/fist_solve_rob.py $O/fistin_$name.glb "$PROP" $O/fistmir_$name.glb --socket $SOCK --side R "$@" 2>&1 \
  | grep -E "RIG|PLACE|skin clearance|wrap|WROTE|Error|error" | cut -c1-260 || true
"$G" $R/rise_of_baa/scripts/grip_audit_gate.py $O/fistmir_$name.glb --side R --prop "$PROP" --node $SOCK \
  --clips ${CLIPS:-Standing,AttackMelee} 2>&1 | grep -E "^(Standing|AttackMelee|Walking|AttackRanged|GRIPAUDIT)" | cut -c1-250 || true
