Saved all four selected outputs and eight raw drafts under [region_edit](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_dwarf_claude/references_hd/tier_c/raw/region_edit). Updated [generation_runs.json](/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_dwarf_claude/references_hd/tier_c/generation_runs.json).

Validation:

- 1024×1536 RGBA PNGs
- Zero exact magenta pixels
- Returned alpha preserved unchanged
- JSON valid

Limitation: both allowed generations re-rendered pixels outside the marked regions and added opaque backdrops. The selected corrective drafts are the closer results, but they do not meet exact region-only preservation.