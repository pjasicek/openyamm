#!/bin/bash
# Generates the HUD pieces in parallel Codex runs (the brief skips existing masters, so a rerun resumes).
# ONLY=v2 runs only the second base composition (art.json position 3, with the first base attached as input 2).
# run <name> <art.json positions> <image args...>
cd "$(dirname "$0")/../../../.."
D=level_generation/ui/hesper_lava_walk_20261125
SLOT=level_generation/creatures/claude_shared/codex_slot.sh
mkdir -p "$D/raw" "$D/masters"
run() {
    local name=$1 positions=$2
    shift 2
    "$SLOT" codex exec "Follow the brief in $D/CODEX_BRIEF.md exactly. The attached images are, in order, its input 1 (and input 2 when two are attached). Do list positions $positions of $D/art.json (1-based)." \
        -C "$PWD" -s workspace-write --add-dir ~/.codex/generated_images -o "$D/raw/batch_${name}_last_message.md" \
        "$@" < /dev/null > "$D/raw/batch_${name}_run.log" 2>&1
}
[ -n "${ONLY:-}" ] || run base 1 -i "$D/refs/refs_hud.png" &
[ -n "${ONLY:-}" ] || run flames 2 -i "$D/refs/refs_hud.png" &
[ "${ONLY:-}" = v2 ] && run base_v2 3 -i "$D/refs/refs_hud.png" -i "$D/masters/hud_base.png" &
wait
ls "$D/masters"
