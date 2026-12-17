#!/usr/bin/env bash
# Archdevil a2c: a2's export with the arms cleared again over Death + Dead (arm_clear_ad.py with the tabard and the
# other hand counted as body, every Dead frame sampled: the gate found fingers in the other hand and one Dead frame in
# the tabard) -> winding -> viewer a2c -> gates -> viewer check -> shots -> hand close-ups. Log: work/a2c.txt
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_archdevil_claude
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
L=$here/work/a2c.txt; : > "$L"
"$G" /home/pjasicek/github/OpenYAMM/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$here/export/rob_archdevil.glb" 2>&1 | tail -1 >> "$L"
bash "$here/scripts/viewer.sh" a2c >> "$L" 2>&1
bash "$here/scripts/gates_py.sh" >> "$L" 2>&1; echo "gates exit $?" >> "$L"
python3 /home/pjasicek/github/OpenYAMM/tools/run_creature_review.py --project "$here" --token "$(cat "$here/work/token")" check >> "$L" 2>&1
echo "check exit $?" >> "$L"
bash "$here/scripts/all_shots.sh" >> "$L" 2>&1
bash "$here/scripts/hand_shots.sh" a2c_death 1.0 Death:1.75:L_175:L Death:2.2:R_220:R Dead:0.125:L_dead:L \
  Dead:0.125:R_dead:R >> "$L" 2>&1
bash "$here/scripts/maestro_sheets.sh" >> "$L" 2>&1
echo A2C_END >> "$L"
