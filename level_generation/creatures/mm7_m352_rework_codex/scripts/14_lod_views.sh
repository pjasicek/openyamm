#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
dest="$PWD/review/gates/14_lods"
mkdir -p "$dest"
python3 ../lod_repair_claude/scripts/lod_split.py "$dest" export/mm7_m352.glb
LOD_RENDER_CULL=1 scripts/bl.sh 14_lod_views.py "$dest" mm7_m352
python3 ../lod_repair_claude/scripts/lod_score.py "$dest" > "$dest/scores.tsv"
