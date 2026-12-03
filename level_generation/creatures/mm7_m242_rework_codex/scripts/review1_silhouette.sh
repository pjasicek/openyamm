#!/usr/bin/env bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
d="$p/../lod_repair_claude/scripts"
out="$p/work/review1-switch"
mkdir -p "$out" "$p/review/switch"
"$p/scripts/job.sh" 4 python3 -I "$d/lod_split.py" "$out" "$p/export/mm7_m242.glb"
"$p/scripts/blender.sh" 16 review1_render.py "$out" mm7_m242 > "$out/render.log"
test "$(ls "$out/mm7_m242"/*.png | wc -l)" = 12
cp "$out/mm7_m242"/*.png "$p/review/switch/"
"$p/scripts/job.sh" 4 python3 -I "$d/lod_score.py" "$out" > "$p/review/switch/scores.tsv"
sha256sum "$p/export/mm7_m242.glb" > "$p/review/switch/source.sha256"
