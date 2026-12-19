#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(realpath "$s/..")"
root="$(realpath "$p/../../..")"
work="$p/work"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$work"
far="$p/../lod_repair_claude"
export_glb="$p/export/mm6_dru1_astra.glb"
run_lod() {
    "$root/tools/heavy.sh" 16 "$far/venv/bin/python" -B "$@"
}
run_lod "$s/far_maps.py"
run_lod "$far/scripts/apply_bake.py" "$work/reduced.glb" Druidess "$work/balanced4" "$export_glb" 1,2,3
"$root/tools/heavy.sh" 16 "$p/../claude_shared/gltf_venv/bin/python" -B -W ignore \
    "$root/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" \
    "$export_glb" | tee "$p/review/lods/winding.txt"
