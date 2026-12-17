#!/usr/bin/env bash
# Viewer, check_viewer, head shots and neck close-ups of the head review builds (no rebuild).
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
for f in "$@"; do
    echo "== $f $(date +%T)"
    timeout 1200 bash $S/l6_head_review_shots.sh "$f" head_review 2>&1 | grep -E "check_viewer|failed|SHEET|Error" || true
done
echo "== done $(date +%T)"
