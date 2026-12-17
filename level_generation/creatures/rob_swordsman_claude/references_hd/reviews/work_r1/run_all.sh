#!/bin/bash
# Reviewer 1: build work sheets for all four R sets.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
N=$C/rise_of_baa/native
S=$C/rob_swordsman_claude/references_hd/reviews/work_r1/make_sheets.py
run() { mkdir -p "$1/references_hd/reviews/work_r1"; python3 -I "$S" "$2" "$3" "$4" "$1/references_hd/reviews/work_r1" "$5"; }
run $C/rob_swordsman_claude $C/rob_swordsman_claude/references_hd $C/mm7_m406_claude/references_hd $N/xm1061 A
run $C/rob_swordsman_claude $C/rob_swordsman_claude/references_hd/tier_b $C/mm7_m406_claude/references_hd $N/xm1062 B
run $C/rob_crusader_claude $C/rob_crusader_claude/references_hd $C/mm6_kni_codex/references_hd $N/xm1063 A
run $C/rob_brute_goblin_claude $C/rob_brute_goblin_claude/references_hd $C/mm7_m246_claude/references_hd $N/xm1073 A
run $C/rob_brute_goblin_claude $C/rob_brute_goblin_claude/references_hd/tier_b $C/mm7_m246_claude/references_hd $N/xm1074 B
run $C/rob_plate_woman_claude $C/rob_plate_woman_claude/references_hd $C/mm7_m230_claude/references_hd $N/xm1055 A
run $C/rob_plate_woman_claude $C/rob_plate_woman_claude/references_hd/tier_b $C/mm7_m230_claude/references_hd $N/xm1056 B
run $C/rob_plate_woman_claude $C/rob_plate_woman_claude/references_hd/tier_c $C/mm7_m230_claude/references_hd $N/xm1057 C
