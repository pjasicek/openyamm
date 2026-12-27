#!/usr/bin/env bash
# paint.sh [project|compose|export]: painted views -> texels -> maps -> LOD0 with its three tiers (work/lod0.glb), from that step on
set -euo pipefail; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mfp_opus; C=$P/../claude_shared; L=$P/work/logs; export UVDIR=frozen TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=6; A=${1:-project}
[[ $A == project ]] && $P/py project.py ${SETS:-} > $L/project.log
[[ $A != export ]] && $P/py compose.py > $L/compose.log && cat $L/compose.log
$P/py export.py | tail -1; python3 -B $C/region_variants.py $P/work/lod0_base.glb $P/work/lod0.glb $P/work/maps/ramps.json | tail -2
python3 -B $C/tier_textures.py $P/work/maps/mfp_basecolor.png $P/work/maps/mfp_region_mask.png $P/work/maps/ramps.json $P/work/maps/tier_mfp 0 | tail -1; ls $P/work/maps
