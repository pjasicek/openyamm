#!/usr/bin/env bash
# crossbow.sh: crossbow C -> work/reduce/final/mm8_m416_crossbow.glb. Held: 3 lever, 4 nut, 6 7 string knots, 8 9 caps of the bow tips, 11 handle (an even collapse lost the lever's end, a cap's nub and the handle's flat end). Saved on stock 0, limbs 1 2, rail 5, head 10.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m416_opus; cd $P/work/reduce; export OPENBLAS_NUM_THREADS=2
M=3:1:92,4:1:48,6:1:35,7:1:34,8:1:48,9:1:48,11:1:92,12:1:28,3:2:58,4:2:24,6:2:14,7:2:14,8:2:24,9:2:24,11:2:46,12:2:14,3:3:24,8:3:12,9:3:12,11:3:18,4:3:8
$P/../opus_wave/heavy3.sh 3 $P/../lod_repair_claude/venv/bin/python -B $P/scripts/reduce/gear_lods.py before/source/mm8_m416_crossbow.glb steps_crossbow.npz final/mm8_m416_crossbow.glb 1000 480 240 --min $M 2>&1 | grep -v Warn | cut -c1-420
