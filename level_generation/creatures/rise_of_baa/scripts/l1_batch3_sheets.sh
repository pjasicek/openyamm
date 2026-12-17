#!/bin/bash
# Lane L1 batch 3: one family sheet per wave-2 R and V family (Maestro's tiers stacked over the base masters).
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
O=$C/rise_of_baa/work_l1/b3
mkdir -p $O
python3 $S/l1_family_sheet.py $O/plate_woman.png $C/mm7_m230_claude/references_hd xm1055 xm1056 xm1057
python3 $S/l1_family_sheet.py $O/corrupted_elf.png $C/mm7_m154_claude/references_hd xm1049 xm1050 xm1051
python3 $S/l1_family_sheet.py $O/druid.png $C/mm7_m218_claude/references_hd xm1052 xm1053 xm1054
python3 $S/l1_family_sheet.py $O/dwarf.png $C/mm7_m190_claude/references_hd xm1031 xm1032 xm1033
python3 $S/l1_family_sheet.py $O/outlaw.png $C/mm6_thf_rebuild_claude/references_hd xm1208 xm1209 xm1210
python3 $S/l1_family_sheet.py $O/troll.png $C/mm8_m480_claude/references_hd xm1250 xm1251 xm1252
python3 $S/l1_family_sheet.py $O/troglodyte.png $C/mm9_troglodyte_claude/references_hd xm1214 xm1215 xm1216
python3 $S/l1_family_sheet.py $O/crimson_lord.png $C/mm7_m422_claude/references_hd xm1218
python3 $S/l1_family_sheet.py $O/ancient_vampire.png $C/mm9_nosferatu_claude/references_hd xm1219
python3 $S/l1_family_sheet.py $O/wraith.png $C/mm7_m430_claude/references_hd xm1223 xm1224 xm1225
python3 $S/l1_family_sheet.py $O/gorgon.png $C/mm7_m282_claude/references_hd xm1100 xm1101 xm1102
python3 $S/l1_family_sheet.py $O/fallen_angel.png $C/mm7_m150_claude/references_hd xm1001
python3 $S/l1_family_sheet.py $O/blooddrinker.png $C/mm8_m468_claude/references_hd xm1217
python3 $S/l1_family_sheet.py $O/manticore.png $C/mm7_m278_claude/references_hd xm1097 xm1098 xm1099
python3 $S/l1_family_sheet.py $O/water_spirit.png $C/mm7_m282_claude/references_hd xm1046 xm1047 xm1048
python3 $S/l1_family_sheet.py $O/eye.png $C/mm9_eye_claude/references_hd xm1013 xm1014 xm1015
python3 $S/l1_family_sheet.py $O/witch.png $C/mm7_m282_claude/references_hd xm1220 xm1221 xm1222
python3 $S/l1_family_sheet.py $O/wolf_raider.png $C/mm7_m246_claude/references_hd xm1075
