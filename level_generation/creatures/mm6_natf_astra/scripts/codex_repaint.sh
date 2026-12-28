#!/usr/bin/env bash
# codex_repaint.sh <set> [extra words]: paint the renders of one set (references_repaint/CODEX_BRIEF.md)
R=/home/pjasicek/github/OpenYAMM; C=$R/level_generation/creatures; P=$C/mm6_natf_astra; s=$1; I=(); vs=(); export TMPDIR=$P/work/tmp
for v in $(python3 -c "import sys; sys.path.insert(0,'$P/scripts'); import psets; print(*psets.SETS['$s']['views'])"); do I+=(-i "$P/work/repaint/${s}_$v.png"); vs+=("$v"); done
I+=(-i "$P/work/repaint/native.png"); x="the character's original game sprites"; N=$C/mm6_natm_opus/references_repaint
case "$s" in
face) I+=(-i "$C/mm6_natf_codex/references_hd/head_design.png" -i "$N/face_front.png"); x="$x, then a painted design of her head (her looks and colours), then the finished face of a man of the same tribe (only the quality and tone of the skin)";;
hair) I+=(-i "$C/mm6_natf_codex/references_hd/head_design.png" -i "$P/work/stop_b_keep/pictures/hair_back.png"); x="$x, then a painted design of her head (her hair), then an earlier finished picture of this hair (match its curls, tone and grain size)";;
trunk|legs) I+=(-i "$P/references_hd/01_front.png" -i "$N/arms_front.png"); x="$x, then a painted design of her (materials and skin quality only), then the finished arms of a man of the same tribe (skin tone)";;
arms|hands) I+=(-i "$N/arms_front.png"); x="$x, then the finished skin of a man of the same tribe (skin tone and quality only)";;
feet) I+=(-i "$N/feet_front.png"); x="$x, then the finished feet of a man of the same tribe (skin tone and quality only)";;
cape|cuff) I+=(-i "$N/cape_right.png"); x="$x, then the finished feather cape of a man of the same tribe (match these feathers)";;
pelt) I+=(-i "$N/fur_front.png"); x="$x, then the finished fur of a man of the same tribe (match this fur)";;
shield) I+=(-i "$N/shield_front.png"); x="$x, then the finished shield of a man of the same tribe (match its hide)";;
panel) I+=(-i "$P/references_repaint/cloth_front.png"); x="$x, then the finished cloths of the same woman (match this weave, colour and grain size exactly)";;
shieldin|straps) I+=(-i "$N/shield_back.png"); x="$x, then the finished inside of a shield of the same tribe (match its materials)";;
esac
"$C/claude_shared/codex_slot.sh" timeout 2400 codex exec "Follow the brief in level_generation/creatures/mm6_natf_astra/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are its inputs in the order ${vs[*]}, then $x. Produce the ${#vs[@]} images (${vs[*]}) with your built-in image generation tool and save them as specified. Touch nothing else in the repository. $2" \
  -c model_reasoning_effort=medium -C "$R" -s workspace-write --add-dir ~/.codex/generated_images -o "$P/work/logs/codex_$s.md" "${I[@]}" < /dev/null > "$P/work/logs/codex_$s.log" 2>&1
c=$?; echo "== codex $s -> $c"; ls "$P/references_repaint/${s}"_*.png; exit $c
