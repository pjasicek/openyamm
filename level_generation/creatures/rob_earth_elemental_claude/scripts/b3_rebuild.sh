#!/usr/bin/env bash
# rob_earth_elemental T2R (lane B3): draw the lava, build the tiers, project rubble UVs, add C emission, then the candidate
# (far bake for the body, viewer, shots, gates). Rubble retains its original LOD meshes.
set -euo pipefail
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
P=$S/../../rob_earth_elemental_claude
read -r -a paint < "$P/scripts/magma_paint_args.txt"
python3 "$P/scripts/magma_paint.py" "${paint[@]}"
B3_REGIONS="scripts/b3_regions.json scripts/b3_regions_c.json" bash "$S/heavyslot.sh" 8 \
    bash "$S/b3_build.sh" earth_elemental "a c" a a c 2>&1 | grep -v "^GUTTER" | tail -4
bash "$S/heavyslot.sh" 16 python3 "$P/scripts/b3_lod.py" | tee "$P/work/b3_lod.log"
bash "$S/b3_candidate.sh" earth_elemental skip-lod
bash "$S/b3_vs_masters.sh" earth_elemental c
