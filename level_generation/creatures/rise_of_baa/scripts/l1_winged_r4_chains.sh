#!/bin/bash
# Lane L1, 2026-12-10: banner-crescent prop (tiers B and C), review round 3 note: cut the finial-to-valance chains in
# every view (l1_chain_cut.py; boxes read by Claude from 20 px grids, rise_of_baa/work_l1/wr3/chL.png, chR.png,
# ch00.png). Debug images (cut pixels red) in rise_of_baa/work_l1/wr3/cut_*.png.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
P=$C/rob_winged_priest_claude/references_hd/prop_banner_crescent
O=$C/rise_of_baa/work_l1/wr3
# the mounting block as drawn (rods and block belong to the plain face, coordinator), without the rod-mask smears
for d in $P $P/tier_c; do
    [ -f $d/raw/prechain/01_front.png ] && python3 $S/l1_restore_box.py $d/raw/prechain/01_front.png \
        $d/raw/prerodmask/01_front.png 455,530,585,625
done
python3 $S/l1_chain_cut.py $P/00_three_quarter.png $O/cut_b00.png --max-w 30 172,126,212,238 794,72,834,202,42
python3 $S/l1_chain_cut.py $P/01_front.png $O/cut_b01.png --max-w 30 --erase 94,110,114,200 --erase 890,110,910,200 92,104,122,212 884,104,914,212
python3 $S/l1_chain_cut.py $P/02_back.png $O/cut_b02.png --max-w 30 --erase 88,110,114,200 --erase 890,110,910,200 84,104,116,212 884,104,914,212
python3 $S/l1_chain_cut.py $P/tier_c/00_three_quarter.png $O/cut_c00.png --max-w 30 162,120,204,240 790,74,832,194,42
python3 $S/l1_chain_cut.py $P/tier_c/01_front.png $O/cut_c01.png --max-w 30 --erase 116,100,140,185 114,84,144,194 892,94,922,214
python3 $S/l1_chain_cut.py $P/tier_c/02_back.png $O/cut_c02.png --max-w 30 96,96,128,188 902,94,932,222
python3 $S/l1_crop.py $O/cut_all.png 60 0 960 300 0.45 $O/cut_b00.png $O/cut_b01.png $O/cut_b02.png $O/cut_c00.png \
    $O/cut_c01.png $O/cut_c02.png
python3 $S/l1_specks.py 0,0,1024,320 $P/00_three_quarter.png $P/01_front.png $P/02_back.png $P/tier_c/00_three_quarter.png $P/tier_c/01_front.png $P/tier_c/02_back.png --max 300 --apply
