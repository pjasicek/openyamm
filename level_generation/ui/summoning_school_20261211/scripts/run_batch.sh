#!/bin/bash
# Generates the study's art in parallel Codex runs through the shared Codex slots (the brief skips existing masters,
# so a rerun resumes).
#   bash run_batch.sh            every batch
#   bash run_batch.sh b "4-6"    one batch (name, 1-based list positions)
ROOT=/home/pjasicek/github/OpenYAMM
D=level_generation/ui/summoning_school_20261211
SLOT="$ROOT/level_generation/creatures/claude_shared/codex_slot.sh"
run() {
    "$SLOT" codex exec "Follow the brief in $D/CODEX_BRIEF.md exactly. The attached images are its inputs 1-3 in order. Do list positions $2 of $D/art.json (1-based)." \
        -C "$ROOT" -s workspace-write --add-dir "$HOME/.codex/generated_images" -o "$ROOT/$D/raw/batch_$1_last_message.md" \
        -i "$ROOT/$D/refs/refs_vignettes.png" -i "$ROOT/$D/refs/refs_medallions.png" -i "$ROOT/$D/refs/ref_tab_summoning.png" \
        < /dev/null > "$ROOT/$D/raw/batch_$1_run.log" 2>&1
    echo "batch $1 exit $?"
}
if [ $# -ge 2 ]; then
    run "$1" "$2"
else
    run a "1-2" &
    run b "3-4" &
    run c "5-6" &
    run d "7-8" &
    run e "9-10" &
    run f "11" &
    run g "12" &
    wait
fi
ls -la "$ROOT/$D/masters"
