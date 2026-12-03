#!/usr/bin/env bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
exec "$p/scripts/blender.sh" 16 shared_gates.py "$p/export/mm7_m242.glb" --config "$p/gates.json" --out "$p/review/gates"
