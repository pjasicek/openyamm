#!/usr/bin/env bash
# Archdevil a2 (coordinator's three fixes on a1): full runtime build from the export (claw leftovers removed, tabard
# damped, hands cleared over Death + Dead, LOD1 chart-safe) with the far LOD ladder -> viewer a2 -> numeric gates ->
# viewer check -> shots and sheets -> hand close-ups of the fall. Logs: work/a2_build.txt, work/a2.txt.
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_archdevil_claude
# a2b: the a2 build stopped at the ladder (LOD1 outline 6.4 % with the skin term); rerun from lod1_seamlock
FROM_SEAMLOCK=1 bash "$here/scripts/build_runtime_ad.sh" > "$here/work/a2b_build.txt" 2>&1
rc=$?; echo "build exit $rc" >> "$here/work/a2b_build.txt"; [[ $rc -eq 0 ]] || exit 1
L=$here/work/a2.txt; : > "$L"
bash "$here/scripts/viewer.sh" a2 >> "$L" 2>&1
bash "$here/scripts/gates_py.sh" >> "$L" 2>&1; echo "gates exit $?" >> "$L"
python3 /home/pjasicek/github/OpenYAMM/tools/run_creature_review.py --project "$here" --token "$(cat "$here/work/token")" check >> "$L" 2>&1
echo "check exit $?" >> "$L"
bash "$here/scripts/all_shots.sh" >> "$L" 2>&1
bash "$here/scripts/hand_shots.sh" a2_death 1.0 Death:1.2083:L_121:L Death:1.875:R_188:R Dead:0.1042:L_dead:L \
  Dead:0.1042:R_dead:R >> "$L" 2>&1
echo A2_END >> "$L"
