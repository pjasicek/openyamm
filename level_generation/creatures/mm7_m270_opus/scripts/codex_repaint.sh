#!/usr/bin/env bash
# codex_repaint.sh <set> [view ...]: Codex paints the renders of one set by references_repaint/CODEX_BRIEF.md (all its views, or only those named)
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m270_opus; s=$1; shift; export TMPDIR=$P/work/tmp; I=()
V=("$@"); [ $# -gt 0 ] || mapfile -t V < <(python3 -B -c "import sys; sys.path.insert(0, '$P/scripts'); from sets import S; print('\n'.join(S['$s']['views']))")
for v in "${V[@]}"; do I+=(-i "$P/work/repaint/${s}_$v.png"); done
case $s in skull|crown|coif|neck) I+=(-i "$P/work/repaint/ref_head.png");; head|shafta|shaftb) I+=(-i "$P/work/repaint/ref_staff.png");; *) I+=(-i "$P/work/repaint/ref_body.png");; esac
"$P/../claude_shared/codex_slot.sh" timeout 1700 codex exec "Follow the brief in level_generation/creatures/mm7_m270_opus/references_repaint/CODEX_BRIEF.md exactly, set '$s' only, views: ${V[*]}. The attached images are the renders of these views in this order, then one colour reference. Produce the ${#V[@]} image(s) with your built-in image generation tool and save them as references_repaint/${s}_<view>.png of that project. Touch nothing else in the repository." \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/logs/codex_$s.md "${I[@]}" < /dev/null > $P/work/logs/codex_$s.log 2>&1
c=$?; echo "== codex $s -> $c: $(ls $P/references_repaint/${s}_*.png 2>/dev/null | wc -l) pictures"; exit $c
