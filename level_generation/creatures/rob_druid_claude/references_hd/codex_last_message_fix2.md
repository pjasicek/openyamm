Completed the three pouch repairs using built-in image generation:

- [01_front.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd/raw/region_edit/01_front.png)
- [02_back.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd/raw/region_edit/02_back.png)
- [04_right.png](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd/raw/region_edit/04_right.png)

Raw returns are alongside them as `raw_*`. The prompt set requested region-only brown leather pouch restoration matching the three-quarter reference.

Validation: 1024×1536, no magenta remains, non-magenta RGB unchanged, and selected-return alpha preserved byte-for-byte. Updated [generation_runs.json](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd/generation_runs.json); JSON validation passes.