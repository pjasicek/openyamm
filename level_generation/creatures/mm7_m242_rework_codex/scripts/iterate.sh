#!/usr/bin/env bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
cd "$repo"
python3 level_generation/creatures/claude_shared/motion_audit.py "$p/export/mm7_m242.glb" --out "$p/review/metrics" > "$p/review/metrics/motion.log"
python3 "$p/scripts/measure.py" compare
python3 "$p/scripts/viewer.py"
python3 "$p/scripts/far_hands.py" > "$p/review/metrics/far-hands.txt"
