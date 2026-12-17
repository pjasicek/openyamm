#!/usr/bin/env bash
# Audit F4 (2026-12-12; soldier REVIEW row 1, the torn coif): scripts/f4_coif.py on F5's candidate
# export/rob_soldier_v5.glb (hands, cuffs, sash) -> export/rob_soldier_v6.glb, then winding, texture_quality,
# lod_check, the review viewer from v6 (candidate) and check_viewer. export/rob_soldier.glb is left alone (the install
# copies v6 there). Logs in review/gates/f4/.
# Usage: f4_round.sh
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
P=$C/rob_soldier_claude
W=$P/work/f4
G=$P/review/gates/f4
PY=$C/claude_shared/gltf_venv/bin/python
SRC=$P/export/rob_soldier_v5.glb
OUT=$P/export/rob_soldier_v6.glb
mkdir -p "$W" "$G"
sha256sum "$SRC" | tee "$G/source_sha256.txt"
"$PY" "$P/scripts/f4_coif.py" "$SRC" "$W/rob_soldier_f4.glb" "$G/coif.json" "$W/coif_bake" 2>&1 \
  | grep -v Unexpected | tail -1 | cut -c1-300
cp "$W/rob_soldier_f4.glb" "$OUT"
sha256sum "$OUT" | tee "$G/sha256.txt"
python3 "$R/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$OUT" > "$G/winding.log" 2>&1
tail -2 "$G/winding.log"
python3 "$C/claude_shared/texture_quality.py" "$OUT" --json "$G/texq.json" > "$G/texq.log" 2>&1 \
  || echo "texture_quality rc $?"
tail -6 "$G/texq.log"
(cd "$P/scripts" && timeout 1200 python3 lod_check.py "$OUT" > "$G/lod_check.log" 2>&1) || echo "lod_check rc $?"
tail -4 "$G/lod_check.log"
(cd "$P" && python3 scripts/viewer_rob.py "$OUT" a=export/rob_soldier_spear.glb b=export/rob_soldier_glaive.glb \
  c=export/rob_soldier_glaive.glb 2>&1 | tail -1)
timeout 600 node "$C/claude_shared/check_viewer.mjs" \
  "http://127.0.0.1:8912/level_generation/creatures/rob_soldier_claude/review/viewer/" 300 > "$G/check_viewer.log" 2>&1 \
  || echo "check_viewer rc $?"
tail -2 "$G/check_viewer.log"
echo F4_ROUND_DONE
