#!/usr/bin/env bash
# codex_repaint.sh <set ...>: paints over the renders of each set as references_repaint/CODEX_BRIEF.md says, in the shared Codex slots. Only on frozen UVs.
R=/home/pjasicek/github/OpenYAMM; C=$R/level_generation/creatures; P=$C/mm6_dwa1_opus; export TMPDIR=$P/work/tmp; mkdir -p "$P/work/logs"
[[ -e $P/work/uv/FROZEN ]] || { echo "UVs are not frozen: nothing painted"; exit 3; }
one() {
    local s=$1 I=() o="" M=$P/references_hd/01_front.png
    for v in ${VIEWS:-front left back right top}; do [[ -s $P/work/repaint/${s}_$v.png ]] && { I+=(-i "$P/work/repaint/${s}_$v.png"); o="$o $v"; }; done
    case $s in face|beard|hair|helmet) M=$P/references_hd/head_front.png;; esac
    I+=(-i "$P/review/native_big.png" -i "$M")
    "$C/claude_shared/codex_slot.sh" timeout 1700 codex exec "Follow the brief in level_generation/creatures/mm6_dwa1_opus/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are the renders in this order:$o; then the original sprites, then the painted design. Produce one image per render with your built-in image generation tool and save them as specified. Touch nothing else in the repository. $NOTE" \
        -c model_reasoning_effort=medium -C "$R" -s workspace-write --add-dir ~/.codex/generated_images -o "$P/work/logs/codex_$s.md" "${I[@]}" < /dev/null > "$P/work/logs/codex_$s.log" 2>&1
    echo "== $s -> $? $(ls "$P"/references_repaint/${s}_*.png 2>/dev/null | wc -l) pictures"
}
for s in "$@"; do one "$s" & sleep 2; done; wait
