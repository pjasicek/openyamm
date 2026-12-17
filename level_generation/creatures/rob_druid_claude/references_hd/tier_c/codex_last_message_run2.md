RUN 2 completed with built-in image generation:

- [01_front.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd/tier_c/01_front.png) — IoU 0.9253
- [02_back.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd/tier_c/02_back.png) — IoU 0.9402
- [03_left.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd/tier_c/03_left.png) — IoU 0.9203
- [04_right.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd/tier_c/04_right.png) — IoU 0.9381
- [selected_views_review.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd/tier_c/selected_views_review.png)
- [generation_runs.json](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd/tier_c/generation_runs.json)

Raw returns are preserved under `raw/run2_*`. Selected files are byte-identical copies with untouched generated alpha.

Skipped builds and further regeneration as instructed. Risk: all four selected views remain below Claude’s required 0.95 alpha-IoU gate.