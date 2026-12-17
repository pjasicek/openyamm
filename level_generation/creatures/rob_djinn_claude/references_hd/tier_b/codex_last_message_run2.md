**Tier B Run 2 complete.** All four selected views pass the 0.95 alpha IoU gate.

| View | Alpha IoU |
|---|---:|
| 01_front | 0.9759 |
| 02_back | 0.9792 |
| 03_left | 0.9731 |
| 04_right | 0.9694 |

[Five-view review](level_generation/creatures/rob_djinn_claude/references_hd/tier_b/selected_views_review.png) · [Generation records and prompts](level_generation/creatures/rob_djinn_claude/references_hd/tier_b/generation_runs.json)

All selected PNGs preserve the built-in generator’s original alpha. The frozen `00` remains unchanged. One corrective regeneration was used for `03_left`.

**Orientation discrepancy:** The supplied base masters face image right for `03` and image left for `04`. I preserved their actual orientations and silhouettes. Minor outline deviations remain within the gate tolerance.