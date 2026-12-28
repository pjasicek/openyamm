#!/usr/bin/env bash
# codex_more.sh <set> <view>...: paint further views of a set that already has finished pictures (they go along as the material reference)
R=/home/pjasicek/github/OpenYAMM; C=$R/level_generation/creatures; P=$C/mm6_natf_astra; s=$1; shift; export TMPDIR=$P/work/tmp; I=(); f=()
for v in "$@"; do I+=(-i "$P/work/repaint/${s}_$v.png"); f+=("${s}_$v.png"); done
n=0; for v in front back right a b; do if [ -f "$P/references_repaint/${s}_$v.png" ]; then I+=(-i "$P/references_repaint/${s}_$v.png"); n=$((n+1)); fi; done
"$C/claude_shared/codex_slot.sh" timeout 1800 codex exec "Follow the brief in level_generation/creatures/mm6_natf_astra/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. This set already has finished pictures. Now paint $# further views, seen obliquely from above, below or the corners: $*. The first $# attached images are their plain renders in this order; the last $n attached images are finished pictures of the same set: match their materials, colours, brightness, grain size and wear exactly, but take outline and every form only from the render. Produce the $# images with your built-in image generation tool, one per view, and save them in level_generation/creatures/mm6_natf_astra/references_repaint/ as ${f[*]}. Touch nothing else in the repository." \
  -c model_reasoning_effort=medium -C "$R" -s workspace-write --add-dir ~/.codex/generated_images -o "$P/work/logs/codex_more_$s.md" "${I[@]}" < /dev/null > "$P/work/logs/codex_more_$s.log" 2>&1
echo "== $s $* -> $?"; for x in "${f[@]}"; do ls -la "$P/references_repaint/$x"; done
