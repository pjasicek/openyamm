#!/bin/bash
# masters.sh A|B : one Codex image run for the HD masters.
set -eu
cd "$(dirname "$0")/../../../.."
P=level_generation/creatures/mm7_m426_astra; C=level_generation/creatures/mm7_m426_claude
in=(-i $P/review/inputs/native_standing.png -i $C/references_hd/00_three_quarter.png -i $C/references_head/01_front.png)
[ "$1" = B ] && in+=(-i $P/references_hd/00_three_quarter.png -i $P/references_hd/06_head_front.png)
exec level_generation/creatures/claude_shared/codex_slot.sh codex exec "Follow $P/references_hd/CODEX_BRIEF.md exactly. Do run $1 only. The attached \
images are its inputs in order." -c model_reasoning_effort=medium -C "$PWD" -s workspace-write --add-dir ~/.codex/generated_images \
  -o $P/references_hd/codex_last_message_$1.md "${in[@]}" < /dev/null > $P/references_hd/codex_run_$1.log 2>&1
