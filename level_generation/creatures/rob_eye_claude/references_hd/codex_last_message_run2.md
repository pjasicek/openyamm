Completed RUN 2 tier A using built-in image generation:

- Generated `01_front.png`, `02_back.png`, `03_left.png`, and `04_right.png`
- Preserved selected returns byte-for-byte, including alpha
- Saved both attempts per view under `raw/run2_*`
- Appended prompts, hashes, selections, and IoU results to [generation_runs.json](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_eye_claude/references_hd/generation_runs.json)
- Built [selected_views_review.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_eye_claude/references_hd/selected_views_review.png)

Skipped: no Meshy, builds, fitting, resizing, or alpha cleanup.  
Risk: selected outline IoUs are 0.801–0.819; stalk removal and generator drift prevent the nominal 0.95 gate.