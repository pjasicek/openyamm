#!/usr/bin/env bash
# far_all.sh: every far level anew: the new head on the accepted body (far_head.py), charts, bake, brightness per part measured against LOD0 (far_gain.json), second bake, every frame of every clip compared (far_cmp.py all). About 10 minutes, log on stdout.
# The body part and the cutlass (geo_body: work/reduce/body_*.npz, w1 to w3) stay as accepted; far_geo.py made them.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm6_ske_opus; S=$P/scripts; T=$P/work/tmp; export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
$C/claude_shared/partuv_venv/bin/python $S/far_head.py | grep geo && $C/claude_shared/xatlas_venv/bin/python $S/far_uv.py 1 2 3 || exit 1
bake() { for l in "$@"; do python3 $S/far_bake.py $l > $T/bk_$l.txt 2>&1 & done; wait; }
bake 1 2 3; python3 $S/far_parts.py gain > $T/parts_1.txt; bake 1 2 3; python3 $S/far_parts.py > $T/parts_2.txt; tail -qn 1 $T/bk_[123].txt; cat $T/parts_2.txt
[[ -n ${QUICK:-} ]] || for l in 1 2 3; do python3 $S/far_cmp.py $l all; done; echo "all done"
