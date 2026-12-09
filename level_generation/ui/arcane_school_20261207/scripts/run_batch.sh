#!/bin/bash
# Generates the study's art in parallel Codex runs (the brief skips existing masters, so a rerun resumes).
cd "$(dirname "$0")/../../../.."
D=level_generation/ui/arcane_school_20261207
run() {
    codex exec "Follow the brief in $D/CODEX_BRIEF.md exactly. The attached images are its inputs 1-3 in order. Do list positions $2 of $D/art.json (1-based)." \
        -C "$PWD" -s workspace-write --add-dir ~/.codex/generated_images -o "$D/raw/batch_$1_last_message.md" \
        -i "$D/refs/refs_vignettes.png" -i "$D/refs/refs_medallions.png" -i "$D/refs/refs_tabs.png" \
        < /dev/null > "$D/raw/batch_$1_run.log" 2>&1
}
run a "1-3" &
run b "4-6" &
run c "7-9" &
run d "10-11" &
run e "12-13" &
run f "14-16" &
run g "17-19" &
wait
ls "$D/masters"
