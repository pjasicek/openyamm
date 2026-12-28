#!/usr/bin/env bash
# Claude round: own work area (work/claude) and own copy of Astra's scripts (work/scripts_astra), so that the B3 state stays as it was.
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra
mkdir -p "$P/work/claude/tmp" "$P/review/claude/stopA" "$P/review/claude/fixes" "$P/work/scripts_astra"
[ -e "$P/work/scripts_astra/common.py" ] || cp -p "$P"/scripts/*.py "$P"/scripts/*.sh "$P"/scripts/rast.c "$P/work/scripts_astra/"
for f in base.npz cage.npz low.npz high.npz clips.npz normals.npy keys.json fast.py fast.c rast.so; do cp -pn "$P/work/$f" "$P/work/claude/$f"; done
