#!/usr/bin/env bash
# codex_repaint.sh <set> ["view view"] ["extra words"]: paint the renders of one set (references_repaint/CODEX_BRIEF.md); with views only those, the finished first view goes along as the reference
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm6_ske_opus; s=$1; I=(); export TMPDIR=$P/work/tmp
V=${2:-$(cd "$P/scripts" && python3 -c "import sets,sys; print(' '.join(sets.SETS[sys.argv[1]]['views']))" "$s")}; n=$(echo $V | wc -w)
for v in $V; do I+=(-i "$P/work/repaint/${s}_$v.png"); done; I+=(-i "$P/work/film/stand_raw.png")
"$R/level_generation/creatures/claude_shared/codex_slot.sh" timeout 1700 codex exec "Follow the brief in level_generation/creatures/mm6_ske_opus/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are its $n renders in the order: $V; then the original sprite. Produce the $n images with your built-in image generation tool and save them as ${s}_<view>.png beside the brief. Touch nothing else in the repository. ${3:-}" \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o "$P/work/logs/codex_$s.md" "${I[@]}" < /dev/null > "$P/work/logs/codex_$s.log" 2>&1
c=$?; echo "== codex $s -> $c"; ls "$P"/references_repaint/"${s}"_*.png; exit $c
