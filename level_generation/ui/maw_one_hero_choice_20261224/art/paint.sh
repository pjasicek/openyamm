#!/usr/bin/env bash
# Paints both emblems at once with Codex (BRIEF.md). Usage: paint.sh
H=$(dirname "$(readlink -f "$0")"); R=$(readlink -f "$H/../../../..")
for n in solo lone; do
  echo "Follow level_generation/ui/maw_one_hero_choice_20261224/art/BRIEF.md exactly. Make only the emblem '$n', two candidates." \
    | timeout 540 codex exec -s workspace-write -C "$R" --skip-git-repo-check -i "$H/ref_obsidian_frame.png" > "$H/raw/${n}_run.log" 2>&1 &
done
wait
ls -la "$H/raw"
