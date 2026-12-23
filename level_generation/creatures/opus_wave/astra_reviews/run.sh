#!/usr/bin/env bash
# run.sh <shape|motion|workflow>: one independent Astra review; it can write only inside its own folder
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/astra_reviews/$1; cd "$D" && mkdir -p work
timeout 5400 /home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/codex_slot.sh codex exec -m gpt-6.3-astra -c model_reasoning_effort=xhigh -c approval_policy=never \
  -s workspace-write -C "$D" --skip-git-repo-check -o "$D/REPORT.md" "Read BRIEF.md in the current folder and do it." < /dev/null > "$D/codex.log" 2>&1
echo "exit $? $1 $(wc -w < "$D/REPORT.md" 2>/dev/null) words"
