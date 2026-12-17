#!/usr/bin/env bash
# Lane F1: the soldier's left support fist round a virtual 1.6 cm shaft (solve.sh's settings plus extras).
# Usage: fist_soldier_L.sh <tag> [fist_solve_rob.py args]
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
W=$repo/level_generation/creatures/rob_soldier_claude/work/f1
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4
tag=$1; shift
"$G" "$S/fist_solve_rob.py" "$W/thrust_v2arm.glb" "$repo/assets_source/engine/models/rob_soldier_spear.glb" \
    "$W/fist_L_$tag.glb" --side L --socket Xbase --virtual --place --centre --radius ${FR:-0.016} --grip -0.045,0.045 \
    --wrap --pack --thumb-min-flex 15 "$@" > "$W/fist_L_$tag.log" 2>&1
echo "fist $tag exit $?"; grep -E "^finger|^thumb|skin clearance" "$W/fist_L_$tag.log" | cut -c1-200
