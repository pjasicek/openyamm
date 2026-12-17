#!/usr/bin/env bash
# Lane F1, devil: the project's python gates that a fist change can move (gates_py.sh's arm and hand, whip grip,
# grip sheet, graft seam, winding) on a candidate, written to <out dir> (the project's review/gates untouched).
# Usage: devil_gates.sh <glb> <grip json> <out dir>
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
P=$repo/level_generation/creatures/rob_devil_claude
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
E=$1; J=$2; O=$3
mkdir -p "$O/sheet"
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4
NOCLOTH=1 "$G" "$P/scripts/arm_hand_gate.py" "$E" "$O/arm_hand.json" --side L=' L ' --side R=' R ' --outer-only --exact \
    2>&1 | grep -v Unexpected > "$O/arm_hand.txt"
"$G" "$P/scripts/grip_gate_dv.py" "$E" "$J" "$O/grip.txt" > /dev/null 2>&1
"$G" "$P/scripts/grip_sheet.py" "$E" "$O/sheet/sheet" --hand "Bip01 R Hand" --prop Whip_Grip \
    --fingers "Bip01 R Thumb,Bip01 R Index,Bip01 R Middle,Bip01 R Ring,Bip01 R Pinky" 2>&1 | grep -v Unexpected \
    > "$O/grip_sheet.txt"
"$G" "$repo/level_generation/creatures/rise_of_baa/scripts/graft_seam_gate.py" "$E" --json "$O/graft_seam.json" 2>&1 \
    | grep -v Unexpected > "$O/graft_seam.txt"
"$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$E" 2>&1 | tail -2 > "$O/winding.txt"
echo "== $E"; grep -E "^R|R:|right" "$O/arm_hand.txt" | head -20 | cut -c1-200; tail -3 "$O/grip.txt" | cut -c1-250
tail -2 "$O/grip_sheet.txt" | cut -c1-250; tail -1 "$O/graft_seam.txt" | cut -c1-200; cat "$O/winding.txt"
