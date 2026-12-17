#!/usr/bin/env bash
# Lane B3 (T2R builds): release a family's lease and claim it again (owner rob_t2r_B3) with a new total credit limit;
# the limit counts every job in creature_3d_progress.json, earlier lanes' included (the zombie's tier C used 30).
# Writes the new token to <project>/work/lease_t2r.txt. Run only when nothing of this family is running.
# Usage: b3_reclaim.sh <family> <total budget>
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
f=$1; budget=$2
p=$C/rob_${f}_claude
tok=$(python3 -c "import json; print(json.load(open('$p/work/lease_t2r.txt'))['token'])")
python3 "$R/tools/creature_workspace.py" release --project "$p" --token "$tok" || exit 1
out=$(python3 "$R/tools/creature_workspace.py" claim --project "$p" --identity "engine:rob_$f" \
    --owner rob_t2r_B3 --budget "$budget" 2>&1)
rc=$?
echo "== $f rc=$rc"
echo "$out" | tail -3
[[ $rc -eq 0 ]] && echo "$out" > "$p/work/lease_t2r.txt"
exit $rc
