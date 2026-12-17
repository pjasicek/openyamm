Run 2 is complete using built-in image generation.

- Generated [01_front.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_troglodyte_claude/references_hd/01_front.png), [02_back.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_troglodyte_claude/references_hd/02_back.png), [03_left.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_troglodyte_claude/references_hd/03_left.png), and [04_right.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_troglodyte_claude/references_hd/04_right.png).
- Alpha IoU: front `0.964`, back `0.955`, left `0.960`, right `0.935`.
- Raw returns are under [raw/](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_troglodyte_claude/references_hd/raw).
- Updated [generation_runs.json](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_troglodyte_claude/references_hd/generation_runs.json) and built [selected_views_review.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_troglodyte_claude/references_hd/selected_views_review.png).
- Selected files are byte-identical to their raw returns; no alpha processing was applied.

Skipped builds and Meshy as required. Risk: right view remains below the `0.95` gate; its permitted correction scored worse (`0.931`), so the closer first draft was retained.