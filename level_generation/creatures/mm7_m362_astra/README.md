# MM7 human peasant man with vest and sword (`mm7_m362`): Astra-built Blender model (started 2026-12-19)

Job: `../astra_prompts/mm7/A04_mm7_m362.md`, guide `../astra_prompts/ORCHESTRATOR.md`. Lead: Claude. Worker: Astra (`codex exec -m gpt-6.3-astra`, xhigh), one session for the whole model.
In the game until the install: `mm7_m362.glb` (`mm7_m362_rework_codex/`), Peasant Human2 Male A/B/C x A/B/C, monsters 367-375 (Xeen street villagers inherit the MM7 descriptors).
Allowed without asking: up to 60 Meshy credits, install over `mm7_m362.glb` after the backup. Not allowed: commits, other models.

| Step | State | Files |
|---|---|---|
| 0 Look first | done: nine looks, fight and head turn in the game; brightness per look; backup of GLB and nine rows; gait targets | `review/ingame/before*/`, `review/inputs/luma_before.txt`, `work/before_install/`, `review/inputs/gait_targets.txt` |
| 1 HD masters | existing ones accepted (mm7_m362_claude), left head view mirrored, rulings written | `references_hd/`, `references_hd/MASTERS_READY` |
| 2 Brief | written | `BRIEF.md` |
| Astra stage 1 (model) | reviewed, superseded by Stage 1b | `review/STAGE1_REPORT.md`, `lead_briefs/LEAD_REVIEW_S1.md` |
| Astra stage 1b (model revision) | body accepted; head: small fixes in 2b (`lead_briefs/LEAD_REVIEW_S2.md`) | `work/mm7_m362_astra.blend`, `review/STAGE1B_REPORT.md`, `review/head_master_side.png` |
| Astra stage 2 (rig and clips) | accepted (Fidget = guard Fidget; strides 1.33 / 1.9433333) | `work/stage2.blend`, `review/STAGE2_REPORT.md`, `NOTES.md` |
| Astra 2b + 3 (head fixes, UVs, Meshy paint) | accepted; roll stripes to redraw (`lead_briefs/LEAD_REVIEW_S3.md`) | `review/STAGE3_REPORT.md`, `review/looks_70px.png`, `review/looks_body.png`, `work/painted.blend` |
| Astra stage 4 (runtime GLB, in-game measurement) | accepted: all nine looks inside the brightness targets in the game | `review/STAGE4_REPORT.md`, `export/mm7_m362_astra.glb`, `review/proposed_binding.yml`, `review/viewer/` |
| Install (lead, 2026-12-19) | installed over `mm7_m362.glb` (source sha256 03ba3699…); strides 1.33 / 1.9433333 in the nine `worlds/mm7/models/actors.yml` rows and the nine `engine/layers/rise_of_baa/actors.yml` rows (BaaInfected19-21); validator 1382 descriptors, 0 refused; after shots, LOD2, LOD3, fight and look taken; no m362 regression case exists; actor suite 190 passed, 3 failed, the same 3 as the mm6_dru1_astra runs at 08:09-08:38 before this install (MM9/Hesper/Xeen indoor maps without actor models, long acquisition range, out05 clearance) | `review/ingame/after_*`, `review/actor_suite.log`, `scripts/after_shots.sh`, `scripts/apply_binding.py` |
| Stage 5 (wax repair, textures only) | installed 2026-12-19 (source sha256 7f466e86…; stage 4 backup in `work/before_s5/`): AO + cavity, skin variation, pore and weave relief, local specular mask; textures only, bindings unchanged; validator 1382 descriptors, 0 refused; in-game candidate test passed all nine looks (`review/STAGE5_REPORT.md`) | `lead_briefs/LEAD_REVIEW_S5_WAX.md`, `scripts/launch_s5.sh` |
| Stage 6 (LOD0 reduction to about 8,500 tris) | installed 2026-12-19 (source sha256 6b3f4b37…; stage 5 backup in `work/before_s6/`): LOD0 11,998 → 8,912 (face front exact, hands 1,716 → 854, hair 1,848 → 1,080, belt 1,260 → 784); UV audit 0 escapes, all clip gates, nine looks in game, validator 0 refused. Shadow LOD0 still 11,998 (`review/STAGE6_REPORT.md`) | `lead_briefs/LEAD_REVIEW_S6_REDUCE.md`, `scripts/launch_s6.sh` |

**Binding user decisions (history):** "textures terrible on body and head"; no grey stubble patch round mouth and chin; one continuous skin tone, no seam at the neck; **no beard or moustache on any skin**; off-white undershirt in the chest opening.

Astra session id: `01a28d6c-5205-78d2-9706-a147bb6b7def`. PID file per round: `astra_s<n>.pid`. Meshy credits used: 20 of 60.

**Lead decisions (2026-12-19).** Rig: MM9 townsman `peasantm1` (as m352), keeping the installed names `Bip01 Spine1`, `Bip01 Neck`, `Bip01 Head`, `Belt hanger`. Scale stays 105.62 (1.70 m).
Clip donors, first choice (from m352's MM9 audition; this sprite's hit and death are the same moves): Standing and Walking `peasantm1`, Jog `nobleman` Running, Hit `nobleman` Hit, Death `highwayman` Death2.
Fidget differs from m352 (head turns to his left, left hand rests on the hilt): Astra auditions `nobleman` Fidget2, `highwayman` Fidget2, `clansoldier` Fidget and `guard` Fidget on his body.
Brows take the hair's ramp, darkened. No attack clip (binding plays Walking).
