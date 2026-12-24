#!/usr/bin/env bash
# early.sh <run>: LOD0 only with tiers in the game (no far levels), for a look at the paint: close, near, mid and faces
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_opus; V="$P/../claude_shared/gltf_venv/bin/python -W ignore"; set -e
$V "$P/scripts/export.py" | tail -1; python3 -B "$P/../claude_shared/region_variants.py" "$P/work/lod0_base.glb" "$P/work/lod0.glb" "$P/work/maps/ramps.json" | tail -2; bash "$P/scripts/candidate.sh" "$P/work/lod0.glb"
python3 -B "$P/scripts/ingame.py" "$P" "$1" --world mm7 --ids 250,251,252 --cand --face 95 2>&1 | tail -3
