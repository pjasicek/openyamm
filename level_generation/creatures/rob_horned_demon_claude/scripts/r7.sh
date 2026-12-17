#!/usr/bin/env bash
# Tier B emission colour crimson: rebuild (neck-softened blend) -> all shots -> numeric gates. Log: work/r7.txt
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
L="$here/work/r7.txt"; : > "$L"
BLEND="$here/work/uv_v2.blend" bash "$here/scripts/rebuild_all.sh" r7 >> "$L" 2>&1
bash "$here/scripts/all_shots.sh" >> "$L" 2>&1
bash "$here/scripts/gates_py.sh" >> "$L" 2>&1
python3 "$here/scripts/floor_check.py" "$here/export/rob_horned_demon.glb" 12 > "$here/review/gates/floor.txt" 2>&1
echo END >> "$L"
