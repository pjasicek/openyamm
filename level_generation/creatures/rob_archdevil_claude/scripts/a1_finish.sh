#!/usr/bin/env bash
# a1 finish: far LOD ladder -> numeric gates -> viewer check
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_archdevil_claude
bash "$here/scripts/lods_ladder_ad.sh" > "$here/work/a1_ladder.txt" 2>&1; echo "ladder exit $?" >> "$here/work/a1_ladder.txt"
bash "$here/scripts/viewer.sh" a1 >> "$here/work/a1_ladder.txt" 2>&1
bash "$here/scripts/gates_py.sh" > "$here/work/a1_gates.txt" 2>&1; echo "gates exit $?" >> "$here/work/a1_gates.txt"
echo A1_END >> "$here/work/a1_gates.txt"
