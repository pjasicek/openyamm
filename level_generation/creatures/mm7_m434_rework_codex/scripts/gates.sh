#!/usr/bin/env bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
c="$p/../claude_shared"
repo=$(cd "$p/../../.." && pwd)
export TMPDIR="$p/work"
python3 "$p/scripts/contracts.py" > "$p/review/logs/contracts.txt"
for label in before after; do
  src="$p/export"
  if [[ "$label" == before ]]; then src="$p/work/before_rework"; fi
  for stem in mm7_m434 mm8_m560; do
    python3 "$c/motion_audit.py" "$src/$stem.glb" --out "$p/review/$label"
    python3 "$c/texture_quality.py" "$src/$stem.glb" --json "$p/review/$label/${stem}_textures.json" > "$p/review/logs/${label}_${stem}_texture.txt"
  done
done
for stem in mm7_m434 mm8_m560; do
    python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$p/export/$stem.glb" > "$p/review/logs/winding_$stem.txt"
done
python3 "$c/flat_shading_check.py" "$p/export/"*.glb > "$p/review/logs/shading.txt"
python3 "$c/detached_parts_audit.py" "$p/export/mm7_m434.glb" --json "$p/review/after/attachment.json" > "$p/review/logs/attachment.txt"

