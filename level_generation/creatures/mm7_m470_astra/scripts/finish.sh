#!/usr/bin/env bash
# Final checks, same private copy as game.sh. Keep the local-only outputs in this project.
set -euo pipefail
S=$(dirname "$0")
P=$(dirname "$S")
D=$P/review/stopB2
test "$(wc -l < "$D/contacts.tsv")" -eq 1
awk 'NR>1 && $6>0 {exit 1}' "$D/strap.tsv"
bash "$S/game.sh" cook
bash "$S/candidate.sh" far_gait &
audit=$!
bash "$S/game.sh" day dungeon lod2 lod3 switch fight look corpse
wait "$audit"
bash "$S/candidate.sh" ready
python3 "$S/contract.py" | tee "$D/contract.txt"
bash "$S/run.sh" game_sheets lineup eyes shadow_sprint evidence
