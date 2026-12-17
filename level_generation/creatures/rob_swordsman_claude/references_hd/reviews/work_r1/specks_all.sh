#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rob_swordsman_claude/references_hd/reviews/work_r1/specks.py
for d in rob_swordsman_claude/references_hd rob_swordsman_claude/references_hd/tier_b rob_crusader_claude/references_hd \
         rob_brute_goblin_claude/references_hd rob_brute_goblin_claude/references_hd/tier_b \
         rob_plate_woman_claude/references_hd rob_plate_woman_claude/references_hd/tier_b \
         rob_plate_woman_claude/references_hd/tier_c mm7_m406_claude/references_hd mm6_kni_codex/references_hd \
         mm7_m246_claude/references_hd mm7_m230_claude/references_hd; do
  proj=${d%%/*}
  case $proj in rob_*) out=$C/$proj/references_hd/reviews/work_r1/specks;; *) out=$C/rob_swordsman_claude/references_hd/reviews/work_r1/specks_base_$proj;; esac
  python3 -I $S $out $C/$d/0*.png
done
