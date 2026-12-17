#!/usr/bin/env bash
# Lane B3 (T2R): release every B3 lease (stop for the release, 2026-12-12, handoff_20261212/STOP_RULES.md).
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
for f in drake dragon skeleton earth_elemental zombie; do
    p=$C/rob_${f}_claude
    tok=$(python3 -c "import json; print(json.load(open('$p/work/lease_t2r.txt'))['token'])")
    python3 "$R/tools/creature_workspace.py" release --project "$p" --token "$tok" > /dev/null 2>&1
    echo "$f release rc $?"
done
