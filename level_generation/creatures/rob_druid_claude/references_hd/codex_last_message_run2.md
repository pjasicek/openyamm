Completed RUN 2 using built-in image generation:

- [01_front.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd/01_front.png) — alpha IoU 0.953
- [02_back.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd/02_back.png) — 0.955
- [03_left.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd/03_left.png) — 0.959
- [04_right.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd/04_right.png) — 0.962
- [selected_views_review.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd/selected_views_review.png)
- [generation_runs.json](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd/generation_runs.json)

Raw returns are preserved under `raw/run2_*`; native generated alpha was not modified.

Skipped builds and Meshy. Risk: front/right omit the small belt pouch—the front correction restored the forbidden red jewel, while the right correction was safety-rejected; both selected originals retain correct Tier A paint and pass the alpha gate.