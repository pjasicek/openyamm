#!/usr/bin/env bash
# codex_repaint.sh <set>: paint the four renders of one set (references_repaint/CODEX_BRIEF.md)
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m154_opus; s=$1; I=(); export TMPDIR=$P/work/tmp
V=(front left back right); [[ $s == face ]] && V=(front left right below); for v in "${V[@]}"; do I+=(-i "$P/work/repaint/${s}_$v.png"); done
case $s in face|helm) I+=(-i "$P/references_head/01_three_quarter.png");; quiver) I+=(-i "$P/references_hd/02_back.png");; *) I+=(-i "$P/references_hd/01_front.png");; esac
"$R/level_generation/creatures/claude_shared/codex_slot.sh" timeout 1700 codex exec "Follow the brief in level_generation/creatures/mm7_m154_opus/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are its inputs in the order given there, then the design image. Produce the four images with your built-in image generation tool and save them as specified. Touch nothing else in the repository. ${2:-}" \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o "$P/work/logs/codex_$s.md" "${I[@]}" < /dev/null > "$P/work/logs/codex_$s.log" 2>&1
c=$?; echo "== codex $s -> $c"; ls "$P/references_repaint/"${s}_*.png; exit $c
