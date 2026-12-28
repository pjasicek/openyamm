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
if [[ -z "${LANE_E:-}" ]];then exec bash "$C/opus_wave/lane_e.sh" server 4 bash "$S/finalchecks.sh" "$@";fi
export ASTRA_FINAL=1
exec > "$B/gates.txt" 2>&1
trap 'echo "gate launcher received TERM"; exit 143' TERM
trap 'echo "exit $? at $(date -u +%T)"' EXIT
date -u
sha256sum --check "$F/sha256.txt"
sha256sum "$F/mm7_m214.glb"
# Keep the processes in the lane's single memory scope. The scope ends together on timeout.
(
/snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$P/scripts/"touch.py -- Standing Walk2 Jog Hit Attack Fidget Death Dead Walking Running > $B/touch.txt
/snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$P/scripts/"see_through.py -- $F/mm7_m214.glb > "$W/tmp/through.txt"
mv "$W/tmp/through.txt" "$B/see_through.txt"
echo "contacts and holes done $(date -u +%T)"
) &
bvh=$!
(
"$python" -B "$P/scripts/"arm_check.py > $B/arm_in_body.txt
"$python" -B "$P/scripts/"check_glb.py $F/mm7_m214.glb > $B/check_glb.txt
"$python" -B "$P/scripts/"gait_gate.py $F/mm7_m214.glb > $B/gait_gate.txt
"$python" -B "$P/scripts/"post_gait.py --world mm7 --model mm7_m214.glb --candidate $F/mm7_m214.glb --set stride_length=1.537 --set run_stride_length=2.341 > $B/post_gait.txt
"$python" -B "$P/scripts/"scan.py $F/mm7_m214.glb > $B/scan.txt
"$python" -B "$P/scripts/"arm_spin.py > $B/arm_spin.txt
"$python" -B "$P/scripts/"energy.py > $B/energy.txt
"$python" -B "$P/scripts/"cloth_motion.py > $B/cloth_motion.txt
"$python" -B "$P/scripts/"attack_energy.py mm7_m214_astra mm7_m214.glb embedded R 1.10 Attack Socket_Arrow_Release > $B/attack_energy.txt
echo "motion and binding checks done $(date -u +%T)"
) &
metrics=$!
py contour.py > "$B/contour.txt"
py tiers.py
py lodproof.py > "$B/switches.txt"
py far_motion.py
py audit.py > "$B/audit.txt"
"$python" -B "$P/scripts/stretch.py" > "$B/shoulder.txt"
"$python" -B "$P/scripts/"review.py Standing Attack Walk2 Walking Jog Running Hit Fidget Death Dead > $B/triangles.txt
"$python" -B "$P/scripts/"measures.py > $B/measures.txt
/snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$P/scripts/"look_check.py -- $F/mm7_m214.glb $B/look.png --turns='-30,-15;-30,15;30,-15;30,15' --size 340 --cols 4 > $B/look.txt
echo "pictures and buffer checks done $(date -u +%T)"
wait "$bvh"
wait "$metrics"
"$python" -B "$P/scripts/summary.py" > "$B/summary.txt"
cat "$B/see_through.txt"
test "$(grep -c 'holes 0$' "$B/see_through.txt")" -eq 4
sha256sum --check "$F/sha256.txt"
