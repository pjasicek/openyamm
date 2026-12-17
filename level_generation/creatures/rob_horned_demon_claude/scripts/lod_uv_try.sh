#!/usr/bin/env bash
# lod_uv_fix.py on the current LOD GLB, then reduction_uv_audit against it. Log: review/gates/lod_uv_try.txt
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
L="$here/review/gates/lod_uv_try.txt"
"$G" "$here/scripts/lod_uv_fix.py" "$here/work/lods_seam_e.glb" "$here/work/lods_uvfix.glb" HornedDemon > "$L" 2>&1
"$G" /home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/reduction_uv_audit.py "$here/work/lods_uvfix.glb" "$here/work/lods_uvfix.glb" 2>&1 | grep -v Unexpected | grep "LOD" | cut -c1-190 >> "$L"
