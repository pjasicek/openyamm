#!/bin/bash
set -eu
project=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$project/../../.." && pwd)
common="$project/../claude_shared"
cd "$repo"
python3 "$project/scripts/fit.py"
python3 "$project/scripts/reproject.py"
for side in before after; do
    src="$project/export"
    if [[ $side == before ]]; then src="$project/work/before_rework"; fi
    python3 "$common/motion_audit.py" "$src/mm6_spi1.glb" --out "$project/review/$side"
    python3 "$common/texture_quality.py" "$src/mm6_spi1.glb" --json "$project/review/$side/texture.json"
done
cp "$project/export/mm6_spi1.glb" "$project/work/repacked.glb"
