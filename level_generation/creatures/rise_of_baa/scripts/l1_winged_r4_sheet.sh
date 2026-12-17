#!/bin/bash
# Lane L1, 2026-12-10: before/after crop sheets of every region fixed in the winged priests B/C round-3 pass (befores
# are the reviewed files: raw/pre_r4/, raw/round2/ (03/04), raw/prechain/ (prop 00/02) and the reviewed prop 01
# re-made bit-exactly in rise_of_baa/work_l1/wr3/before_[bc]/ (sha256 dca0994f, 992793f8)).
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
W=$C/rob_winged_priest_claude/references_hd
B=$W/tier_b
T=$W/tier_c
P=$W/prop_banner_crescent
O=$C/rise_of_baa/work_l1/wr3
mkdir -p $W/fixes_round3
python3 $S/l1_before_after.py $W/fixes_round3/fixes_body.png --max-h 900 \
    "B 00 right arm, fist and starred cuff|$B/raw/pre_r4/00_three_quarter.png|$B/00_three_quarter.png|200,400,380,820" \
    "B 00 mantle top (silver flecks)|$B/raw/pre_r4/00_three_quarter.png|$B/00_three_quarter.png|330,180,720,420" \
    "C 00 right arm, fist, cape strip|$T/raw/pre_r4/00_three_quarter.png|$T/00_three_quarter.png|200,400,380,820" \
    "B 02 sleeves, fists, cape, mantle|$B/raw/pre_r4/02_back.png|$B/02_back.png|150,250,870,1300" \
    "C 02 sleeves, fists, cape edges, gold mantle|$T/raw/pre_r4/02_back.png|$T/02_back.png|150,250,870,1300"
python3 $S/l1_before_after.py $W/fixes_round3/fixes_sides.png --max-h 1000 \
    "B 03 conform, back part masked|$B/raw/round2/03_left.png|$B/03_left.png|300,0,800,1450" \
    "B 04 conform, back part masked|$B/raw/round2/04_right.png|$B/04_right.png|200,0,700,1450" \
    "C 03 conform, back part masked|$T/raw/round2/03_left.png|$T/03_left.png|300,0,800,1450" \
    "C 03 far foot|$T/raw/round2/03_left.png|$T/03_left.png|320,1240,660,1450" \
    "C 04 conform, edge-on crescent masked|$T/raw/round2/04_right.png|$T/04_right.png|200,0,700,1450"
python3 $S/l1_before_after.py $W/fixes_round3/fixes_prop.png --max-h 700 \
    "prop B 00 chains|$P/raw/prechain/00_three_quarter.png|$P/00_three_quarter.png|120,0,900,320" \
    "prop B 01 chains|$O/before_b/01_front.png|$P/01_front.png|40,0,1000,300" \
    "prop B 01 mounting block|$O/before_b/01_front.png|$P/01_front.png|380,480,660,660" \
    "prop B 02 chains|$P/raw/prechain/02_back.png|$P/02_back.png|40,0,1000,300" \
    "prop C 00 chains|$P/tier_c/raw/prechain/00_three_quarter.png|$P/tier_c/00_three_quarter.png|120,0,900,320" \
    "prop C 01 chains|$O/before_c/01_front.png|$P/tier_c/01_front.png|40,0,1000,300" \
    "prop C 01 mounting block|$O/before_c/01_front.png|$P/tier_c/01_front.png|380,480,660,660" \
    "prop C 02 chains|$P/tier_c/raw/prechain/02_back.png|$P/tier_c/02_back.png|40,0,1000,300"
