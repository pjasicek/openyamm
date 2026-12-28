#!/usr/bin/env bash
# far_paint.sh <levels>: textures of the far levels again (shapes and charts stay as they are), tiers, numbers against LOD0; one level after the other
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_m628_opus; S=$P/scripts; T=$P/work/tmp; export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
for l in "$@"; do LOCAL=1 bash $C/opus_wave/wave_heavy.sh g 10 python3 $S/far_bake.py $l > $T/bk_$l.txt 2>&1 && python3 -B $C/claude_shared/tier_textures.py $P/work/reduce/maps/${l}_basecolor.png $P/work/reduce/maps/${l}_mask.png $P/work/maps/ramps.json $P/work/reduce/maps/tier_$l 0 >> $T/bk_$l.txt 2>&1; grep -v "^$" $T/bk_$l.txt | tail -n 3; done
