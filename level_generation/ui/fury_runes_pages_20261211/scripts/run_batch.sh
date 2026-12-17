#!/bin/bash
# Generates the study's art in parallel Codex runs through the shared Codex slots (the briefs skip existing masters,
# so a rerun resumes).
#   bash run_batch.sh                 every batch (pages and tabs)
#   bash run_batch.sh b "4-6"         one page batch (name, 1-based list positions of art.json)
#   bash run_batch.sh tab fury|runes  one tab
#   bash run_batch.sh solo "1"         the Fury page's solo abilities (art_solo.json positions; CODEX_BRIEF_SOLO.md)
#   bash run_batch.sh captions        replacement captions for the solo pictures (CODEX_BRIEF_CAPTIONS.md)
#   bash run_batch.sh bolt ["note"]   the Runes page's Thunder Bolt (art_thunder_bolt.json; CODEX_BRIEF_THUNDER_BOLT.md)
ROOT=/home/pjasicek/github/OpenYAMM
D=level_generation/ui/fury_runes_pages_20261211
SLOT="$ROOT/level_generation/creatures/claude_shared/codex_slot.sh"
run() {
    "$SLOT" codex exec "Follow the brief in $D/CODEX_BRIEF.md exactly. The attached images are its inputs 1-3 in order. Do list positions $2 of $D/art.json (1-based). $3" \
        -C "$ROOT" -s workspace-write --add-dir "$HOME/.codex/generated_images" -o "$ROOT/$D/raw/batch_$1_last_message.md" \
        -i "$ROOT/$D/refs/refs_vignettes.png" -i "$ROOT/$D/refs/refs_medallions.png" -i "$ROOT/$D/refs/ref_summoning_page.png" \
        < /dev/null > "$ROOT/$D/raw/batch_$1_run.log" 2>&1
    echo "batch $1 exit $?"
}
tab() {
    "$SLOT" codex exec "Follow the brief in $D/CODEX_BRIEF_TABS.md exactly. The attached image is its input 1. Do the $1 tab only. $2" \
        -C "$ROOT" -s workspace-write --add-dir "$HOME/.codex/generated_images" -o "$ROOT/$D/raw/tab_$1_last_message.md" \
        -i "$ROOT/$D/refs/refs_tabs.png" \
        < /dev/null > "$ROOT/$D/raw/tab_$1_run.log" 2>&1
    echo "tab $1 exit $?"
}
solo() {
    "$SLOT" codex exec "Follow the brief in $D/CODEX_BRIEF_SOLO.md exactly (it builds on $D/CODEX_BRIEF.md). The attached images are its inputs 1-6 in order. Do list positions $1 of $D/art_solo.json (1-based). $2" \
        -C "$ROOT" -s workspace-write --add-dir "$HOME/.codex/generated_images" -o "$ROOT/$D/raw/solo_$1_last_message.md" \
        -i "$ROOT/$D/refs/refs_vignettes.png" -i "$ROOT/$D/refs/refs_medallions.png" -i "$ROOT/$D/refs/ref_summoning_page.png" \
        -i "$ROOT/$D/masters/fu_03_frenzy.png" -i "$ROOT/$D/masters/med_fury.png" -i "$ROOT/$D/masters/fu_01_cleave.png" \
        < /dev/null > "$ROOT/$D/raw/solo_$1_run.log" 2>&1
    echo "solo $1 exit $?"
}
captions() {
    "$SLOT" codex exec "Follow the brief in $D/CODEX_BRIEF_CAPTIONS.md exactly. The attached images are its inputs 1-2 in order." \
        -C "$ROOT" -s workspace-write --add-dir "$HOME/.codex/generated_images" -o "$ROOT/$D/raw/captions_last_message.md" \
        -i "$ROOT/$D/masters/fu_03_frenzy.png" -i "$ROOT/$D/refs/refs_vignettes.png" \
        < /dev/null > "$ROOT/$D/raw/captions_run.log" 2>&1
    echo "captions exit $?"
}
bolt() {
    "$SLOT" codex exec "Follow the brief in $D/CODEX_BRIEF_THUNDER_BOLT.md exactly (it builds on $D/CODEX_BRIEF.md). The attached images are its inputs 1-6 in order. Do list position 1 of $D/art_thunder_bolt.json. $1" \
        -C "$ROOT" -s workspace-write --add-dir "$HOME/.codex/generated_images" -o "$ROOT/$D/raw/bolt_last_message.md" \
        -i "$ROOT/$D/refs/refs_vignettes.png" -i "$ROOT/$D/refs/refs_medallions.png" -i "$ROOT/$D/refs/ref_summoning_page.png" \
        -i "$ROOT/$D/masters/med_runes.png" -i "$ROOT/$D/masters/ru_03_thunder_rune.png" -i "$ROOT/$D/masters/ru_02_thunderclap.png" \
        < /dev/null > "$ROOT/$D/raw/bolt_run.log" 2>&1
    echo "bolt exit $?"
}
if [ "${1:-}" = "captions" ]; then
    captions
elif [ "${1:-}" = "bolt" ]; then
    bolt "${2:-}"
elif [ "${1:-}" = "solo" ]; then
    if [ $# -ge 2 ]; then
        solo "$2" "${3:-}"
    else
        solo 1 &
        solo 2 &
        wait
    fi
elif [ "${1:-}" = "tab" ]; then
    tab "$2" "${3:-}"
elif [ $# -ge 2 ]; then
    run "$1" "$2" "${3:-}"
else
    run a "1" &
    run b "2" &
    run c "3" &
    run d "4" &
    run e "5" &
    run f "6" &
    run g "7" &
    run h "8" &
    tab fury &
    tab runes &
    wait
fi
ls -la "$ROOT/$D/masters"
