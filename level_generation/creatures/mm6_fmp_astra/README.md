# MM6 peasant woman with apron (fmp) — Astra-built Blender model (started 2026-12-18)

User request (2026-12-18): `astra_prompts/mm6/A01_mm6_fmp.md`, on the [Astra Blender route](../CLAUDE_ASTRA_BLENDER_ROUTE.md). Lead: Claude.
Worker: Astra (`gpt-6.3-astra`, xhigh), session 01a289a1-363e-79e1-b08b-fab63f1ddab9. PeasantF2 A/B/C, monsters 598–600; in the game until the install:
`mm6_fmp.glb` (`mm6_fmp_codex/`, reduced in `mm6_fmp_reduce_claude/`, Jog from `gait_rollout_20261031/h04/`).
Allowed without asking: up to 60 Meshy credits, install over `mm6_fmp.glb` after a backup. Not allowed: commits, other models.

| Step | State | Files |
|---|---|---|
| Before pictures | done | `review/ingame/before/`, `review/ingame/before_fight/` |
| HD masters | done, gated by the lead: body and head reused from `mm6_fmp_codex/` (its left/right names were swapped, corrected here); true profiles 08/10 and the stance 05 from Codex | `references_hd/` |
| Brief | written | `BRIEF.md` |
| Astra stage 1 (model) | gates passed; dress, apron and proportions good, head and shoulders not accepted by the lead | `lead_briefs/LEAD_REVIEW_S1.md`, `review/STAGE1_REPORT.md`, `review/s1/` |
| Stage 1b + stage 2 (head, shoulders, rig, clips) | gates passed; body, gaits, fall and apron accepted; head, head weights, elbows, strap line and corpse skirt not | `lead_briefs/LEAD_REVIEW_S2.md`, `review/STAGE1B_REPORT.md`, `review/STAGE2_REPORT.md`, `review/s1b/` |
| Stage 2b (last shape round) | head, body, rig and clips accepted by the lead 2026-12-18; small surface fixes in part A of the next brief | `lead_briefs/LEAD_REVIEW_S2B.md`, `review/STAGE2B_REPORT.md` |
| Stage 3 (UVs, Meshy, tiers) | UVs, masks, tiers accepted; paint not: the post-processing replaced the Meshy colour by formulas; 20 of 60 credits used | `lead_briefs/LEAD_REVIEW_S3.md`, `review/STAGE3_REPORT.md`, `review/s3/` |
| Stage 3b + 4 (paint from the draws, runtime GLB) | accepted by the lead 2026-12-18 for the game check; open: brows slope to the nose and look stern | `review/s3b/`, `review/STAGE4_REPORT.md`, `review/viewer/index.html`, `export/mm6_fmp_astra.glb` |
| Install | installed 2026-12-18 as `mm6_fmp.glb`; strides 1.07 / 1.46 in the three `actors.yml` rows; regression case updated (Jog for Run, new lengths) | old model and rows: `work/before_install/`; `review/lead_gait.txt` |
| In-game check | done 2026-12-18: shapes, motion, death, LODs good; brows, eyes, blouse, dress and apron C need colour | `review/ingame/after/`, `lod2/`, `lod3/`, `after_fight/`, `cmp_faces.png` |
| Build and actor suite | done 2026-12-18: build ok; own case and model validation pass on the final files; suite 191 passed, 2 failed: `every_map_loads_and_builds_its_actor_models` (107 MM9/Hesper/Xeen maps, no MM6 map) and `hostile_actor_uses_long_party_acquisition_despite_short_relation` (AI test) | |
| Head shape fix + colour round | done and reinstalled 2026-12-18: cheeks and jaw carried forward (user rejected the first head), brows, eyes, blouse, dress, apron C; in-game colours on target | `lead_briefs/LEAD_REVIEW_S4C.md`, `review/s4c/`, `review/ingame/after2/`, `after2_lod2/`, `after2_lod3/`, `after2_heads/`, `cmp_heads_new.png`, `cmp_before_after.png` |
| Lighter LOD2/LOD3 (user asked) | done and reinstalled 2026-12-18: 11,998 / 5,998 / 2,638 / 1,440 (was 3,358 / 2,038); LOD1 stays, lighter ones tear the shoulder strap at 450 px; LOD2 at 1,918 shows a wedge in the skirt. Previous files in `work/before_lod_cut/` | `scripts/reduce.py`, `review/ingame/cmp_lod_cut.png`, `cut_motion.png`, `cut_lod*/` |
| User review | open | |

Last decision: no Attack clip and no rolling pin (user, 2026-10-12); `Run` is dropped because nothing binds it; no loose temple strands.
