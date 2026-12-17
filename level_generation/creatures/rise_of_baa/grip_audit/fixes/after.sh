#!/usr/bin/env bash
# Grip fixes: gates and before/after sheets of one fix candidate (a fix_list.tsv row <tag>_after against the audit
# row <audit tag>). Gate (grip_audit_gate.py via run_one.sh) + held-frame verdict, prop in body/floor and the
# project's arm and hand gate on before and after, viewer and close-up sheet, before/after sheet.
# Usage: after.sh <audit tag> <fix tag> <project dir> <socket> <hand joint> <arm_hand sides...>
#   e.g. after.sh gorgon gorgon_after rob_gorgon_claude Bow Hand_L L=_L R=_R
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
A=$repo/level_generation/creatures/rise_of_baa/grip_audit
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4
atag=$1; ftag=$2; proj=$repo/level_generation/creatures/$3; sock=$4; hand=$5; shift 5
sides=()
for s in "$@"; do sides+=(--side "$s"); done
before=$(awk -F'\t' -v t="$atag" '$1 == t {print $6}' "$A/audit_list.tsv")
bprop=$(awk -F"\t" -v t="$atag" '$1 == t {print $7}' "$A/audit_list.tsv")
after=$(awk -F'\t' -v t="$ftag" '$1 == t {print $6}' "$A/fixes/fix_list.tsv")
prop=$(awk -F'\t' -v t="$ftag" '$1 == t {print $7}' "$A/fixes/fix_list.tsv")
out=$A/fixes/$ftag
mkdir -p "$out"
bash "$A/work/run_one.sh" "$ftag"
python3 "$A/fixes/fix_verdict.py" "$A/runs/$atag.json" "$A/runs/$ftag.json"
"$G" "$S/prop_body_rob.py" "$repo/$before" "$repo/$bprop" "$out/prop_body_before.json" --socket "$sock" --hand "$hand" \
    > "$out/prop_body_before.log" 2>&1 &
"$G" "$S/prop_body_rob.py" "$repo/$after" "$repo/$prop" "$out/prop_body_after.json" --socket "$sock" --hand "$hand" \
    > "$out/prop_body_after.log" 2>&1 &
AH=$proj/scripts/arm_hand_gate.py  # the project's own, else L7's (the same gate, rig tokens by --side)
[ -f "$AH" ] || AH=$repo/level_generation/creatures/rob_crusader_claude/scripts/arm_hand_gate.py
python3 "$AH" "$repo/$before" "$out/arm_hand_before.json" "${sides[@]}" > "$out/arm_hand_before.log" 2>&1 &
python3 "$AH" "$repo/$after" "$out/arm_hand_after.json" "${sides[@]}" > "$out/arm_hand_after.log" 2>&1 &
"$G" "$S/grip_audit_viewer.py" "$ftag" | tail -1
"$repo/tools/heavy.sh" 6 "$G" "$S/grip_audit_shots.py" "$ftag" 2>&1 | tail -1
wait
cp "$A/${atag}_sheet.png" "$A/fixes/${atag}_before_sheet.png"
python3 "$S/grip_before_after.py" "$A/fixes/${atag}_before_sheet.png" "$A/fixes/${ftag}_sheet.png" \
    "$A/fixes/${atag}_before_after.png" 2>&1 | tail -1
echo "== prop in body / floor (before, after)"
tail -n 3 "$out/prop_body_before.log"; tail -n 3 "$out/prop_body_after.log"
echo "== arm and hand gate (before, after)"
tail -n 4 "$out/arm_hand_before.log" 2>/dev/null; tail -n 4 "$out/arm_hand_after.log" 2>/dev/null
