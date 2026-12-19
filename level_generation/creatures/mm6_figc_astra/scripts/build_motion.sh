set -euo pipefail
p="$(realpath "$(dirname "$0")/..")"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$p/work"
v="$p/../lod_repair_claude"
python3 "$p/scripts/candidate.py" --paint
python3 "$p/scripts/takes8.py"
"$v/venv/bin/python" "$v/scripts/verify_far_only.py" "$p/work/s8/variants.glb" "$p/work/s8/final.glb"
"$p/../claude_shared/gltf_venv/bin/python" -W ignore "$p/../../decorations/mm8_3d/animated/scripts/check_winding.py" \
    "$p/work/s8/final.glb" | tee "$p/review/s8/winding.txt"
cp "$p/work/s8/final.glb" "$p/export/mm6_figc_astra.glb"
