#!/usr/bin/env bash
# Run the same culling-on switch comparison as stage 4, side by side with installed B.
set -euo pipefail
p="$(dirname "$(dirname "$(realpath "$0")")")"
root="$(realpath "$p/../../..")"
w="$p/work/trim"
far="$p/../lod_repair_claude/scripts"
export TMPDIR="$w" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
python3 -B -I "$far/lod_split.py" "$w/switch" "$p/export/mm7_m352_astra.glb" "$w/trim.glb"
LOD_RENDER_CULL=1 "$root/tools/heavy.sh" 16 timeout -k 15s 10m /snap/bin/blender \
    --background --factory-startup --disable-autoexec --threads 4 --python-exit-code 1 \
    --python "$far/lod_render.py" -- "$w/switch" mm7_m352_astra,trim > "$w/render.log" 2>&1
if grep 'LODRENDER fail' "$w/render.log"; then exit 1; fi
python3 -B -I "$far/lod_score.py" "$w/switch" | tee "$w/scores.tsv"
test "$(wc -l < "$w/scores.tsv")" -eq 7
