#!/usr/bin/env bash
# r6b: r6 plus the body AO re-baked with the whip in the fist (the old handle's shadow lay across the back of the
# hand, graded into the colour): AO -> compose raw + final -> gutter fill -> full runtime build (with export) ->
# viewer, shots, gates, run_gates, check -> hand close-ups. r5 textures kept in work/textures_r5/. Logs: work/r6b_*.txt
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_devil_claude
L=$here/work/r6b_tex.txt; : > "$L"
GRIP=$here/work/grip_v2.json CUT=300 bash "$here/scripts/B.sh" bake_ao_dv.py "$here/work/uv_v1.blend" "$here/textures/dv_ao_r6.png" - >> "$L" 2>&1
[[ -s $here/textures/dv_ao_r6.png ]] || { echo "AO FAILED" >> "$L"; exit 1; }
cp "$here/textures/dv_ao_r6.png" "$here/textures/dv_ao.png"
bash "$here/scripts/tex.sh" compose_dv.py --stage raw >> "$L" 2>&1
bash "$here/scripts/tex.sh" compose_dv.py --stage final >> "$L" 2>&1
bash "$here/scripts/tex.sh" compose_head_dv.py --stage final >> "$L" 2>&1   # appends the head material to dv_ramps.json
bash "$here/scripts/fill_dv.sh" >> "$L" 2>&1
echo TEX_DONE >> "$L"

bash "$here/scripts/build_runtime_dv.sh" > "$here/work/r6_build.txt" 2>&1
rc=$?; echo "build exit $rc" >> "$here/work/r6_build.txt"; [[ $rc -eq 0 ]] || exit 1
bash "$here/scripts/final_r6.sh"
bash "$here/scripts/hand_closeups.sh" dv_a >> "$here/work/r6.txt" 2>&1
echo R6_END >> "$here/work/r6.txt"
