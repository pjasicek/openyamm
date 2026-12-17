#!/bin/bash
# G4 art: five parallel `codex exec` image workers through the shared Codex slots (CODEX_BRIEF.md, art.json).
# Usage: bash run_codex.sh [positions...]   (default: every group)
REPO=/home/pjasicek/github/OpenYAMM
D=level_generation/ui/summoner_hud_20261210/art/g4
SLOT=$REPO/level_generation/creatures/claude_shared/codex_slot.sh
mkdir -p "$REPO/$D/raw"
run() {
    local tag=$1 positions=$2
    "$SLOT" codex exec "Follow the brief in $D/CODEX_BRIEF.md exactly. The attached images are its inputs 1-2 in order. Do list positions $positions of $D/art.json (1-based)." \
        -C "$REPO" -s workspace-write --skip-git-repo-check --add-dir "$HOME/.codex/generated_images" \
        -o "$REPO/$D/raw/batch_${tag}_last_message.md" \
        -i "$REPO/$D/refs/refs_frame.png" -i "$REPO/$D/refs/refs_buttons.png" \
        < /dev/null > "$REPO/$D/raw/batch_${tag}_run.log" 2>&1
    echo "batch $tag exit $?"
}
groups=("$@")
if [ ${#groups[@]} -eq 0 ]; then
    groups=("1-2" "3-4" "5" "6-7" "8-10")
fi
for g in "${groups[@]}"; do
    run "${g}" "${g}" &
done
wait
ls -la "$REPO/$D/raw"
