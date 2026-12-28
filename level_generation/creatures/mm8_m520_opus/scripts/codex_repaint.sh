#!/usr/bin/env bash
# codex_repaint.sh <set> [extra words]: paint the renders of one set (references_repaint/CODEX_BRIEF.md). VIEWS="a b" paints only these again.
R=/home/pjasicek/github/OpenYAMM; C=$R/level_generation/creatures; P=$C/mm8_m520_opus; s=$1; I=(); export TMPDIR=$P/work/tmp; vs=()
for v in ${VIEWS:-front left45 right45 left back right above below top}; do [[ -s $P/work/repaint/${s}_$v.png ]] && { I+=(-i "$P/work/repaint/${s}_$v.png"); vs+=("$v"); }; done
[[ -n ${VIEWS:-} && -s $P/references_repaint/${s}_front.png && " $VIEWS " != *" front "* ]] && { I+=(-i "$P/references_repaint/${s}_front.png"); y="then the finished painted front view as the material reference, "; }
if [[ $s == rock ]]; then x="nothing else"; else I+=(-i "$P/work/repaint/sprite_body.png"); x="${y:-}then the original sprite of the whole figure"; fi; [[ $s == face || $s == hair || $s == beard ]] && { I+=(-i "$P/work/repaint/sprite_head.png"); x="$x and of its head"; }
"$C/claude_shared/codex_slot.sh" timeout 2400 codex exec "Follow the brief in level_generation/creatures/mm8_m520_opus/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are its inputs in the order ${vs[*]}, $x. Produce the ${#vs[@]} images (${vs[*]}) with your built-in image generation tool, one generation per view, and save them as specified. Touch nothing else in the repository. ${2:-}" \
  -c model_reasoning_effort=medium -C "$R" -s workspace-write --add-dir ~/.codex/generated_images -o "$P/work/logs/codex_$s.md" "${I[@]}" < /dev/null > "$P/work/logs/codex_$s.log" 2>&1
c=$?; echo "== codex $s -> $c"; ls "$P/references_repaint/${s}"_*.png; exit $c
