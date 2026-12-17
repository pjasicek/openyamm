#!/bin/bash
# Lane L1, 2026-12-11 (item 22, elf tier A review fix 1): landmark warps of the face paint onto the base (01 front:
# face off by ~14-26 px, mouth ~20 px high, chin ~16 px high, jaw narrow; 04 right: mouth and jaw underside ~20 px
# high). Landmarks measured on grid crops (reviews/fix1/*_grid.png) and l1_face_landmarks.py. Works in
# head/raw/fix1_work/; the masters before the fix are kept in head/raw/before_fix1/.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
M=$C/rob_corrupted_elf_claude/references_hd/heads/masters/a/head
W=$M/raw/fix1_work
mkdir -p $W $M/raw/before_fix1
for v in 00_three_quarter 01_front 02_back 03_left 04_right; do
    [ -e $M/raw/before_fix1/$v.png ] || cp $M/$v.png $M/raw/before_fix1/$v.png
done
# 01_front: the face between the two front locks, brows to collar
python3 $S/l1_tps_warp.py --src $M/raw/before_fix1/01_front.png --out $W/01_front_tps.png \
    --pairs "551,524>565,526;756,525>782,527;628,665>642,677;689,664>706,677;566,750>575,768;746,750>775,768;656,749>675,770;658,889>674,905;600,878>592,897;725,878>758,897;548,470>563,474;760,470>786,474" \
    --anchors "550,450;550,550;550,650;550,750;550,850;550,950;830,450;830,550;830,650;830,750;830,850;830,950;600,425;674,415;750,425;580,945;674,1000;770,945" \
    --region "553,440;827,440;827,950;700,995;650,995;553,950" --feather 20
# 04_right: eye, mouth, chin and the shaded jaw underside, the profile and the lock kept
python3 $S/l1_tps_warp.py --src $M/raw/before_fix1/04_right.png --out $W/04_right_tps.png \
    --pairs "1023,535>1030,532;1034,751>1041,769;1057,827>1058,840;990,862>990,882;930,877>930,900" \
    --anchors "860,450;860,600;860,750;860,900;1000,450;1062,671;1075,600;1080,700;880,940;960,930" \
    --region "870,470;1060,470;1090,700;1075,860;980,910;870,925" --feather 20
