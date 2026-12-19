#!/usr/bin/env bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
heavy="$p/../../../tools/heavy.sh"
preview="$p/export/mm7_m426_astra.glb"
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
r="$p/review/s6"
"$heavy" 4 python3 "$p/review/inputs/lead_feet_probe.py" "$preview" | tee "$r/feet.txt"
"$heavy" 4 python3 "$p/review/inputs/lead_pose_probe.py" "$preview" > "$r/pose.txt"
"$heavy" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$s/wrist.py" -- "$preview" "$r/wrist.csv" > "$r/wrist.txt"
test "$(grep -c 'ok 0/' "$r/wrist.txt")" = 18
"$heavy" 4 python3 "$p/../claude_shared/postprocess/gait_gate.py" --world mm7 --model mm7_m426.glb --candidate "$preview" --set walking=Walking --set run=Jog --set stride_length=1.2312 --set run_stride_length=1.96992 | tee "$p/review/s6/gait.txt"

for prop in "$preview" "$p/export/mm7_m426_wand_astra.glb"; do
    "$heavy" 6 "$p/../claude_shared/gltf_venv/bin/python" -W ignore "$p/../../decorations/mm8_3d/animated/scripts/check_winding.py" "$prop"
done | tee "$r/winding.txt"
