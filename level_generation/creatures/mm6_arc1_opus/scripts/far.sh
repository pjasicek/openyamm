#!/usr/bin/env bash
# LOD2 and LOD3 get their own UVs and maps: work/lod/lods.glb -> work/lod/baked.glb, and the tier previews for view.py
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus; C=$P/../claude_shared; W=$P/work/lod/far; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=4
$P/../opus_wave/heavy3.sh 8 $P/../lod_repair_claude/venv/bin/python -u -B $P/scripts/far_maps.py $P/work/lod/lods.glb $P/work/lod/baked.glb
for l in 2 3; do python3 -B $C/tier_textures.py $W/lod${l}_p0_basecolor.png $W/lod${l}_p0_mask.png $P/work/maps/ramps.json $W/tier$l 0 > /dev/null; done
