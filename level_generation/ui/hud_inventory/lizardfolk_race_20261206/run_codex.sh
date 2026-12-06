#!/bin/bash
# Generate one character's condition faces with Codex image generation (CODEX_BRIEF.md).
#   bash run_codex.sh lzm1
set -e
C="$1"
REPO=/home/pjasicek/github/OpenYAMM
D="$REPO/level_generation/ui/hud_inventory/lizardfolk_race_20261206"
mkdir -p "$D/generated/$C"
inputs=()
for slot in 08 09 11 12 37 38 39 54; do
  inputs+=(-i "$D/gen_inputs/$C/face_$slot.png")
done
codex exec "Follow the brief in level_generation/ui/hud_inventory/lizardfolk_race_20261206/CODEX_BRIEF.md exactly, \
for CHARACTER=$C. The attached images are its inputs in order (slots 08, 09, 11, 12, 37, 38, 39, 54). Produce the \
eight images with your built-in image generation tool and save them as specified." \
  -c model_reasoning_effort=medium \
  -C "$REPO" -s workspace-write --add-dir "$HOME/.codex/generated_images" \
  -o "$D/generated/$C/codex_last_message.md" \
  "${inputs[@]}" \
  < /dev/null > "$D/generated/$C/codex_run.log" 2>&1
