#!/usr/bin/env bash
# codex_paint.sh <set ...>: paint the renders of each set after references_repaint/CODEX_BRIEF.md, all sets side by side (the shared Codex slots limit them)
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_ratman_opus; export TMPDIR=$P/work/tmp
one() {
    local s=$1 I=() v; v=$(cd $P/scripts/tex && python3 -c "import sets; print(' '.join(sets.SETS['$s']['views']))"); for x in $v; do I+=(-i $P/work/repaint/${s}_$x.png); done
    case $s in head) I+=(-i $P/review/lead_native/head.png);; *) I+=(-i $P/review/lead_native/stand.png);; esac
    $R/level_generation/creatures/claude_shared/codex_slot.sh timeout 2400 codex exec "Follow the brief in level_generation/creatures/mm8_ratman_opus/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are its inputs in the order: $v; then the sprite. Produce one painted image for each of these views with your built-in image generation tool and save them as ${s}_<view>.png in that folder. ${EXTRA:-} Touch nothing else in the repository." \
      -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/logs/codex_$s.md "${I[@]}" < /dev/null > $P/work/logs/codex_$s.log 2>&1
    echo "== codex $s -> $?"; ls $P/references_repaint/${s}_*.png
}
for s in "$@"; do one $s & sleep 2; done; wait
