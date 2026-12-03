#!/usr/bin/env bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
"$p/scripts/job.sh" 4 python3 "$p/scripts/build.py"
cp "$p/export/mm7_m242.glb" "$p/work/clearance-input.glb"
"$p/scripts/blender.sh" 4 clearance.py
"$p/scripts/job.sh" 4 python3 "$p/scripts/settle.py"
"$p/scripts/job.sh" 4 python3 "$p/scripts/sleeve.py"
"$p/scripts/job.sh" 4 "$p/scripts/iterate.sh"
