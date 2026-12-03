#!/usr/bin/env bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
s="$p/../lod_repair_claude/scripts"
metrics="$p/../audit_mm678_20261111/lod_audit"
out="$p/work/switches"
mkdir -p "$out"
cd "$repo"
python3 -I "$s/lod_split.py" "$out" "$p/export/mm7_m394.glb"
export LOD_RENDER_CULL=1 CREATURE_3D_TOKEN
CREATURE_3D_TOKEN=$(python3 -c "import json; print(json.load(open('output/creature_3d_locks/mm7_m394.json'))['token'])")
tools/run_creature_blender.sh level_generation/creatures/mm7_m394_rework_codex/scripts/lod-render.py "$out" mm7_m394
python3 -I "$s/lod_score.py" "$out" > "$p/review/after/switches.tsv"
python3 "$metrics/fine_score.py" "$out" > "$p/review/after/detail.tsv"
python3 "$metrics/lod_static.py" "$p/export/mm7_m394.glb" > "$p/review/after/lod-static.json"
python3 "$metrics/shadow_check.py" 125.85 "$p/export/mm7_m394.glb" > "$p/review/after/shadows.json"
