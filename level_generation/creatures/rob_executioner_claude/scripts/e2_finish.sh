#!/usr/bin/env bash
# Executioner e1 after scythe_ex.sh: viewer e1 (scythe baked into the viewer copy) -> gates -> viewer check -> shots
# of the three tiers -> grip close-ups -> sheets beside Maestro -> the scythe's LOD sheet. Log: work/e2_finish.txt (copy of e1_finish.sh for the head round, revision e2)
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
L=$here/work/e2_finish.txt; : > "$L"
bash "$here/scripts/viewer_ex.sh" e2 >> "$L" 2>&1; echo "viewer exit $?" >> "$L"
bash "$here/scripts/gates_ex.sh" >> "$L" 2>&1; echo "gates exit $?" >> "$L"
python3 /home/pjasicek/github/OpenYAMM/tools/run_creature_review.py --project "$here" --token "$(cat "$here/work/token")" check >> "$L" 2>&1
echo "check exit $?" >> "$L"
bash "$here/scripts/all_shots_ex.sh" >> "$L" 2>&1
bash "$here/scripts/hand_shots_ex.sh" e2_grip 0.45 Standing:0:stand:R Walking:0.3:walk:R AttackMelee:0.25:windup:R \
  AttackMelee:0.4:sweep:R >> "$L" 2>&1
bash "$here/scripts/maestro_sheets_ex.sh" >> "$L" 2>&1
"$G" "$here/scripts/scythe_lods_look.py" "$here/export/rob_executioner_scythe.glb" "$here/review/scythe_lods.png" >> "$L" 2>&1
echo E2_END >> "$L"
