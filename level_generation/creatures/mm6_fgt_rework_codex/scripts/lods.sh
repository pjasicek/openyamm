#!/bin/bash
set -eu
p=level_generation/creatures/mm6_fgt_rework_codex
s=level_generation/creatures/lod_repair_claude/scripts
export LOD_RENDER_CULL=1
mkdir -p "$p/work/lods"
cp --reflink=auto "$p/work/before_rework/mm6_fgt.glb" "$p/work/lods/before.glb"
cp --reflink=auto "$p/export/mm6_fgt.glb" "$p/work/lods/candidate.glb"
python3 "$s/lod_split.py" "$p/review/lods" "$p/work/lods/"{before,candidate}.glb
tools/run_creature_blender.sh "$p/scripts/lod_render.py"
python3 "$s/lod_score.py" "$p/review/lods" > "$p/review/lods/scores.tsv"
