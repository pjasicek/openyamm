# MM6 swordsman with cape (nobl) — Astra-built Blender model (started 2026-12-18)

Job: `astra_prompts/mm6/B01_mm6_nobl.md`; guide: `astra_prompts/ORCHESTRATOR.md`. Lead: Claude. Worker: Astra (`gpt-6.3-astra`, xhigh), one session.
In the game until the install: `mm6_nobl.glb`, Nobleman A/B/C, monsters 586-588.

| Step | State | Files |
|---|---|---|
| Backup of the installed model and binding | done | `work/before_install/` |
| Before shots | taken (close, fight, look), brightness measured | `review/ingame/before*/`, `before/luma.txt`, `review/inputs/luma_before.py` |
| MM9 donors | chosen: Attack = highwayman (arm, sword) + nobleman (body); Death = Lich King Death2; gaits, Hit, Standing = nobleman; skeleton = MM9 nobleman | `review/mm9_donors/*.png`, `review/inputs/donor_*.txt`, `motion_installed_and_donors.txt` |
| HD masters | all ten accepted by the lead; rulings where views differ in `MASTERS_READY` | `references_hd/`, `review/inputs/masters_*.png` |
| Brief | written | `BRIEF.md` |
| Astra stage 1 (model) | delivered 12-18 23:46; gates pass, lead asks for 18 corrections | `review/STAGE1_REPORT.md`, `lead_briefs/LEAD_REVIEW_S1.md` |
| Astra stage 1b + 2 (corrections, rig, clips) | delivered 12-19 00:41; the cut is right, but body jumps in Attack and Hit, stiff Death, hair edge | `review/STAGE1B_REPORT.md`, `review/STAGE2_REPORT.md`, `lead_briefs/LEAD_REVIEW_S2.md`, `review/inputs/lead_jumps.py` |
| Astra stage 2b | delivered 12-19 01:13; clips and body accepted, hair front to be rebuilt | `review/STAGE2B_REPORT.md`, `review/inputs/lead_s2b_jumps.txt`, `lead_briefs/LEAD_REVIEW_S2B.md` |
| Astra hair front + stage 3 (UVs, Meshy paint) | delivered 12-19 01:41, **20 credits used of 60**; 13 local corrections ordered | `review/STAGE3_REPORT.md`, `lead_briefs/LEAD_REVIEW_S3.md` |
| Astra stage 3b + 4 (colour corrections, LODs, export) | accepted, **installed 12-19 02:11** (body, sword, 3 rows in actors.yml); gait gate, validation, swordsman case pass | `review/STAGE4_REPORT.md`, `work/before_install/` (undo), `review/ingame/after*`, `lod2`, `lod3` |
| Astra stage 4b (maps only: face, gold, grain) | accepted, **final version installed 2026-12-19**; all 2,520 geometry, skin and clip buffers equal to stage 4 | `review/STAGE4B_REPORT.md`, `review/ingame/final*` |
| Astra stage 4c + 4d (leaner LOD1-3, user said ok; then the faces rebuilt) | **final, installed 2026-12-19**: body 11,950 / 3,848 / 1,520 / 1,100, shadows 11,950 / 3,600 / 1,400 / 1,100 (before: 5,041 / 2,341 / 1,283); gait gate, validation 1382/0, swordsman and every_binding cases pass | `review/STAGE4C_REPORT.md`, `review/STAGE4D_REPORT.md`, `review/ingame/done*`; undo: `work/before_lodcut/` |
| Known at LOD3 | forced close up, the collar shows a small orange spike on the capelet and the face is rough; not visible at 72 px | |
| Checks on the final files | gait gate (stage 4 file, same clips), model validation 1382/0, swordsman case pass | |
| Full actor suite (stage 4 geometry) | 191 passed, 2 failed, both known and not from this model: `every_map_loads_and_builds_its_actor_models` (107 MM9/Xeen/Hesper maps, no MM6-MM8 map), `hostile_actor_uses_long_party_acquisition_despite_short_relation` (monster 184) | |
| Left as is | in game: A tunic Y 77-79 (asked 84), greaves 87-88 (asked 104); cord not judged in motion; blade tip 37 m/s against the old clip's 87 | 20 of 60 Meshy credits; nothing committed; waiting for the user's verdict |

**Binding from the user:** blade from the concept drawing (narrow middle, small flare under the guard, broader diamond point); Attack timing with the
first 0.4 s twice as fast; MM9 clips as rig and motion donors, matched to the sprite's attack first (2026-12-18).

**Lead decisions (2026-12-18).** The prompt file named by the user (`A05_mm6_nobl.md`) does not exist; B01 is the noble. Old masters replaced: angry black-browed face, visible ears, no scabbard, plain second belt. The sprite's scabbard,
gold-lined tier-coloured sword belt and black-and-white cord come back. The sword is rebuilt in the same frame with the user's blade outline (his concept drawing is gone from disk; the outline is in `mm6_nobl_codex/scripts/sword_concept.py`).

Astra session id: `01a28b2e-77f5-7003-b657-3a5c6f3360a7`. PID file per round: `astra_s<n>.pid`.
