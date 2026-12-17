RUN 2 completed. **Three of four views passed the 0.95 alpha IoU gate.**

| View | Alpha IoU | Result |
|---|---:|---|
| Front | 0.9616 | Pass |
| Back | 0.9481 | Below gate |
| Left | 0.9639 | Pass |
| Right | 0.9573 | Pass |

The back correction scored 0.9325, so I retained the closer first draft.

All selected PNGs preserve their original generated alpha. The frozen 00 remains unchanged. Raw returns and built-in image generation prompts are recorded in [generation_runs.json](level_generation/creatures/rob_zombie_claude/references_hd/tier_b/generation_runs.json).

[Five-view review sheet](level_generation/creatures/rob_zombie_claude/references_hd/tier_b/selected_views_review.png)