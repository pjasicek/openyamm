Generated RUN 2 outputs and review sheet in [tier_b](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude/references_hd/tier_b):

- `01_front.png`
- `02_back.png`
- `03_left.png`
- `04_right.png`
- `selected_views_review.png`
- Updated `generation_runs.json`
- Preserved both built-in image-generation returns per view under `raw/run2_*`

Each selected image is an unchanged RGBA return at 1536×1024. The single corrective regeneration was used for every view.

Important: none passed the required 0.95 fitted alpha-IoU gate. Selected fitted IoUs are:

- Front: 0.832568
- Back: 0.760530
- Left: 0.743862
- Right: 0.738990

These failures are recorded explicitly in `generation_runs.json`; no further regeneration or alpha manipulation was performed.