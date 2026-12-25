#!/usr/bin/env bash
# paint.sh [project|compose|export]: painted views -> texels -> maps -> LOD0 with its three tiers (work/lod0.glb), from that step on
set -euo pipefail; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_bar1_opus; C=$P/../claude_shared; L=$P/work/logs; export UVDIR=frozen TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=6; A=${1:-project}
if [[ $A == project ]]; then $P/py project.py ${SETS:-} > $L/project.log; fi
if [[ $A != export ]]; then $P/py compose.py > $L/compose.log && cat $L/compose.log; fi
$P/py export.py | tail -1; python3 -B $C/region_variants.py $P/work/lod0_base.glb $P/work/lod0.glb $P/work/maps/ramps.json | tail -2
for m in bar1:0 bar1_head:1; do n=${m%:*}; python3 -B $C/tier_textures.py $P/work/maps/${n}_basecolor.png $P/work/maps/${n}_region_mask.png $P/work/maps/ramps.json $P/work/maps/tier_$n ${m#*:} | tail -1; done
