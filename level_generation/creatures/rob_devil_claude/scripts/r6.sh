#!/usr/bin/env bash
# r6: the whip in a closed fist. Runtime build from the r5 textured export (SKIP_EXPORT), viewer, shots, gates
# (with grip_gate_dv.py), run_gates, viewer check, hand close-ups. Logs: work/r6_build.txt, work/r6.txt
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_devil_claude
SKIP_EXPORT=1 bash "$here/scripts/build_runtime_dv.sh" > "$here/work/r6_build.txt" 2>&1
echo "build exit $?" >> "$here/work/r6_build.txt"
bash "$here/scripts/final_r6.sh"
bash "$here/scripts/hand_closeups.sh" dv_a >> "$here/work/r6.txt" 2>&1
echo R6_END >> "$here/work/r6.txt"
