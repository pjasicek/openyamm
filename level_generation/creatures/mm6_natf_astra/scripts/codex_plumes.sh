#!/usr/bin/env bash
# codex_plumes.sh <name>...: paint the sheets of single pieces (plume_sheets.py); reference: the cape of mm6_natm and the sprite
R=/home/pjasicek/github/OpenYAMM; C=$R/level_generation/creatures; P=$C/mm6_natf_astra; export TMPDIR=$P/work/tmp; I=(); f=()
for v in "$@"; do I+=(-i "$P/work/repaint/plume_$v.png"); f+=("plume_$v.png"); done
case "$1" in feather*|down) I+=(-i "$C/mm6_natm_opus/references_repaint/cape_back.png"); t="the feather cape whose feathers these are";; *) I+=(-i "$P/work/tmp/native_pelt.png"); t="the pelt on the original sprite, enlarged: take its grey-white colour, not its pixels";; esac
"$C/claude_shared/codex_slot.sh" timeout 1800 codex exec "Follow level_generation/creatures/mm6_natf_astra/references_repaint/CODEX_BRIEF.md: its hard rules and the section 'Single pieces (set plume)'. Paint $# pictures: $*. The first $# attached images are their plain renders in this order; the last one is a reference: $t. Produce each image with your built-in image generation tool in edit mode over its render, one image each, and save them in level_generation/creatures/mm6_natf_astra/references_repaint/ as ${f[*]}. Look at each result: every piece must stand where it stands in the render. Touch nothing else in the repository." \
  -c model_reasoning_effort=medium -C "$R" -s workspace-write --add-dir ~/.codex/generated_images -o "$P/work/logs/codex_plume_$1.md" "${I[@]}" < /dev/null > "$P/work/logs/codex_plume_$1.log" 2>&1
echo "== $* -> $?"; for x in "${f[@]}"; do ls -la "$P/references_repaint/$x"; done
