#!/usr/bin/env bash
# codex_fix.sh <name for the log> <order text> <picture ...>: a correction of painted pictures (absolute paths) through the shared Codex slots
R=/home/pjasicek/github/OpenYAMM; C=$R/level_generation/creatures; P=$C/mm8_m468_opus; n=$1; t=$2; shift 2; I=(); export TMPDIR=$P/work/tmp; for f in "$@"; do I+=(-i "$f"); done
"$C/claude_shared/codex_slot.sh" timeout 1700 codex exec "$t Read level_generation/creatures/mm8_m468_opus/references_repaint/CODEX_BRIEF.md first: its hard rules hold. Touch nothing else in the repository." -c model_reasoning_effort=medium -C "$R" -s workspace-write --add-dir ~/.codex/generated_images -o "$P/work/logs/codex_fix_$n.md" "${I[@]}" < /dev/null > "$P/work/logs/codex_fix_$n.log" 2>&1
c=$?; echo "== fix $n -> $c"; exit $c
