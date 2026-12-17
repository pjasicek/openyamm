#!/usr/bin/env bash
# r6b from the gutter fill on (the textures are composed): fill -> build -> final -> close-ups
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_devil_claude
bash "$here/scripts/fill_dv.sh" >> "$here/work/r6b_tex.txt" 2>&1
bash "$here/scripts/build_runtime_dv.sh" > "$here/work/r6_build.txt" 2>&1
rc=$?; echo "build exit $rc" >> "$here/work/r6_build.txt"; [[ $rc -eq 0 ]] || exit 1
bash "$here/scripts/final_r6.sh"
bash "$here/scripts/hand_closeups.sh" dv_a >> "$here/work/r6.txt" 2>&1
echo R6_END >> "$here/work/r6.txt"
