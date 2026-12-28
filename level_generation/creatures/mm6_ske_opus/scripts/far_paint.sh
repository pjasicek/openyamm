#!/usr/bin/env bash
# far_paint.sh: only the pictures of the far levels anew (shapes and charts stay): bake, brightness per part against LOD0 (far_gain.json), second bake, measured again. The cutlass levels too (w1 to w3).
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_ske_opus; S=$P/scripts; T=$P/work/tmp; export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
bake() { for l in "$@"; do python3 $S/far_bake.py $l > $T/bk_$l.txt 2>&1 & done; wait; }
[[ -n ${NOSWORD:-} ]] || bake w1 w2 w3; bake 1 2 3; python3 $S/far_parts.py gain > $T/parts_1.txt; bake 1 2 3; python3 $S/far_parts.py > $T/parts_2.txt; tail -qn 1 $T/bk_[123].txt $T/bk_w[123].txt; cat $T/parts_2.txt; echo PAINT DONE
