RUN 2 completed and stopped.

Generated:

- [01_front.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_recruit_claude/references_hd/01_front.png) — IoU 0.935
- [02_back.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_recruit_claude/references_hd/02_back.png) — IoU 0.945
- [03_left.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_recruit_claude/references_hd/03_left.png) — IoU 0.935
- [04_right.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_recruit_claude/references_hd/04_right.png) — IoU 0.937
- [selected_views_review.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_recruit_claude/references_hd/selected_views_review.png)
- [generation_runs.json](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_recruit_claude/references_hd/generation_runs.json)

All raw returns are under `raw/run2_*`. Each selected PNG is byte-identical to its chosen raw return; alpha was not altered.

One corrective generation was used per view. None reached the required 0.95 alpha-IoU gate; the closer paint-correct draft was selected and the failures are recorded in the JSON.