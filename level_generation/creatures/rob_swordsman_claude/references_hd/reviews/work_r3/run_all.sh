#!/bin/bash
# Reviewer 3: run review_tool.py for every tier of the four R sets.
set -e
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
N=$C/rise_of_baa/native
TOOL=$C/rob_swordsman_claude/references_hd/reviews/work_r3/review_tool.py
for p in rob_crusader_claude rob_brute_goblin_claude rob_plate_woman_claude; do
    cp "$TOOL" "$C/$p/references_hd/reviews/work_r3/review_tool.py"
done
run() { # project subdir base maestro label
    local W=$C/$1/references_hd/reviews/work_r3
    python3 -I "$W/review_tool.py" "$C/$1/references_hd$2" "$3" "$N/$4" "$W" "$5" > /dev/null
    echo "$1 $5 done"
}
run rob_swordsman_claude "" $C/mm7_m406_claude/references_hd xm1061 a
run rob_swordsman_claude /tier_b $C/mm7_m406_claude/references_hd xm1062 b
run rob_crusader_claude "" $C/mm6_kni_codex/references_hd xm1063 a
run rob_brute_goblin_claude "" $C/mm7_m246_claude/references_hd xm1073 a
run rob_brute_goblin_claude /tier_b $C/mm7_m246_claude/references_hd xm1074 b
run rob_plate_woman_claude "" $C/mm7_m230_claude/references_hd xm1055 a
run rob_plate_woman_claude /tier_b $C/mm7_m230_claude/references_hd xm1056 b
run rob_plate_woman_claude /tier_c $C/mm7_m230_claude/references_hd xm1057 c
