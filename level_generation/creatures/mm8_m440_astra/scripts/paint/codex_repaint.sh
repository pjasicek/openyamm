#!/usr/bin/env bash
# codex_repaint.sh <set>: the renders of one set painted over by Codex (references_repaint/CODEX_BRIEF.md), one picture per view, in a shared Codex slot
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m440_astra; s=$1; I=(); export TMPDIR=$P/work/t/tmp; V=${VIEWS:-"front left back right"}
for v in $V; do I+=(-i $P/work/t/in/${s}_$v.png); done; I+=(-i $P/references_repaint/design.png)
$R/level_generation/creatures/claude_shared/codex_slot.sh timeout 1700 codex exec "Follow the brief in level_generation/creatures/mm8_m440_astra/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are its renders in the order $V, then the sprite as design image. Produce one painted image for each render with your built-in image generation tool and save them as ${s}_<view>.png as specified. ${NOTE:-} Touch nothing else in the repository." \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/t/logs/codex_$s.md "${I[@]}" < /dev/null > $P/work/t/logs/codex_$s.log 2>&1
c=$?; echo "== codex $s -> $c: $(ls $P/references_repaint/${s}_*.png 2>/dev/null | wc -l) pictures"; exit $c
