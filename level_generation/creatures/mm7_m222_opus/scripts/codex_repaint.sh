#!/usr/bin/env bash
# codex_repaint.sh <set ...>: the renders of each set are painted over (references_repaint/CODEX_BRIEF.md), all sets at the same time in the shared Codex slots. Only after freeze.py now, bake.py and repaint_views.py.
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m222_opus; export TMPDIR=$P/work/tmp
[ -e "$P/work/uv/FROZEN" ] || { echo "UVs are not frozen: nothing to paint"; exit 1; }
one() {
    local s=$1 I=() o=""
    for v in front left back right; do [[ -s $P/work/repaint/${s}_$v.png ]] && { I+=(-i "$P/work/repaint/${s}_$v.png"); o="$o $v"; }; done
    case $s in face|helmet) I+=(-i "$P/references_head/00_front.png");; *) I+=(-i "$P/references_hd/01_front.png");; esac
    "$R/level_generation/creatures/claude_shared/codex_slot.sh" timeout 1700 codex exec "Follow the brief in level_generation/creatures/mm7_m222_opus/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached renders are in this order:$o, then the design image. Produce the images with your built-in image generation tool and save them as specified. Touch nothing else in the repository." \
        -c model_reasoning_effort=medium -C "$R" -s workspace-write --add-dir ~/.codex/generated_images -o "$P/work/logs/codex_$s.md" "${I[@]}" < /dev/null > "$P/work/logs/codex_$s.log" 2>&1
    echo "== $s -> $?"; ls "$P/references_repaint/${s}"_*.png
}
for s in "$@"; do one "$s" & sleep 2; done; wait
