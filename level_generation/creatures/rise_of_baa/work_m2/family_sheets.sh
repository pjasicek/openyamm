#!/bin/bash
# Lane M2 (T2R masters): one family sheet per family (Maestro's tiers stacked over the base masters).
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
O=$C/rise_of_baa/work_m2/family
mkdir -p $O
python3 $S/l1_family_sheet.py $O/rat.png $C/mm6_rat_claude/references_hd xm1187 xm1188 xm1189
python3 $S/l1_family_sheet.py $O/bat.png $C/mm6_bat_claude/references_hd xm1007 xm1008 xm1009
python3 $S/l1_family_sheet.py $O/serpentfly.png $C/mm9_dfly_claude/references_hd xm1028 xm1029 xm1030
python3 $S/l1_family_sheet.py $O/griffin.png $C/mm7_m258_claude/references_hd xm1082 xm1083 xm1084
python3 $S/l1_family_sheet.py $O/roc.png $C/mm8_m552_claude/references_hd xm1193 xm1194 xm1195
python3 $S/l1_family_sheet.py $O/hydra.png $C/mm7_m266_claude/references_hd xm1088 xm1089 xm1090
python3 $S/l1_family_sheet.py $O/drake.png $C/mm8_m560_claude/references_hd xm1226 xm1227 xm1228
python3 $S/l1_family_sheet.py $O/earth_elemental.png $C/mm8_m504_claude/references_hd xm1037 xm1038 xm1039
python3 $S/l1_family_sheet.py $O/dragon_1.png $C/mm7_m182_claude/references_hd_v3 xm1025 xm1026 xm1027
python3 $S/l1_family_sheet.py $O/dragon_2.png $C/mm7_m182_claude/references_hd_v3 xm1431 xm1432 xm1262
ls -la $O
