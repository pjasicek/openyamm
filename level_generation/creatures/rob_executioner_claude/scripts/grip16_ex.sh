#!/usr/bin/env bash
# The shared 16-panel grip close-up sheet (rise_of_baa grip audit, row "executioner"): gate json -> grip viewer ->
# close-ups (rest, attack middle, walk, Death before the let-go; front, back, distal, radial) from the final export.
# Out: rise_of_baa/grip_audit/executioner_sheet.png. Log: work/grip16.txt
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM
E=$R/level_generation/creatures/rob_executioner_claude
S=$R/level_generation/creatures/rise_of_baa/scripts
A=$R/level_generation/creatures/rise_of_baa/grip_audit
G=$R/level_generation/creatures/claude_shared/gltf_venv/bin/python
L=$E/work/grip16.txt; : > "$L"
CL=Standing,Walking,Running,Fidget,Fidget2,Taunt,Block,AttackMelee,AttackMelee2,AttackRanged,DodgeLeft,DodgeRight,Hit,Hit2,Backpedal,BackpedalRun,Death
"$G" $S/grip_audit_gate.py $E/export/rob_executioner.glb --side R --prop $E/export/rob_executioner_scythe.glb \
  --node Scythe --clips $CL --json $A/runs/executioner.json > $A/runs/executioner.txt 2>&1
echo "gate exit $?" >> "$L"; grep GRIPAUDIT $A/runs/executioner.txt >> "$L"
"$G" $S/grip_audit_viewer.py executioner >> "$L" 2>&1; echo "viewer exit $?" >> "$L"
"$G" $S/grip_audit_shots.py executioner --at Walking:0.3 --at Death:0.06 >> "$L" 2>&1; echo "shots exit $?" >> "$L"
