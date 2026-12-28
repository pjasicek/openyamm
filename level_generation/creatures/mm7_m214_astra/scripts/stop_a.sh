#!/usr/bin/env bash
set -eu
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
export TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
mkdir -p "$P/work/film" "$TMPDIR"
if [ "${1-}" != inside ]; then
    exec bash "$C/opus_wave/lane_e.sh" server 4 bash "$P/scripts/stop_a.sh" inside
fi
python="$C/claude_shared/gltf_venv/bin/python"
/snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$P/scripts/"sculpt.py
"$python" -B "$P/scripts/"bow.py
"$python" -B "$P/scripts/"rig.py
"$python" -B "$P/scripts/"audition.py
"$python" -B "$P/scripts/"clips.py > $P/work/solve.txt
"$python" -B "$P/scripts/shoulder.py" > "$P/review/stop_a/weight_solve.txt"
"$python" -B "$P/scripts/"clay.py
"$python" -B "$P/scripts/stretch.py" > "$P/review/stop_a/shoulder.txt"
"$python" -B "$P/scripts/"review.py Standing Walk2 Jog Hit Attack Fidget Death Dead Walking Running > $P/review/stop_a/triangles.txt
"$python" -B "$P/scripts/detail.py" > "$P/review/stop_a/detail.txt"
/snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$P/scripts/"look_check.py -- $P/review/stop_a/mm7_m214_astra.glb $P/review/stop_a/look.png --turns='-30,-15;-30,15;30,-15;30,15' --size 340 --cols 4 > $P/review/stop_a/look.txt
"$python" -B "$P/scripts/"measures.py > $P/review/stop_a/measures.txt
/snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$P/scripts/"touch.py -- Standing Walk2 Jog Hit Attack Fidget Death Dead Walking Running > $P/review/stop_a/touch.txt
/snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$P/scripts/"see_through.py -- $P/review/stop_a/mm7_m214_astra.glb LOD0 > $P/review/stop_a/see_through.txt
"$python" -B "$P/scripts/"arm_check.py > $P/review/stop_a/arm_in_body.txt
"$python" -B "$P/scripts/"check_glb.py $P/review/stop_a/mm7_m214_astra.glb > $P/review/stop_a/check_glb.txt
"$python" -B "$P/scripts/"gait_gate.py $P/review/stop_a/mm7_m214_astra.glb > $P/review/stop_a/gait_gate.txt
"$python" -B "$P/scripts/"post_gait.py --world mm7 --model mm7_m214.glb --candidate $P/review/stop_a/mm7_m214_astra.glb --set stride_length=1.537 --set run_stride_length=2.341 > $P/review/stop_a/post_gait.txt
"$python" -B "$P/scripts/"scan.py $P/review/stop_a/mm7_m214_astra.glb > $P/review/stop_a/scan.txt
"$python" -B "$P/scripts/"arm_spin.py > $P/review/stop_a/arm_spin.txt
"$python" -B "$P/scripts/"energy.py > $P/review/stop_a/energy.txt
"$python" -B "$P/scripts/"cloth_motion.py > $P/review/stop_a/cloth_motion.txt
"$python" -B "$P/scripts/"attack_energy.py mm7_m214_astra mm7_m214_astra.glb embedded R 1.10 Attack Socket_Arrow_Release > $P/review/stop_a/attack_energy.txt
"$python" -B "$P/scripts/summary.py" > "$P/review/stop_a/summary.txt"
