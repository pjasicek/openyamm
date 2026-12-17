#!/usr/bin/env bash
# Back up the installed r9 state (textures, export, live viewer GLB and manifest) before the polish rounds.
set -euo pipefail
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n
B=$n/work/before_polish
mkdir -p "$B/textures" "$B/viewer"
cp -p "$n"/textures/*.png "$n"/textures/*.json "$B/textures/"
cp -p "$n/export/rob_imp.glb" "$B/rob_imp_r9.glb"
cp -p "$n/scripts/compose_imp.py" "$B/compose_imp_r9.py"
cp -p "$n"/review/viewer/*.json "$B/viewer/" 2>/dev/null || true
ls "$n/review/viewer/" > "$B/viewer/listing.txt"
sha256sum "$B/rob_imp_r9.glb"
