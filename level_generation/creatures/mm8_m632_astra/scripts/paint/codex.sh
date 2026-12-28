#!/usr/bin/env bash
# codex.sh <set ...>: the picture model paints over the renders of each set as references_repaint/CODEX_BRIEF.md says, in the shared Codex slots. Only on frozen UVs. VIEWS and NOTE in the environment repeat single pictures.
R=/home/pjasicek/github/OpenYAMM; C=$R/level_generation/creatures; P=$C/mm8_m632_astra; export TMPDIR=$P/work/tmp; mkdir -p "$P/work/logs"
[[ -e $P/work/uv2/FROZEN ]] || { echo "UVs are not frozen: nothing painted"; exit 3; }
one() {
    local s=$1 I=() o=""
    for v in ${VIEWS:-front left back right half_l half_r top below}; do [[ -s $P/work/repaint/${s}_$v.png ]] && { I+=(-i "$P/work/repaint/${s}_$v.png"); o="$o $v"; }; done
    I+=(-i "$P/work/repaint/native_big.png" -i "$P/work/repaint/quality.png")
    "$C/claude_shared/codex_slot.sh" timeout 2400 codex exec "Follow the brief in level_generation/creatures/mm8_m632_astra/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are the renders in this order:$o; then the original sprites, then accepted models for material quality. Produce one image per render with your built-in image generation tool and save them as specified. Touch nothing else in the repository. $NOTE" \
        -c model_reasoning_effort=medium -C "$R" -s workspace-write --add-dir ~/.codex/generated_images -o "$P/work/logs/codex_$s.md" "${I[@]}" < /dev/null > "$P/work/logs/codex_$s.log" 2>&1
    echo "== $s -> $? $(ls "$P"/references_repaint/${s}_*.png 2>/dev/null | wc -l) pictures"
}
for s in "$@"; do one "$s" & sleep 2; done; wait
