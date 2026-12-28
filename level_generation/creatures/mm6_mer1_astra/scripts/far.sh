#!/usr/bin/env bash
# far.sh: far levels, shadows, their charts and paint from the near model; then pack2.py FAR=1 writes the whole package
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mer1_astra; S=$P/scripts; T=$P/work/tmp; set -e
for i in 1 2 3; do (python3 $S/far_mesh.py lod$i > $T/fm_$i.txt 2>&1) & done; python3 $S/far_mesh.py club1 club2 club3 > $T/fm_c.txt 2>&1 & wait
for i in 0 1 2 3; do (python3 $S/far_mesh.py shadow$i > $T/fm_s$i.txt 2>&1) & done; wait
python3 $S/far_bake.py club3 > $T/fb_club3.txt 2>&1   # alone first: it compiles the ray library
for l in lod1 lod2 lod3 club1 club2; do (python3 $S/far_bake.py $l > $T/fb_$l.txt 2>&1) & done; wait
grep -h "LEVEL\|stopped\|raised\|outside\|Error" $T/fm_1.txt $T/fm_2.txt $T/fm_3.txt $T/fm_c.txt $T/fm_s0.txt $T/fm_s1.txt $T/fm_s2.txt $T/fm_s3.txt; grep -h "BAKE\|Error" $T/fb_*.txt
