#!/usr/bin/env bash
# LODs with UV-seam weights (SEAM_WEIGHTS for LOD1,2,3), then reduction_uv_audit. Usage: lod_seam_try.sh <tag> <w1,w2,w3>
# Log: review/gates/lod_seam_<tag>.txt
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
L="$here/review/gates/lod_seam_$1.txt"
SEAM_WEIGHTS="$2" CAP=12 bash "$here/scripts/B.sh" build_actor_lods.py "$here/export/rob_horned_demon_runtime_lod0.glb" "$here/work/lods_seam_$1.glb" --mesh-node HornedDemon --max-influences 4 > "$L" 2>&1
"$G" /home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/reduction_uv_audit.py "$here/work/lods_seam_$1.glb" "$here/work/lods_seam_$1.glb" 2>&1 | grep -v Unexpected | grep "LOD[123]" | cut -c1-150 >> "$L"
