#!/bin/bash
# One read-only Astra session per area; answers land in out/<area>.md. Usage: run.sh <area file stem>...
cd "$(dirname "$0")/../../../.." || exit 1
D=level_generation/ui/start_presets_20261227/astra
mkdir -p "$D/out"
for area in "$@"; do
    level_generation/creatures/claude_shared/codex_slot.sh timeout 1500 codex exec -m gpt-6.3-astra \
        -c model_reasoning_effort=high -c approval_policy=never -s read-only -o "$D/out/$area.md" \
        "Read $D/BRIEF.md and $D/$area.md, and do what they say. Work alone, without subagents." \
        < /dev/null > "$D/out/$area.log" 2>&1 &
done
wait
