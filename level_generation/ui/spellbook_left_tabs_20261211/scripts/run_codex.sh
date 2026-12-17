#!/bin/bash
# Generates the Summoning tab emblem (CODEX_BRIEF.md) in one Codex run through the shared Codex slots.
D=level_generation/ui/spellbook_left_tabs_20261211
ROOT=/home/pjasicek/github/OpenYAMM
"$ROOT/level_generation/creatures/claude_shared/codex_slot.sh" codex exec \
    "Follow the brief in $D/CODEX_BRIEF.md exactly. The attached image is its input 1." \
    -C "$ROOT" -s workspace-write --add-dir "$HOME/.codex/generated_images" \
    -o "$ROOT/$D/raw/codex_last_message.md" \
    -i "$ROOT/$D/refs/refs_tabs.png" \
    < /dev/null > "$ROOT/$D/raw/codex_run.log" 2>&1
echo "exit $?"
ls -la "$ROOT/$D/masters"
