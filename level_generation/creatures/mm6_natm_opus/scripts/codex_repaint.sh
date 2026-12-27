#!/usr/bin/env bash
# codex_repaint.sh <set> [extra words]: paint the renders of one set (references_repaint/CODEX_BRIEF.md)
R=/home/pjasicek/github/OpenYAMM; C=$R/level_generation/creatures; P=$C/mm6_natm_opus; s=$1; I=(); export TMPDIR=$P/work/tmp; vs=()
for v in front left back right; do [[ -s $P/work/repaint/${s}_$v.png ]] && { I+=(-i "$P/work/repaint/${s}_$v.png"); vs+=("$v"); }; done
I+=(-i "$P/review/lead_native/zoom.png")
if [[ $s == face ]]; then I+=(-i "$P/work/repaint/accepted_front.png" -i "$P/work/repaint/accepted_threequarter.png"); x="then two pictures of his accepted face (front, three-quarter): his identity"; else I+=(-i "$P/references_hd/01_front.png"); x="then a painted design of the same man (take only the quality of its materials)"; fi
"$C/claude_shared/codex_slot.sh" timeout 1700 codex exec "Follow the brief in level_generation/creatures/mm6_natm_opus/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are its inputs in the order ${vs[*]}, then the original sprites, $x. Produce the ${#vs[@]} images (${vs[*]}) with your built-in image generation tool and save them as specified. Touch nothing else in the repository. $2" \
  -c model_reasoning_effort=medium -C "$R" -s workspace-write --add-dir ~/.codex/generated_images -o "$P/work/logs/codex_$s.md" "${I[@]}" < /dev/null > "$P/work/logs/codex_$s.log" 2>&1
c=$?; echo "== codex $s -> $c"; ls "$P/references_repaint/${s}"_*.png; exit $c
