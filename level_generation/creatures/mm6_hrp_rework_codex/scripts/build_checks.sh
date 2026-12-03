#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
cd "$repo"
python3 "$p/scripts/geometry.py" --reuse
python3 "$p/scripts/paint.py"
python3 "$p/scripts/fit.py" "$p/work/repainted.glb"
python3 "$p/../claude_shared/motion_audit.py" "$p/export/mm6_hrp.glb" --out "$p/review/motion/after"
python3 "$p/../claude_shared/texture_quality.py" "$p/work/before_rework/mm6_hrp.glb" "$p/work/reduced.glb" "$p/export/mm6_hrp.glb" --json "$p/review/texture.json"
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$p/export/mm6_hrp.glb" > "$p/review/winding.log" || cat "$p/review/winding.log"
python3 "$p/scripts/stage.py" before
python3 "$p/scripts/stage.py" after
bash "$p/scripts/check_game.sh"
