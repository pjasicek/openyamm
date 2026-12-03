#!/bin/bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
h="$p/scripts/heavy.sh"
c="$p/../claude_shared"
"$h" 6 python3 "$p/scripts/stage.py" > "$p/review/logs/stage.log"
"$h" 6 bash "$p/scripts/check_game.sh"
for side in before after; do
 src="$p/export"
 if [[ $side == before ]]; then src="$p/work/before_rework"; fi
 "$h" 5 python3 "$c/motion_audit.py" "$src/mm6_bat.glb" --out "$p/review/$side" > "$p/review/logs/$side-motion.log"
 "$h" 5 python3 "$c/texture_quality.py" "$src/mm6_bat.glb" --json "$p/review/$side/texture.json" > "$p/review/logs/$side-texture.log"
done
"$h" 4 python3 "$c/detached_parts_audit.py" "$p/export/mm6_bat.glb" --json "$p/review/after/attachment.json" > "$p/review/logs/attachment.log"
"$h" 3 python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$p/export/mm6_bat.glb" > "$p/review/logs/winding.log"
