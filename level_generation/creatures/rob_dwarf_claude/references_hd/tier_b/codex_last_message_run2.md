RUN 2 complete for Dwarf Raider tier B.

- Generated and selected [01_front.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_dwarf_claude/references_hd/tier_b/01_front.png), `02_back.png`, `03_left.png`, and `04_right.png`.
- Alpha IoU: 0.957, 0.964, 0.957, 0.964 respectively.
- Raw byte-identical returns saved under `raw/run2_*`.
- Updated [generation_runs.json](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_dwarf_claude/references_hd/tier_b/generation_runs.json).
- Built [selected_views_review.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_dwarf_claude/references_hd/tier_b/selected_views_review.png).
- No corrective regenerations were needed; generated alpha channels remain unchanged.

Skipped Meshy and builds as required. Residual risk: alpha IoU passes the gate, though individual boundary deviations reach 19 px.