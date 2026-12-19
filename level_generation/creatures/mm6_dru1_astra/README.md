# MM6 druidess (dru1) — Astra-built Blender model (started 2026-12-18)

Job: [`astra_prompts/mm6/A05_mm6_dru1.md`](../astra_prompts/mm6/A05_mm6_dru1.md) on the [Astra Blender route](../CLAUDE_ASTRA_BLENDER_ROUTE.md). Lead: Claude. Worker: Astra
(`gpt-6.3-astra`, xhigh), one session. Druidess A/B/C, monsters 517-519, also `Xeen Druidess`. In the game until the install: `mm6_dru1.glb` (`mm6_dru1_claude/` and followers).
Allowed without asking: up to 60 Meshy credits, install over `mm6_dru1.glb` after a backup. Not allowed: commits, other models.

| Step | State | Files |
|---|---|---|
| Before pictures | done 2026-12-18 | `review/ingame/before/`, `before_fight/`, `before_look/`; colours `before/luma.txt` by `review/inputs/luma.py` |
| HD masters | reused from `mm6_dru1_claude/`, gated by the lead | `references_hd/` |
| Motion donors | MM9 clips measured and rendered | `review/mm9_donors/*.png`, `review/inputs/mm9_donor_scan.txt`, `motion_installed.txt` |
| Brief | written | `BRIEF.md` |
| Astra stage 1 (model) | reviewed, not accepted: jaw, hair, hood, cloak seat, shoulders, fingers | `review/STAGE1_REPORT.md`, `lead_briefs/LEAD_REVIEW_S1.md` |
| Astra stage 1b (model fixes) + 2a (Attack/Cast donor audition) | reviewed: face, hair, bodice accepted; Evil Sorcerer chosen for both; boots, cloak seat, hood rim, hairline go to 1c | `review/STAGE1B_REPORT.md`, `review/audition/`, `lead_briefs/LEAD_REVIEW_S1B.md` |
| Astra stage 1c (last shape points) + 2 (rig, all clips) | reviewed: Attack, Cast, Hit, Walking, Jog, face, boots accepted; hair front, hood corner, Standing, Death, Fidget go to 2b | `review/STAGE2_REPORT.md`, `review/s2/`, `review/lead_s2/`, `lead_briefs/LEAD_REVIEW_S2.md` |
| Astra round 2b + stage 3a (UVs, paint inputs, no Meshy) | reviewed: all clips, body, body UVs frozen; front hair and cloak edge go to 2c | `review/STAGE3A_REPORT.md`, `review/s2b/`, `review/s3a/`, `lead_briefs/LEAD_REVIEW_S3A.md` |
| Astra round 2c (front hair, cloak edge) + stage 3 body paint (10 credits) | reviewed: hair construction, cloak edge, tier hues accepted; paint too flat, hair ends go to 3b | `review/STAGE3_BODY_REPORT.md`, `review/s2c/`, `review/s3/`, `lead_briefs/LEAD_REVIEW_S3B.md` |
| Astra round 3b (body paint contrast, hair ends, head paint 10 credits, LOD0 candidate) | reviewed: accepted but for a small paint list; 20 of 60 credits; gait gate PASSED on the candidate | `review/STAGE3_REPORT.md`, `review/s3b/`, `review/lead_s3b/`, `lead_briefs/LEAD_REVIEW_S3C.md` |
| Astra round 3c + stage 4 (paint list, runtime GLB, LODs, viewer) | done, gait gate PASSED, 20 of 60 credits, workspace released | `review/STAGE4_REPORT.md`, `review/s3c/`, `review/lods/`, `export/mm6_dru1_astra.glb` |
| Installed v1 2026-12-19 | source GLB + MM6 A/B/C + Xeen Druidess rows; all models validate, own case PASS, gait PASSED; accepted but for cloak folds, leather and hair hue, mouth corners | old files in `work/before_install/`; pictures `review/ingame/after*`, `lod2`, `lod3`, `xeen`, `cmp_*.png`; logs `review/ingame/logs/` |
| Full actor suite on v1 (2026-12-19) | 190 passed, 3 failed: `every_map_loads...` (119 map problems, none in her files: 107 as in pmn2's run of 2026-12-18, plus 12 for one texture of `mm7_m426`, which another session installed at 03:50 while the suite ran; the file is there now), `hostile_actor_uses_long...` (both known before), `out05_event_clearance...` (MM8; passes alone, same flake as in pmn2's README) | `review/ingame/logs/suite_actors.log`, `out05_alone.log` |
| Astra round 4b (cloak folds, colour) = v2, installed 2026-12-19 | accepted in the game but for dark dots on the cloak edge and the LOD3 hairline; validate 0 refused, own case PASS, map test back to 107 known problems | `review/s4b/`, `review/ingame/*_v2*`, `logs/*_v2.log` |
| Astra round 4c (dots, LOD3 hairline) = v3, installed 2026-12-19 | dots and hairline accepted; validate 0 refused, own case PASS; new fault: saw-tooth shading on the rolled cloak edge | `review/s4c/`, `review/ingame/*_v3*`, `logs/*_v3.log` |
| Astra round 4d (smooth roll) = v4, installed 2026-12-19 | edge clean in the game, validate 0 refused, own case PASS, gait gate PASSED | `review/s4d/`, `review/ingame/*_v4*`, `logs/*_v4.log` |
| Full actor suite on v4 (2026-12-19) | 190 passed, the same 3 failed as on v1; map problems back to the 107 known ones | `review/ingame/logs/suite_actors_v4.log` |
| **User's verdict on v4** (2026-12-19) | not accepted: elbows look misaligned, chin and mouth weak beside the New Sorpigal peasant woman, chest flat | `review/lead_s5/` |
| Astra round 5a (shape on v4, not installed) | arms, elbows, bracers accepted; face (muzzle, short and round) and chest (hidden by too long hair, flat from the front) not | `review/STAGE5_REPORT.md`, `review/s5a/`, `review/lead_s5/lead_5a.png`, `work/s5a/candidate.glb` |
| Astra round 5b | stopped by the lead after a minute, nothing built, no credits: the user saw the 5a face and said "this is not good, the new sorpigal female peasant was much better" | `lead_briefs/LEAD_REVIEW_S5B.md` (section 2 still valid), `review/lead_s5/user_5a_face.png` |
| Astra round 5c = v5, installed 2026-12-19 | pfem's face transplanted and made hers, front hair 65-71 mm shorter, chest reads from the front; shape accepted; validate 0 refused, own case PASS, gait PASSED; seams in hair paint, under the chin and on the forehead left | `review/s5c/`, `review/ingame/*_v5*`, `logs/*_v5.log` |
| Astra round 5d = v6, installed 2026-12-19 | all five seams gone in the game, 0 credits; validate 0 refused, own case PASS, gait PASSED; far faces (LOD2/3) worse than v5 | `review/s5d/`, `review/ingame/*_v6*`, `logs/*_v6.log` |
| Astra round 5e = v7, installed 2026-12-19 | LOD2/3 faces rebuilt and baked from LOD0 (2,658 / 1,546 triangles), LOD0/1 and clips byte-identical to v6; validate 0 refused, own case PASS, gait PASSED; full actor suite run on v6 (190 passed, the same 3 failures as v4), not repeated on v7; left: a dark notch in one lock at LOD3, only visible when forced close | `review/s5e/`, `review/ingame/*_v7*`, `logs/*_v7.log`, `logs/suite_actors_v6.log` |
| User's verdict on v7 | open; 20 of 60 Meshy credits used; nothing committed | |
| Lead round 6 (far trim) = **v8, installed 2026-12-19, current** | LOD2 2,658 -> 2,418, LOD3 1,546 -> 1,308 (cloak and body only; far heads, LOD0/1, clips byte-identical to v7); no limb or leg contacts v7 lacks, 0 texture-chart escapes, deviation at most about one pixel at the switch distance; winding 0, shadow leaks as v7, gait PASSED, validate 0 refused, own case PASS; 0 credits | `review/s6/README.md`, `review/ingame/*_v8`, `review/ingame/cmp_*_v7_v8.png` |

- Astra session id: `01a28b28-a124-7cb2-9c57-3a46ca0288e4`. Meshy: 20 of 60 credits.
- Last decision: the **user** (2026-12-18) proposed MM9's Grand Evil Sorcerer as her motion donor and asked to check other MM9 models too. That replaces the older choice of library clips
  for Attack and Cast. First choices: Evil Sorcerer for Attack, Cast, Hit, Fidget, Standing; Ebora for the gaits (upright, a woman's walk); Lich Death2 for the fall (lands face down, as the sprite).
- She has loose hair, not braids (sprite and masters), although the job text says braids.

- Decided by the lead for the install: look limits 45° yaw / 20° pitch; strides 1.22 / 2.17 m; impacts Attack 0.700 s, Cast 0.833 s (gait gate passed on `work/stage2_candidate.glb`).
