#!/usr/bin/env bash
# far_all.sh: every far level from far_spec.py: shapes, charts, final textures (three at a time, more go over the memory), the refused lower steps 1b 2b 3b as drafts, all comparisons. About 20 minutes. Start: LOCAL=1 ../opus_wave/wave_heavy.sh g 16 bash scripts/far_all.sh
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_m270_opus; S=$P/scripts; L=$P/work/logs; export OMP_NUM_THREADS=5 OPENBLAS_NUM_THREADS=5; unset DRAFT; mkdir -p $P/work/reduce/pics $P/review/far
b() { python3 -W ignore -B $S/far_bake.py $1 > $L/bk_$1.txt 2>&1 || echo "bake $1 FAILED"; }
$C/claude_shared/partuv_venv/bin/python -W ignore -B $S/far_geo.py 1 2 3 w1 w2 w3 s0 s1 s2 s3 1b 2b 3b | cut -c1-24; $C/claude_shared/xatlas_venv/bin/python -B $S/far_uv.py 1 2 3 w1 w2 w3 1b 2b 3b || exit 1
b 1 & b w1 & b 3 & wait; b 2 & b w2 & b w3 & wait; echo BAKED $(date +%T); export DRAFT=1; b 1b & b 2b & b 3b & wait; unset DRAFT; tail -qn 1 $L/bk_*.txt; export OMP_NUM_THREADS=2
for l in 1 2 3; do python3 -W ignore -B $S/far_cmp.py $l > $P/work/reduce/num_$l.txt 2>&1 & done; wait; for l in 1b 2b 3b; do python3 -W ignore -B $S/far_cmp.py $l > $P/work/reduce/num_$l.txt 2>&1 & done; wait; echo COMPARED
for t in 1 2; do for l in 1 2 3; do python3 -W ignore -B $S/far_cmp.py $l tier=$t > $L/tier_${l}_$t.txt 2>&1 & done; wait; done; echo TIERS
for k in Attack Jog Death; do python3 -W ignore -B $S/far_strip.py $k; done; python3 -W ignore -B $S/far_flicker.py > $L/far_flicker.txt 2>&1; echo STRIPS
for l in 1 2 3; do python3 -W ignore -B $S/far_cmp.py $l all > $L/all_$l.txt 2>&1; done; echo "FAR fin"
