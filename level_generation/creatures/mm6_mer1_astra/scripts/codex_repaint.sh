#!/usr/bin/env bash
# codex_repaint.sh <set ...>: paint the four renders of each set (references_repaint/CODEX_BRIEF.md); the shared Codex slots limit how many run at once
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm6_mer1_astra; export TMPDIR=$P/work/tmp
one() {
    local s=$1 I=() d=$P/review/lead_native/stand.png; for v in front left back right; do I+=(-i $P/work/repaint/${s}_$v.png); done; [[ $s == face || $s == hair || $s == cap || $s == collar ]] && d=$P/review/lead_native/head.png
    local X=() m=''; case $s in sleeves|skirt|collar) m=trunk_front;; hands|hands2) m=face_front;; esac
    [[ -n $m ]] && { X=(-i $P/references_repaint/$m.png); m=' One more image after the figure is a finished picture of another set of the same man: match its green wool, brown trim or skin exactly (colour, grain size, wear), take nothing else from it.'; }
    $R/level_generation/creatures/claude_shared/codex_slot.sh timeout 1800 codex exec "Follow the brief in level_generation/creatures/mm6_mer1_astra/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are its inputs in the order front, left, back, right, then the original figure.$m Produce the four images with your built-in image generation tool and save them as specified. Touch nothing else in the repository." \
      -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/logs/codex_$s.md "${I[@]}" -i $d "${X[@]}" < /dev/null > $P/work/logs/codex_$s.log 2>&1
    echo "== codex $s -> $?"; ls $P/references_repaint/${s}_*.png
}
for s in "$@"; do one $s & sleep 2; done; wait
