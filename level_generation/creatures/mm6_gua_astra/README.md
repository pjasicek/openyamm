# MM6 New Sorpigal guard (gua) — Astra-built Blender model (started 2026-12-18)

User request (2026-12-18): build the New Sorpigal guard on the [Astra Blender route](../CLAUDE_ASTRA_BLENDER_ROUTE.md),
as `mm6_pfem_astra/` was built; rig and clips from the MM9 GUARD skeleton, as the installed guard
(`mm6_gua_rebuild_claude/`) already uses. Worker: Astra (`codex exec -m gpt-6.3-astra`, reasoning xhigh). Lead: Claude.
Contract: drop-in for the installed `mm6_gua.glb` (Guard A/B/C binding, halberd on `Xbase`, clip names and durations of
`mm6_gua_actor_models_bind_new_sorpigal_guards`).

| Step | State | Files |
|---|---|---|
| HD masters | reused: the gated masters of `mm6_gua_claude` / `mm6_gua_rebuild_claude` (A-pose, closed grips, helmet turnaround). No hero shot: the standing pose comes from MM9's `stand`, and the image tool refused the halberd before | `references_hd/00`–`04`, `06`–`10`, `CODEX_BRIEF_body_and_head.md`, `generation_runs_*.json` |
| Brief | written | `BRIEF.md` |
| Astra stage 1 (model) | gates passed; lead review `lead_briefs/LEAD_REVIEW_S1.md` (session 01a28870-33b3-7490-85f9-93f0e099fdc3) | `work/stage1.blend`, `review/gate.json`, `review/STAGE1_REPORT.md`, `astra_run_s1.log` |
| Astra stage 1b fixes + stage 2 (rig, clips) | accepted by the lead, review `lead_briefs/LEAD_REVIEW_S2.md` | `work/stage2.blend`, `review/STAGE1B_REPORT.md`, `review/STAGE2_REPORT.md`, `review/s2/` |
| Astra stage 3 (UVs, Meshy, tiers) | 20/60 credits; lead review `lead_briefs/LEAD_REVIEW_S3.md` | `textures/`, `review/STAGE3_REPORT.md`, `review/s3/` |
| Astra stage 3 paint fixes + stage 4 (runtime GLB, LODs, viewer) | done; installed 2026-12-18 over `mm6_gua.glb` (user: fine in `assets_dev` for now), binding unchanged; old GLB in `work/before_install/` | `review/STAGE4_REPORT.md`, `export/mm6_gua_astra.glb`, `review/ingame/` (`scripts/lead_ingame.py`) |
| In-game fixes: mail brightness, far LOD speckle, halberd roll in Standing | **accepted by the lead and installed 2026-12-18** (gait gate passed on the installed source; chase run and fight filmed in the game) | `lead_briefs/LEAD_REVIEW_S4.md`, `review/STAGE4_REPORT.md` "In-game review fixes", `review/ingame/copper_0/`, `review/ingame/walk/` |
| Lighter distance levels (user, 2026-12-18) | **accepted by the lead and installed 2026-12-18**: 11,948 / 5,040 / 2,200 / 1,200 triangles (were 11,948 / 5,974 / 2,987 / 1,493), shadows the same; gait gate and actor case passed. Known and accepted: forced close up, LOD2 shows a small belt-colour smudge above the belt right of the buckle and LOD3 dark nicks at the sleeve ends; neither shows at the size the level is used | `lead_briefs/LEAD_BRIEF_LIGHT.md`, `review/LIGHT_LODS_REPORT.md`, `review/ingame/cmp_light_*.png`; previous GLB `work/before_light/` |
| Darker mail (user, 2026-12-26) | **installed**: `scripts/darken_mail.py` changes only the mail ramps (near-black gaps, glints kept, native hue; LOD2/3 scaled to LOD0's mean). It replaces the 58/52/40 luma targets of stage 4. Luma in the game A 42, B 45, C 38; native sprite 43, 48, 37. Not idempotent: run it on the earlier GLB, never on an already darkened one | `review/ingame/mail_dark/original_before_after.png`; previous source `work/mail_dark/mm6_gua.before.glb` |

Resume Astra with `codex exec resume <session> "<prompt>" -m gpt-6.3-astra -c model_reasoning_effort=xhigh
-c approval_policy=never -c sandbox_mode=danger-full-access` through `claude_shared/codex_slot.sh`.
