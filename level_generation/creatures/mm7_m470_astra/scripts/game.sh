#!/usr/bin/env bash
set -euo pipefail
S=$(dirname "$0")
P=$(dirname "$S")
R=/home/pjasicek/github/OpenYAMM
C=$P/work/claude/cand
M=worlds/mm7/models
mkdir -p "$C/source/$M" "$C/cooked/$M"
for run in "$@"; do
    case "$run" in
        copy) bash "$S/private_game.sh" ;;
        cook) cp --remove-destination "${GLB:-$P/work/claude/near.glb}" "$C/source/$M/mm7_m470.glb"
              python3 "$R/tools/cook_models.py" --profile desktop --source "$C/source" --output "$C/cooked" --only "$M/mm7_m470.glb"
              python3 "$S/bind.py" ;;
        *) flags=()
           case "$run" in
               old*) flags+=(--old) ;;
           esac
           case "$run" in
               *dungeon*) flags+=(--dungeon) ;;
               *fight) flags+=(--fight) ;;
               look) flags+=(--look) ;;
               lod*|old_lod*) flags+=(--lod "${run##*lod}") ;;
           esac
           python3 "$S/ingame.py" "$P" "$run" --world mm7 --ids 454,455,456 "${flags[@]}" ;;
    esac
done
