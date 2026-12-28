#!/usr/bin/env bash
# codex_repaint.sh <set[:view,view]> ...: the renders of each set are painted over (references_repaint/CODEX_BRIEF.md), all sets at the same time in the shared Codex slots. Only on the frozen UVs, after bake.py and repaint_views.py.
R=/home/pjasicek/github/OpenYAMM; C=$R/level_generation/creatures; P=$C/mm7_m214_astra; export TMPDIR=$P/work/tmp; mkdir -p $P/work/pt/logs
one() {
    local s=${1%%:*} only=${1#*:} I=() o=""; [ "$only" = "$1" ] && only="front,left,back,right,top,sole"
    for v in ${only//,/ }; do [ -s "$P/work/pt/in/${s}_$v.png" ] && { I+=(-i "$P/work/pt/in/${s}_$v.png"); o="$o $v"; }; done
    local ref="the design image"
    case $s in face) I+=(-i "$P/work/pt/in/ref_face.png" -i "$P/work/pt/in/ref_sprite.png"); ref="the design of her face and then her original sprite (it shows the war paint and the dark lips)";; hair) I+=(-i "$P/work/pt/in/ref_face.png" -i "$P/work/pt/in/ref_sprite.png"); ref="the design of her head and then her original sprite";; *) I+=(-i "$P/work/pt/in/ref_body.png");; esac
    [ -n "${NOTE:-}" ] && ref="$ref. Additional note for this run: $NOTE"
    "$C/claude_shared/codex_slot.sh" timeout 2400 codex exec "Follow the brief in level_generation/creatures/mm7_m214_astra/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached renders are in this order:$o, then $ref. Produce one separate image per render with your built-in image generation tool and save them as specified. Touch nothing else in the repository." \
        -c model_reasoning_effort=medium -C "$R" -s workspace-write --add-dir ~/.codex/generated_images -o "$P/work/pt/logs/codex_$s.md" "${I[@]}" < /dev/null > "$P/work/pt/logs/codex_$s.log" 2>&1
    echo "== $s -> $?"; ls "$P/references_repaint/${s}"_*.png
}
for s in "$@"; do one "$s" & sleep 2; done; wait
