#!/bin/bash
# Lane L1, 2026-12-11 (coordinator, water spirit reviews r1-r3): in A 04, C 04 and B 03 the near arm was drawn
# 25-40 px behind the gorgon base's arm, kept as drawn above the 0.47 keep line, and the conform below it cut the arm
# at the elbow (y ~478). Now:
# 1. l1_ws_arm_shift.py moves the drawn arm onto the base arm in raw/preconform (from raw/preconform_orig), with a
#    smooth per-row offset (polygons and offsets read from 1.6x grid crops in work_l1/fix/);
# 2. the conform re-runs with the arm band conformed too, keeping as drawn only what the base does not share: the
#    head with its crest or fins (above y 215), the region behind the back where the gorgon has her quiver and snake
#    hair (to the quiver's bottom), the region in front of the chest where her snakes hang, and the tail fluke.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
B=$C/mm7_m282_claude/references_hd
W=$C/rob_water_spirit_claude/references_hd
NOTE="re-conformed 2026-12-11 (reviews r1-r3): the drawn arm moved onto the base arm (raw/preconform_orig is the drawn view), arms and waist conformed; kept as drawn: head above y 215, behind the back (gorgon quiver and snakes), in front of the chest (gorgon snakes), the fluke"

python3 $S/l1_ws_arm_shift.py $W 04_right.png \
    "1066,252;1050,290;1041,365;1036,427;1043,470;1068,497;1082,524;1089,578;1102,632;1155,632;1170,578;1154,530;1126,512;1095,458;1092,396;1100,322;1106,290;1090,256" \
    "255:0;300:14;360:30;420:37;470:37;520:30;580:25;630:25"
python3 $S/l1_ws_arm_shift.py $W/tier_c 04_right.png \
    "1090,250;1072,305;1056,355;1050,405;1056,449;1075,483;1084,517;1094,567;1112,612;1150,612;1170,567;1160,528;1128,503;1112,465;1106,417;1109,355;1121,305;1115,252" \
    "255:0;300:14;360:30;420:37;470:37;520:32;580:30;630:30"
python3 $S/l1_ws_arm_shift.py $W/tier_b 03_left.png \
    "300,250;325,250;360,322;367,411;354,455;332,484;296,533;292,562;212,562;220,524;257,492;296,445;300,405;297,355;285,305;290,270" \
    "260:0;330:-12;410:-25;460:-24;510:-10;550:0"

P03=(--keep-poly "0,0;1536,0;1536,215;0,215" --keep-poly "1536,215;303,215;305,230;311,245;322,260;331,275;334,290;332,305;333,335;336,365;337,395;337,425;329,440;321,455;314,470;1536,470"
     --keep-poly "250,215;0,215;0,400;250,400" --keep-poly "1536,640;1100,640;1100,795;1200,805;1200,1024;1536,1024")
declare -A BACKS=([.]="0,215;1068,215;1076,230;1079,260;1073,290;1077,335;1073,395;1071,425;1074,440;1079,455;1086,470;1086,476;0,476" [tier_c]="0,215;1086,215;1086,290;1087,305;1090,335;1094,365;1092,395;1092,425;1102,455;1108,470;1108,476;0,476")
for t in . tier_c; do
    P04=(--keep-poly "0,0;1536,0;1536,215;0,215" --keep-poly "${BACKS[$t]}"
         --keep-poly "1180,215;1536,215;1536,365;1180,365" --keep-poly "0,640;430,640;430,795;330,805;330,1024;0,1024")
    python3 $S/conform_to_base.py --masters $W/$t --base $B --views 04_right.png "${P04[@]}" --note "04_right.png=$NOTE" --from-edit 04_right.png=$W/$t/raw/region_edit/04_right.png | cut -c1-240
done
python3 $S/conform_to_base.py --masters $W/tier_b --base $B --views 03_left.png "${P03[@]}" --note "03_left.png=$NOTE" --from-edit 03_left.png=$W/tier_b/raw/region_edit/03_left.png | cut -c1-240
