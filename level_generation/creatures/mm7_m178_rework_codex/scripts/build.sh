#!/usr/bin/env bash
# Run from the private project. Only the leased, headless Blender entry point touches the editable workspace.
set -eu
p=level_generation/creatures/mm7_m178_rework_codex
scripts/heavy.sh 16 tools/run_creature_blender.sh "$p/scripts/layout.py"
scripts/heavy.sh 4 python3 "$p/scripts/paint.py"
scripts/heavy.sh 4 bash "$p/scripts/refine.sh"
scripts/heavy.sh 16 bash "$p/scripts/complete_fit.sh"
