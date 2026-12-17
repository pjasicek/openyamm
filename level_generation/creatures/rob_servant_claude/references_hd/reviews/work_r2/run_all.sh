#!/bin/bash
# Reviewer 2: run r2_check.py on every tier of the five R sets.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rob_servant_claude/references_hd/reviews/work_r2/r2_check.py
N=$C/rise_of_baa/native
run() { # project tierdir base native outname
    echo "######## $1 $2"
    python3 "$S" "$C/$1/references_hd/$2" "$C/$3/references_hd" "$N/$4" "$C/$1/references_hd/reviews/work_r2/$5"
}
run rob_servant_claude . mm7_m274_claude xm1094 tier_a
run rob_devotee_claude . mm6_sor1_codex xm1019 tier_a
run rob_prophet_claude . mm7_m174_claude xm1021 tier_a
run rob_recruit_claude . mm7_m226_claude xm1059 tier_a
run rob_recruit_claude tier_b mm7_m226_claude xm1058 tier_b
run rob_recruit_claude tier_c mm7_m226_claude xm1060 tier_c
run rob_crossbowman_claude . mm7_m154_claude xm1004 tier_a
run rob_crossbowman_claude tier_b mm7_m154_claude xm1005 tier_b
run rob_crossbowman_claude tier_c mm7_m154_claude xm1006 tier_c
