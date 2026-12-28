#!/bin/bash
# glb.sh: tier textures and the model from the present maps and work/frozen
B=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$B/mm8_m604_opus; cd $P; T=2 ./py export.py $P/work/lod0_base.glb | tail -1 | cut -c1-60; python3 -B $B/claude_shared/region_variants.py $P/work/lod0_base.glb $P/export/mm8_m604.glb $P/work/maps/ramps.json | tail -1 | cut -c60-140; python3 -B $B/claude_shared/tier_textures.py $P/work/maps/m604_basecolor.png $P/work/maps/m604_region_mask.png $P/work/maps/ramps.json $P/work/maps/tier 0 | tail -1
