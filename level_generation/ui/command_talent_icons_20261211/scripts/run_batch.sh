#!/bin/bash
# Generates the Command talent icon masters in three parallel Codex runs, each in a shared Codex slot
# (level_generation/creatures/claude_shared/codex_slot.sh). The brief skips existing masters.
# Usage: scripts/run_batch.sh               all three batches (positions of icons.json, 1-based)
#        scripts/run_batch.sh <tag> "<positions>" ["<extra instruction>"]   one run, e.g. a retry
cd "$(dirname "$0")/../../../.."
D=level_generation/ui/command_talent_icons_20261211
SLOT=level_generation/creatures/claude_shared/codex_slot.sh
run() {
    "$SLOT" codex exec "Follow the brief in $D/CODEX_BRIEF.md exactly. The attached images are its inputs 1 and 2, in that order. Do list positions $2 of icons.json (1-based). $3" \
        -C "$PWD" -s workspace-write --add-dir ~/.codex/generated_images -o "$D/raw/batch_$1_last_message.md" \
        -i "$D/refs_spell_icons.png" -i "$D/refs_talent_icons.png" < /dev/null > "$D/raw/batch_$1_run.log" 2>&1
}
if [ $# -ge 2 ]; then
    run "$1" "$2" "$3"
else
    run a "1, 2, 3" &
    run b "4, 5, 6" &
    run c "7, 8, 9" &
    wait
fi
ls "$D/masters"
