#!/usr/bin/env bash
# Grip fixes: fist_solve_rob.py on an installed body (its audit_list.tsv row gives body, prop, side and socket) into
# <project>/work/grip/fist_<version>.glb, then grip_audit_gate.py and the table's held-frame verdict.
# Usage: [PROP=<repo-relative prop glb>] solve_fix.sh <family> <version> <audit tag> [solver args...]   (--radius, --grip)
#   e.g. solve_fix.sh wraith v1 wraith --fingers 0 --radius 0.012 --grip -0.07,0.0 --keep-motion
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
A=$repo/level_generation/creatures/rise_of_baa/grip_audit
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4
fam=$1; v=$2; tag=$3; shift 3
W=$repo/level_generation/creatures/rob_${fam}_claude/work/grip
mkdir -p "$W"
line=$(awk -F'\t' -v t="$tag" '$1 == t' "$A/audit_list.tsv")
side=$(echo "$line" | cut -f5); body=$(echo "$line" | cut -f6); prop=$(echo "$line" | cut -f7)
node=$(echo "$line" | cut -f8)
prop=${PROP:-$prop}  # PROP=<repo-relative glb>: solve round another prop (a thinned copy)
"$G" "$S/fist_solve_rob.py" "$repo/$body" "$repo/$prop" "$W/fist_$v.glb" --side "$side" --socket "$node" "$@" \
    > "$W/fist_$v.log" 2>&1
echo "solve exit $?"
grep -E "^RIG|^PLACE|^MCP|^finger|^thumb|skin clearance|WROTE|Error|error|exit" "$W/fist_$v.log" | cut -c1-260
"$G" "$S/grip_audit_gate.py" "$W/fist_$v.glb" --side "$side" --prop "$repo/$prop" --node "$node" \
    --json "$W/gate_$v.json" > "$W/gate_$v.txt" 2>&1
echo "gate exit $?"
grep -v "^PROP\|^SIGN\|^HAND\|^PALM" "$W/gate_$v.txt" | cut -c1-250
python3 "$A/fixes/fix_verdict.py" "$W/gate_$v.json"
