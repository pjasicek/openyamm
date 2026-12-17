#!/bin/bash
# Lane L1, 2026-12-11 (plate woman N head_v8): the accepted fit of Codex's three tiers onto the v7 head renders.
# Front feature pairs (Codex return point > v7 geometry point, read off the clay renders in work_l1/plate_n_head/clay_*
# and the v7 paint): eyes, nostrils, mouth line, corners, lip edges, chin; C also pins the visor's V points.
set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
N=--no-prealign
bash $S/l1_plate_n_v8_tier.sh a 01_front "$N --pairs \"543,591>546,581;705,591>706,583;626,702>624,680;\
626,754>626,728;561,753>575,728;689,753>677,728;626,740>626,718;626,779>626,744;626,828>626,815\"" \
    03_left $N 04_right $N 02_back $N
bash $S/l1_plate_n_v8_tier.sh b 01_front "$N --pairs \"558,560>557,541;698,560>699,541;630,651>630,636;\
630,697>632,681;572,697>585,681;686,697>678,681;630,682>631,668;630,724>631,700;630,785>630,763\"" \
    03_left $N 04_right $N 02_back $N
bash $S/l1_plate_n_v8_tier.sh c 01_front "$N --pairs \"628,848>628,876;628,872>628,891;628,900>628,910;\
548,872>573,891;706,872>683,891;628,988>628,989;569,825>566,825;690,825>687,825;626,767>626,767\"" \
    03_left $N 04_right $N 02_back $N
