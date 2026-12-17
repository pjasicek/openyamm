#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rob_servant_claude/references_hd/reviews/work_r3/r3_analyse.py
run() {
    echo "######## $1 $3 -> $4"
    python3 -I "$S" "$1" "$2" "$3" "$4"
}
run $C/rob_servant_claude/references_hd $C/mm7_m274_claude/references_hd xm1094 $C/rob_servant_claude/references_hd/reviews/work_r3/a
run $C/rob_devotee_claude/references_hd $C/mm6_sor1_codex/references_hd xm1019 $C/rob_devotee_claude/references_hd/reviews/work_r3/a
run $C/rob_prophet_claude/references_hd $C/mm7_m174_claude/references_hd xm1021 $C/rob_prophet_claude/references_hd/reviews/work_r3/a
run $C/rob_recruit_claude/references_hd $C/mm7_m226_claude/references_hd xm1059 $C/rob_recruit_claude/references_hd/reviews/work_r3/a
run $C/rob_recruit_claude/references_hd/tier_b $C/mm7_m226_claude/references_hd xm1058 $C/rob_recruit_claude/references_hd/reviews/work_r3/b
run $C/rob_recruit_claude/references_hd/tier_c $C/mm7_m226_claude/references_hd xm1060 $C/rob_recruit_claude/references_hd/reviews/work_r3/c
run $C/rob_crossbowman_claude/references_hd $C/mm7_m154_claude/references_hd xm1004 $C/rob_crossbowman_claude/references_hd/reviews/work_r3/a
run $C/rob_crossbowman_claude/references_hd/tier_b $C/mm7_m154_claude/references_hd xm1005 $C/rob_crossbowman_claude/references_hd/reviews/work_r3/b
run $C/rob_crossbowman_claude/references_hd/tier_c $C/mm7_m154_claude/references_hd xm1006 $C/rob_crossbowman_claude/references_hd/reviews/work_r3/c
