#!/usr/bin/env bash
# paint.sh [maps|glb]: painted views -> maps -> export/mm8_m604.glb with the three tiers and export/mm8_m604_sword_opus.glb. "glb": maps stay, only the models are written again.
set -euo pipefail; B=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$B/mm8_m604_opus; cd $P; export T=6; mkdir -p export
if [[ ${1:-maps} == maps ]]; then for w in Head Body Sword; do ./py merge.py $w > work/logs/merge_$w.txt; done; HEAVY=1 CAP=12 ./py compose.py > work/logs/compose.txt; fi
./py export.py $P/work/lod0_base.glb | tail -2; python3 -B $B/claude_shared/region_variants.py $P/work/lod0_base.glb $P/export/mm8_m604.glb $P/work/maps/ramps.json | tail -1
python3 -B $B/claude_shared/tier_textures.py $P/work/maps/m604_basecolor.png $P/work/maps/m604_region_mask.png $P/work/maps/ramps.json $P/work/maps/tier 0 | tail -1; ls -la $P/export/*.glb
