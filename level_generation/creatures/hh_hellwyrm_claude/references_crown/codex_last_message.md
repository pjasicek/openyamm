Created the five crown references with the built-in image generator:

- [00_three_quarter.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_hellwyrm_claude/references_crown/00_three_quarter.png)
- [01_front.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_hellwyrm_claude/references_crown/01_front.png)
- [02_back.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_hellwyrm_claude/references_crown/02_back.png)
- [03_left.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_hellwyrm_claude/references_crown/03_left.png)
- [04_right.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_hellwyrm_claude/references_crown/04_right.png)
- [selected_views_review.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_hellwyrm_claude/references_crown/selected_views_review.png)
- [generation_runs.json](/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_hellwyrm_claude/references_crown/generation_runs.json)

All five deliverables are 1024×1024 RGBA PNGs with transparent corners. Prompts, hashes, selections, and the superseded primary run are recorded in the ledger. No builds or Meshy calls were made.

Skipped: 3D fit/runtime checks, outside the image-only scope.  
Risk: the generator returned native 1254×1254 files, so selected images were downsampled once to 1024×1024; this deviation is recorded.