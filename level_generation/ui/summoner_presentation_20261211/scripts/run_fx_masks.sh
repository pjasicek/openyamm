#!/bin/bash
# Generates the Summoner effect masks with Codex (fx/CODEX_BRIEF.md) in one shared Codex slot; a rerun resumes.
REPO=/home/pjasicek/github/OpenYAMM
D=level_generation/ui/summoner_presentation_20261211/fx
/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/codex_slot.sh \
    codex exec "Follow the brief in $D/CODEX_BRIEF.md exactly. Do both masks." \
    -C "$REPO" -s workspace-write --add-dir "$HOME/.codex/generated_images" -o "$REPO/$D/raw/run_last_message.md" \
    < /dev/null > "$REPO/$D/raw/run.log" 2>&1
ls -la "$REPO/$D/masters"
