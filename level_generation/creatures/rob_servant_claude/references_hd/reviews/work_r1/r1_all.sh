#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rob_servant_claude/references_hd/reviews/work_r1/r1_sheets.py
N=$C/rise_of_baa/native
run() { python3 "$S" "$1" "$2" "$3" "$4" "$5"; }
run $C/rob_servant_claude/references_hd $C/mm7_m274_claude/references_hd $N/xm1094 $C/rob_servant_claude/references_hd/reviews/work_r1 servant_A
run $C/rob_devotee_claude/references_hd $C/mm6_sor1_codex/references_hd $N/xm1019 $C/rob_devotee_claude/references_hd/reviews/work_r1 devotee_A
run $C/rob_prophet_claude/references_hd $C/mm7_m174_claude/references_hd $N/xm1021 $C/rob_prophet_claude/references_hd/reviews/work_r1 prophet_A
R=$C/rob_recruit_claude/references_hd
run $R $C/mm7_m226_claude/references_hd $N/xm1059 $R/reviews/work_r1 recruit_A
run $R/tier_b $C/mm7_m226_claude/references_hd $N/xm1058 $R/reviews/work_r1 recruit_B
run $R/tier_c $C/mm7_m226_claude/references_hd $N/xm1060 $R/reviews/work_r1 recruit_C
X=$C/rob_crossbowman_claude/references_hd
run $X $C/mm7_m154_claude/references_hd $N/xm1004 $X/reviews/work_r1 xbow_A
run $X/tier_b $C/mm7_m154_claude/references_hd $N/xm1005 $X/reviews/work_r1 xbow_B
run $X/tier_c $C/mm7_m154_claude/references_hd $N/xm1006 $X/reviews/work_r1 xbow_C
