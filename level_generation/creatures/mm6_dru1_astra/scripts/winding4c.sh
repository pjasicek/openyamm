#!/usr/bin/env bash
set -euo pipefail
p="$(realpath "$(dirname "$0")/..")"
root="$(realpath "$p/../../..")"
export_glb="$p/work/${1:-s4c}/candidate.glb"
"$root/tools/heavy.sh" 16 "$p/../claude_shared/gltf_venv/bin/python" -B -W ignore \
    "$root/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" \
    "$export_glb" | tee "$p/review/${1:-s4c}/winding.txt"
