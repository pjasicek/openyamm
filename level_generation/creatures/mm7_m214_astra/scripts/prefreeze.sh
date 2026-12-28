#!/bin/bash
set -eu
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$P/scripts
W=$P/work
A=$P/review/stop_a
B=$P/review/stop_b
F=$P/ready
export TMPDIR=$W/tmp PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONUNBUFFERED=1
py() { "$C/claude_shared/gltf_venv/bin/python" -B "$S/$@"; }
bl() { /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$S/$@"; }
python=$C/claude_shared/gltf_venv/bin/python
if [[ -z "${LANE_E:-}" ]];then exec bash "$C/opus_wave/lane_e.sh" server 4 bash "$S/prefreeze.sh";fi
py rig.py
py shoulder.py > $A/weight_solve.txt
py clay.py
# Keep the processes in the lane's single memory scope. The scope ends together on timeout.
(
/snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$P/scripts/"touch.py -- Standing Walk2 Jog Hit Attack Fidget Death Dead Walking Running > $P/review/stop_a/touch.txt
/snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$P/scripts/"see_through.py -- $P/review/stop_a/mm7_m214_astra.glb LOD0 > $P/review/stop_a/see_through.txt
) &
bvh=$!
(
"$python" -B "$P/scripts/"arm_check.py > $P/review/stop_a/arm_in_body.txt
"$python" -B "$P/scripts/"check_glb.py $P/review/stop_a/mm7_m214_astra.glb > $P/review/stop_a/check_glb.txt
"$python" -B "$P/scripts/"gait_gate.py $P/review/stop_a/mm7_m214_astra.glb > $P/review/stop_a/gait_gate.txt
"$python" -B "$P/scripts/"post_gait.py --world mm7 --model mm7_m214.glb --candidate $P/review/stop_a/mm7_m214_astra.glb --set stride_length=1.537 --set run_stride_length=2.341 > $P/review/stop_a/post_gait.txt
"$python" -B "$P/scripts/"scan.py $P/review/stop_a/mm7_m214_astra.glb > $P/review/stop_a/scan.txt
"$python" -B "$P/scripts/"arm_spin.py > $P/review/stop_a/arm_spin.txt
"$python" -B "$P/scripts/"energy.py > $P/review/stop_a/energy.txt
"$python" -B "$P/scripts/"cloth_motion.py > $P/review/stop_a/cloth_motion.txt
"$python" -B "$P/scripts/"attack_energy.py mm7_m214_astra mm7_m214_astra.glb embedded R 1.10 Attack Socket_Arrow_Release > $P/review/stop_a/attack_energy.txt
) &
metrics=$!
"$python" -B "$P/scripts/stretch.py" > "$P/review/stop_a/shoulder.txt"
"$python" -B "$P/scripts/"review.py Standing Attack > $P/review/stop_a/triangles.txt
"$python" -B "$P/scripts/"measures.py > $P/review/stop_a/measures.txt
/snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$P/scripts/"look_check.py -- $P/review/stop_a/mm7_m214_astra.glb $P/review/stop_a/look.png --turns='-30,-15;-30,15;30,-15;30,15' --size 340 --cols 4 > $P/review/stop_a/look.txt
wait "$bvh"
wait "$metrics"
"$python" -B "$P/scripts/summary.py" > "$P/review/stop_a/summary.txt"
py compare.py
sort -k4nr "$A/shoulder.txt" | head
cat "$A/see_through.txt"
if grep -E '^(trim-|q-leg|q-upper|turn|arm|upper|bow-)' "$A/touch.txt";then exit 2;fi
