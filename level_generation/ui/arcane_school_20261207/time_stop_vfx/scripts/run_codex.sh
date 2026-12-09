#!/bin/bash
# Generates Time Stop's great clock sigil mask with Codex image generation (brief: ../CODEX_BRIEF.md). The brief
# skips the work when the master exists, so a rerun resumes.
R=/home/pjasicek/github/OpenYAMM
D=level_generation/ui/arcane_school_20261207/time_stop_vfx
mkdir -p "$R/$D/raw" "$R/$D/masters"
codex exec "Follow the brief in $D/CODEX_BRIEF.md exactly." \
    -C "$R" -s workspace-write --add-dir ~/.codex/generated_images -o "$R/$D/raw/sigil_last_message.md" \
    < /dev/null > "$R/$D/raw/sigil_run.log" 2>&1
ls -la "$R/$D/masters"
