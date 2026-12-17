#!/bin/bash
# Generates the Summoner class picture variants through the shared Codex slots (the brief skips existing masters).
#   bash run_batch.sh <batch name> "<1-based list positions of art.json>"
ROOT=/home/pjasicek/github/OpenYAMM
D=level_generation/ui/summoner_presentation_20261211/class_picture
SLOT="$ROOT/level_generation/creatures/claude_shared/codex_slot.sh"
NAME="${1:-a}"
POSITIONS="${2:-1-2}"
EXTRA="${3:-}"
"$SLOT" codex exec "Follow the brief in $D/CODEX_BRIEF.md exactly. The attached images are its inputs 1-2 in order. Do list positions $POSITIONS of $D/art.json (1-based). $EXTRA" \
    -C "$ROOT" -s workspace-write --add-dir "$HOME/.codex/generated_images" -o "$ROOT/$D/raw/batch_${NAME}_last_message.md" \
    -i "$ROOT/$D/refs/refs_class_icons.png" -i "$ROOT/$D/refs/refs_heads.png" \
    < /dev/null > "$ROOT/$D/raw/batch_${NAME}_run.log" 2>&1
echo "batch $NAME exit $?"
ls -la "$ROOT/$D/masters" "$ROOT/$D/raw"
