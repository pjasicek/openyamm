#!/usr/bin/env bash
# codex_masters.sh head|body : HD masters by Codex image generation (references_hd/CODEX_BRIEF.md)
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m444_opus; s=$1; export TMPDIR=$P/work/tmp
I=(-i $P/review/inputs/zoom_head.png -i $P/review/inputs/stand.png -i $P/review/inputs/zoom_trunk.png)
[[ $s == head ]] && I+=(-i $P/work/old_masters/old_head_front.png) || I+=(-i $P/review/inputs/zoom_legs.png -i $P/work/old_masters/old_master_front.png -i $P/work/old_masters/old_master_back.png)
$R/level_generation/creatures/claude_shared/codex_slot.sh timeout 2400 codex exec "Follow the brief in level_generation/creatures/mm8_m444_opus/references_hd/CODEX_BRIEF.md exactly, set '$s' only. Attached first are the enlarged native sprites (they decide; magenta stands for the green tier colour), last the older HD pictures (material quality only, wrong in the points the brief names). Produce the images with your built-in image generation tool and save them as specified. Touch nothing else in the repository." \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/logs/codex_$s.md "${I[@]}" < /dev/null > $P/work/logs/codex_$s.log 2>&1
c=$?; echo "== codex $s -> $c"; ls -la $P/references_hd/*.png; exit $c
