#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rob_troglodyte_claude/references_hd/reviews/work_r2/r2_review.py
echo "### troglodyte"
python3 $S $C/rob_troglodyte_claude $C/rob_troglodyte_claude/references_hd/base_masters A:.:xm1214 B:tier_b:xm1215 C:tier_c:xm1216
echo "### crimson"
python3 $S $C/rob_crimson_lord_claude $C/mm7_m422_claude/references_hd A:.:xm1218
echo "### vampire"
python3 $S $C/rob_ancient_vampire_claude $C/mm9_nosferatu_claude/references_hd A:.:xm1219
echo "### wraith"
python3 $S $C/rob_wraith_claude $C/mm7_m430_claude/references_hd A:.:xm1223 B:tier_b:xm1224 C:tier_c:xm1225
echo "### gorgon"
python3 $S $C/rob_gorgon_claude $C/mm7_m282_claude/references_hd A:.:xm1100 B:tier_b:xm1101 C:tier_c:xm1102
