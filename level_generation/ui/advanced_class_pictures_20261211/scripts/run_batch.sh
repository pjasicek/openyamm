#!/bin/bash
# Generates the class picture variants through the shared Codex slots (the brief skips existing masters).
#   bash run_batch.sh                                   every variant, one run each, in parallel
#   bash run_batch.sh <batch name> "<positions>" [extra prompt]
ROOT=/home/pjasicek/github/OpenYAMM
D=level_generation/ui/advanced_class_pictures_20261211
SLOT="$ROOT/level_generation/creatures/claude_shared/codex_slot.sh"
run() {
    "$SLOT" codex exec "Follow the brief in $D/CODEX_BRIEF.md exactly. The attached image is its input 1. Do list positions $2 of $D/art.json (1-based). $3" \
        -C "$ROOT" -s workspace-write --add-dir "$HOME/.codex/generated_images" -o "$ROOT/$D/raw/batch_$1_last_message.md" \
        -i "$ROOT/$D/refs/refs_class_icons.png" \
        < /dev/null > "$ROOT/$D/raw/batch_$1_run.log" 2>&1
    echo "batch $1 exit $?"
}
if [ $# -ge 2 ]; then
    run "$1" "$2" "${3:-}"
else
    for n in 1 2 3 4 5 6; do
        run "a$n" "$n" &
    done
    wait
fi
ls -la "$ROOT/$D/masters"
