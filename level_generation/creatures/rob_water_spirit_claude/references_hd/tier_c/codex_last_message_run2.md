RUN 2 completed using built-in image generation.

Created:

- [01_front.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude/references_hd/tier_c/01_front.png)
- [02_back.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude/references_hd/tier_c/02_back.png)
- [03_left.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude/references_hd/tier_c/03_left.png)
- [04_right.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude/references_hd/tier_c/04_right.png)
- [selected_views_review.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude/references_hd/tier_c/selected_views_review.png)
- Updated [generation_runs.json](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude/references_hd/tier_c/generation_runs.json)

All eight raw returns are under `raw/run2_*`. Selected files are byte-identical copies of their raw returns; alpha was not modified.

The one permitted correction per view was used. None reached the required 0.95 alpha-IoU gate; selected best fitted IoUs were:

- Front: 0.860
- Back: 0.751
- Left: 0.801
- Right: 0.728

This failure is recorded explicitly in `generation_runs.json`.