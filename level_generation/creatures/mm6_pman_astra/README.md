# MM6 New Sorpigal male peasant (pman) — Astra-built Blender model (started 2026-12-18)

User request (2026-12-18): redo the male peasant on the [Astra Blender route](../CLAUDE_ASTRA_BLENDER_ROUTE.md), as
`mm6_pfem_astra/` and `mm6_gua_astra/`. Worker: Astra (`gpt-6.3-astra`, xhigh; session 01a28905-9f08-7780-b804-74b32a1fbcba). Lead: Claude. In the game until the install:
`mm6_pman_v2.glb` (`mm6_pman_claude_20261013/`), PeasantM1 A/B/C, monsters 607–609.

| Step | State | Files |
|---|---|---|
| HD masters | reused from `mm6_pman_v3_claude/` (body A-pose and head turnaround), checked by the lead | `references_hd/` |
| Brief | written | `BRIEF.md` |
| Astra stage 1 (model) | gates passed; body good, head not accepted by the lead (`lead_briefs/LEAD_REVIEW_S1.md`) | `review/STAGE1_REPORT.md`, `review/s1/`, `NOTES.md` |
| Stage 1b + stage 2 (head, body fixes, rig, clips) | accepted except the points in `lead_briefs/LEAD_REVIEW_S2.md` | `review/STAGE1B_REPORT.md`, `review/STAGE2_REPORT.md`, `work/stage2.blend` |
| Stage 2b (jaw, nape hair, shoulders, hands, corpse) | accepted by the lead; geometry, weights and clips frozen | `review/STAGE2B_REPORT.md`, `work/stage2.blend` |
| Astra stage 3 (UVs, Meshy, tiers) | accepted with paint fixes (hair, skin, jaw, brows, trousers); 20/60 credits | `review/STAGE3_REPORT.md`, `review/s3/`, `lead_briefs/LEAD_REVIEW_S3.md` |
| Astra paint fixes + stage 4 (runtime GLB, LODs, viewer) | accepted and installed 2026-12-18 over `mm6_pman_v2.glb` (old one in `work/before_install/`), `actors.yml` rebound; in-game shots in `review/ingame/` | [report](review/STAGE4_REPORT.md), [viewer](review/viewer/index.html), `export/mm6_pman_astra.glb` |
| Stage 4b (skin, hair, tunic colours measured in the game) | **accepted and installed 2026-12-18** (source sha256 `83592054…`); all in-game targets met | `lead_briefs/LEAD_REVIEW_S4.md`, `review/STAGE4_REPORT.md` part C, `review/ingame/after2*/`, `review/ingame/cmp_faces2.png` |
| Stage 5 (rigid head, twist in the neck; user report 2026-12-18) | **accepted and installed 2026-12-18** (source sha256 `baf8c982…`, stage 4b copy in `work/before_s5/`). The lead's 1.6x neck stretch gate cannot be met with this collar, so `actors.yml` limits the look to 45° yaw and 20° pitch (was 60/35) | `lead_briefs/LEAD_REVIEW_S5.md`, `review/STAGE4_REPORT.md` part D, `review/look/limits_45_20.png`, `review/ingame/s5_look2/` |
| Stage 6 (lighter LOD1-LOD3, user request 2026-12-18) | **accepted and installed 2026-12-18** (source sha256 `ebd6a95c…`, stage 5 copy in `work/before_s6/`): LOD0 11,998 unchanged, LOD1 4,500, LOD2 1,900, LOD3 1,000 | `lead_briefs/LEAD_BRIEF_S6.md`, `review/STAGE4_REPORT.md` part E, `review/lods/light_final_*.png`, `review/ingame/s6*/`, `cmp_s6.png` |
