RUN 1c complete and stopped.

- Selected [run1c_01.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude/references_hd/tier_c/raw/run1c_01.png) over the correction: preserved-region alpha IoU `0.8334` vs `0.8308`.
- Installed as [00_three_quarter.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude/references_hd/tier_c/00_three_quarter.png).
- Recorded both raw returns and prompts in [generation_runs.json](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude/references_hd/tier_c/generation_runs.json).
- Verified 1536×1024 RGBA and identical selected/raw hashes. Generated alpha was unchanged.

Skipped: builds, Meshy, and runtime checks per brief.  
Risk: imagegen still redrew some locked silhouette; preserved-region IoU is `0.8334`, not pixel-exact.