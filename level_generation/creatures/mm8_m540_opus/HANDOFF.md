# mm8_m540 (MM8 ogre mage), hand-off, 28 December 2026

**Paused by the user (through lead I) during the reading, before any work on the character.** A pause, not a rejection: the task
`../opus_wave/lead_messages/mm8_m540.md` and `../opus_wave/LEADI_NOTES.md` stay as written. This is round 1, PREPARATION only.

## State

- **Made so far by the worker: nothing but this file.** No study, limb table, masters, donor films, rig, wand, briefs or scripts. No job was started, no Codex picture, 0 Meshy credits.
- On disk, all from the lead: `review/lead_native/` (12 sheets, `raw/` 15 stand frames: views 0-4, tiers a/b/c), `review/ingame/before*`, `review/lead_old/`.
  Checked only: no empty files, 125 MB. **I have not opened the pictures yet.**
- Installed, read only: `assets_source/worlds/mm8/models/mm8_m540.glb`, `mm8_m540_wand.glb`. Neither inspected.

## Read

- Fully: LEADI_NOTES, the task, waves/RULES, BRIEF, prompt D07, ASTRA_TIPS, ASTRA_FIXES, BATCH2 to BATCH7_NOTES, CLAUDE_TOUCHUP, motion_trace/README, HEAD_BOB, REVIEW_PANEL, PAINT_OVER_TEXTURING, ANIM_LIBRARY.
- **Only the first lines (output was cut off), read again:** `../claude_shared/anim_library/donors/DONORS.md`, `../opus_wave/lead_messages/ALL_dark_paint.md`, `../opus_wave/lead_messages/mm8_m440.md`, `../mm8_m440_astra/CLAUDE_FIXES.md`.
  Read them in pieces (`sed -n '1,60p'`): one tool result shows only about 30 KB.
- Not yet: `../mm8_m540_attacks_claude/README.md` (the task asks for it), the other `mm8_m540_*` READMEs, REDUCTION_BRIEF, REDUCTION_BATCH4 (only before the reduction).

## Findings

No measurements of my own. Donor ideas come from the task, nothing auditioned: `lomm/TITANGRAND` (staff in the right hand, cape), `lomm/ORC`, MM9 casters with a one-handed staff.
Cast and Attack need at least two donors each, better three, filmed beside the installed clip from the victim's eyes, three-quarter and side.

## Next steps

1. Finish the reading above. Then open every sheet in `review/lead_native/` at full size, `review/ingame/before/` and `review/lead_old/`. First commands:
   `sed -n '1,60p' level_generation/creatures/claude_shared/anim_library/donors/DONORS.md`
   `python3 level_generation/creatures/claude_shared/anim_library/rig_facts.py show lomm/TITANGRAND`
2. Study in `README.md` (ten lines: what makes him recognisable at 10 m), limb table from the raw frames, front and side, 16 to 20 places.
3. New HD masters through `claude_shared/codex_slot.sh`, correcting mantle, bib with open sides, collar, bone arm bands, mail skirt, face.
4. Donor auditions for all clips on a stand-in body of the measured proportions; clip names of the library only in `work/`.
5. Rig plan (cape 3 to 4 chains of 5 to 6 joints, collar, topknot), wand detailed and game mesh, parts that do not depend on the body, material briefs.
6. **No head, trunk or limbs** until the lead passes on the findings of `mm6_ogr`. Then on to STOP A.

Limits as in the start message: write only in this folder, heavy jobs only by `opus_wave/wave_heavy.sh i <cap GB> <command>` (few and short this round), temporary files in `work/`, no git writes,
nothing into `assets_dev` or `assets_source`, Meshy only as a fallback up to 60 credits, no further agents.
