# mm8_m436 (MM8 ogre villager): handoff

State 2026-12-28: **paused by the user during the reading step of the preparation round. Nothing has been made yet.** The pause is not a
rejection; the task stays as written: `../opus_wave/lead_messages/mm8_m436.md`, rules `../opus_wave/LEADI_NOTES.md`. Lead: lead I.

## Read so far

Fully: `LEADI_NOTES.md`, the task, `waves/RULES.md`, `BRIEF.md`, the brief `astra_prompts/mm8/D05_mm8_m436.md`, `ASTRA_TIPS.md`, `ASTRA_FIXES.md`, `BATCH2_NOTES.md` to `BATCH7_NOTES.md`,
`CLAUDE_TOUCHUP.md`, `motion_trace/README.md`, `HEAD_BOB.md`, `REVIEW_PANEL.md`, `PAINT_OVER_TEXTURING.md`, `ANIM_LIBRARY.md`, `lead_messages/ALL_dark_paint.md`.

Not read: `claude_shared/anim_library/donors/DONORS.md`, `lead_messages/mm8_m440.md`, `../mm8_m440_astra/CLAUDE_FIXES.md`, `REDUCTION_BRIEF.md`, `REDUCTION_BATCH4.md` (only before the reduction), and the README files
of the older projects of this model (`mm8_m436_lodrepair_claude/`, `mm8_m436_texpass_claude/`, `mm8_m436_reduce_claude/`, `mm8_m436_claude/`, `mm8_m436/`), where the user's earlier words stand.

A new worker has to read all of it again; this page does not replace it.

## On disk

- `review/lead_native/*.png` (12 sheets) and `review/lead_native/raw/m436sa{0..4}_{a,b,c}.png` (15 cut-out stand frames, 256 x 256): from the lead. File headers are valid; **not one picture has been opened by the worker yet**.
- `review/ingame/before/01-close.png`, `02-near.png`, `03-mid.png` with `tour.yml` and logs: the installed model in the game, from the lead. Not opened either.
- This file. No `scripts/`, `work/` or `README.md` yet, no script, mesh, master, film or half-written file. Nothing was written outside this folder.
- Installed model, read only: `assets_source/worlds/mm8/models/mm8_m436.glb`.
- Disk: 83 GB free on /home (98 % full). Codex pictures: 0. Meshy credits: 0. Heavy jobs run: none. No process left.

## Findings

None of my own: no measurement, no limb table, no donor filmed. The donor ideas are the lead's, from the task: `lomm/TROLL`, `lomm/ORC`, MM9 heavy villagers, local peasant set.

## Next steps (preparation round, no head, trunk or limbs until the lead passes on the findings of `mm6_ogr`)

1. Read the four unread pages above and the old READMEs: `grep -niE "user" level_generation/creatures/mm8_m436*/README.md`.
2. Open all sheets in `review/lead_native/` and `review/ingame/before/` at full size; write what makes him recognisable from 10 m, and the limb table from the raw frames (front and side, 16 to 20 places), into `README.md`.
3. Donor choices, light, from the repository root:
   `python3 level_generation/creatures/claude_shared/anim_library/rig_library.py find --rig TROLL` (also `ORC`; then `rigs --body biped`), and the sheets in `anim_library/rigs/sheets/`.
4. Then as in the task: new HD masters through `claude_shared/codex_slot.sh`; donor auditions on a stand-in body with the stoop; rig plan for sack and cloth; sack, stones, buckle and straps (detailed and game mesh); hair study;
   material briefs. Heavy jobs only as `opus_wave/wave_heavy.sh i <cap GB> <command>`.
5. End the round with a report of at most 30 lines and wait for the lead.
