#!/bin/bash
# G4 order pictures, third round: the Aggressive stance (CODEX_BRIEF_GLYPH_AGGRESSIVE.md, glyphs3.json), one
# `codex exec` image worker per candidate through the shared Codex slots, as run_codex_glyphs.sh.
# Usage: bash run_codex_glyph_aggressive.sh [positions...]
REPO=/home/pjasicek/github/OpenYAMM
D=level_generation/ui/summoner_hud_20261210/art/g4
SLOT=$REPO/level_generation/creatures/claude_shared/codex_slot.sh
mkdir -p "$REPO/$D/raw/glyphs3"
run() {
    local tag=$1 positions=$2
    "$SLOT" codex exec "Follow the brief in $D/CODEX_BRIEF_GLYPH_AGGRESSIVE.md exactly. The attached images are its inputs 1-3 in order. Do list positions $positions of $D/glyphs3.json (1-based)." \
        -C "$REPO" -s workspace-write --skip-git-repo-check --add-dir "$HOME/.codex/generated_images" \
        -o "$REPO/$D/raw/glyphs3/batch_${tag}_last_message.md" \
        -i "$REPO/$D/refs/refs_buttons.png" -i "$REPO/$D/raw/glyphs2/glyph2_defend_b.png" -i "$REPO/$D/raw/glyph_attack.png" \
        < /dev/null > "$REPO/$D/raw/glyphs3/batch_${tag}_run.log" 2>&1
    echo "batch $tag exit $?"
}
groups=("$@")
if [ ${#groups[@]} -eq 0 ]; then
    groups=("1" "2" "3")
fi
for g in "${groups[@]}"; do
    run "${g}" "${g}" &
done
wait
ls -la "$REPO/$D/raw/glyphs3"
