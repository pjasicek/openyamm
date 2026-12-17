#!/usr/bin/env bash
# Lane L6: one side (before or after) of a family's grip audit sheet: the gate's json on the family's current export,
# the audit viewer of its audit_list.tsv row (built into the project's review/gates/grip/audit_<when>/), and the sheet
# review/gates/grip/<when>_<prop>_audit.png in the audit's style with the given moments.
# Usage: l6_audit_before_after.sh <tag> <family> <when: before|after> <prop label> <side> <prop glb> <node> <moments>
#        [views]
set -euo pipefail
tag=$1; fam=$2; when=$3; plabel=$4; side=$5; prop=$6; node=$7; moments=$8; views=${9:-front,side,below}
repo=/home/pjasicek/github/OpenYAMM
C=$repo/level_generation/creatures
S=$C/rise_of_baa/scripts
P=$C/rob_${fam}_claude
G=$C/claude_shared/gltf_venv/bin/python
D=$P/review/gates/grip/audit_$when
mkdir -p "$D"
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 "$G" "$S/grip_audit_gate.py" "$P/export/rob_${fam}.glb" --side "$side" \
    --prop "$prop" --node "$node" --json "$D/gate.json" > "$D/gate.txt" 2>&1 || true
tail -1 "$D/gate.txt"
python3 "$S/grip_audit_viewer.py" "$tag" "$D/viewer" | tail -1
python3 "$S/l6_audit_sheet.py" "$D/viewer" "$tag" "$D/gate.json" "$P/review/gates/grip/${when}_${plabel}_audit.png" \
    --moments "$moments" --views "$views" --title "$when: rob_$fam $plabel ($side hand), grip_audit_gate $(tail -1 "$D/gate.txt" | cut -c1-90)"
