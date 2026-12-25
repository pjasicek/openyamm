#!/bin/bash
# all pictures for the review -> review/stopA, five at a time; the look-corner numbers are printed
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_bar1_opus; T=$P/work/tmp
for g in "turn detail head" "hands look" "cull sizes" "attack victim traj" "gaits small death"; do "$P/py" boards.py $g > "$T/b_${g%% *}.log" 2>&1 & done; wait
for g in turn hands cull attack gaits; do grep "^look\|Error" "$T/b_$g.log"; done; exit 0
