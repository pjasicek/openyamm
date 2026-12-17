#!/usr/bin/env bash
# Face check of one tier's head set without a re-export: the head base colour swapped into the tier's viewer GLB
# (review/viewer/pw_<t>_<tag>.glb), front/quarter/left head shots, and a face crop sheet beside the given earlier shots.
# Usage: scripts/face_cmp.sh <t> <tag> <out name> [earlier front shot png ...]
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
t="$1"; tag="$2"; out="$3"; shift 3
T="${t^^}"
python3 "$here/scripts/swap_image.py" "$here/review/viewer/pw_${t}_$tag.glb" "$here/review/viewer/pw_${t}_face.glb" \
  "PlateWomanHead_$T" "$here/textures/pw_head_${t}_basecolor.png" 2>&1 | grep -v Warn
python3 "$here/scripts/manifest_add.py" "pw_${t}_face.glb" "Tier $T, head set check"
S="$here/review/shots_pre"
timeout 300 node "$here/../mm8_m424_claude/scripts/viewer_shots.mjs" \
  "http://127.0.0.1:8912/level_generation/creatures/rob_plate_woman_n_claude/review/viewer/index.html?model=pw_${t}_face" \
  "$S" "${out}_hf:Standing:0:front:head" "${out}_hq:Standing:0:quarter:head" "${out}_hl:Standing:0:left:head" | tail -1
python3 "$here/scripts/face_crop.py" "$S/${out}_crop.png" "$@" "$S/${out}_hf.png" "$S/${out}_hq.png"
python3 "$here/scripts/shot_sheet.py" "$S/${out}_sheet.png" 3 600 "$S/${out}_hf.png" "$S/${out}_hq.png" "$S/${out}_hl.png"
