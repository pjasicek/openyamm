# MM6 Cleric of Baa with staff (cle) — Astra-built Blender model (started 2026-12-18)

Job: `../astra_prompts/mm6/A03_mm6_cle.md`, guide `../astra_prompts/ORCHESTRATOR.md`. Lead: Claude. Worker: Astra (`codex exec -m gpt-6.3-astra`, xhigh),
one session for the whole model. In the game until the install: `mm6_cle.glb` (`mm6_cle_claude/`, `mm6_cle_reduce_claude/`), Cleric A/B/C, monsters 490–492.

| Step | State | Files |
|---|---|---|
| 0 look first | done: `before` and `before_fight` shots, old GLBs and binding rows saved | `review/ingame/before*/`, `work/before_install/` |
| 1 HD masters | done: reused from `mm6_cle_claude/`; `02`–`04` corrected and accepted (the sprite's cloak is one piece at the back, no cape edge) | `references_hd/`, `CODEX_BRIEF_one_piece_cloak.md`, old ones in `superseded/` |
| 2 Brief | written | `BRIEF.md` |
| 3 Astra stage 1 (model) | gates passed; hands, hair, shoulders, cloak and boots sent back by the lead (`lead_briefs/LEAD_REVIEW_S1.md`) | `work/cle_astra.blend`, `review/STAGE1_REPORT.md` |
| Stage 1b fixes + stage 2 (rig, clips) | fist, shoulders, Attack, Cast, Hit accepted; rest in `lead_briefs/LEAD_REVIEW_S2.md` | `astra_run_s2.log`, `review/STAGE1B_REPORT.md`, `review/STAGE2_REPORT.md` |
| Stage 2b (hem, hair, right hand, walk, fall, corpse) | accepted by the lead, shape and clips final except two small moves in `lead_briefs/LEAD_BRIEF_S3.md` | `astra_run_s2b.log`, `review/STAGE2B_REPORT.md` |
| Astra stage 3 (UVs, Meshy, tiers) | accepted except seven local points (fist knuckles first) in `lead_briefs/LEAD_REVIEW_S3.md`; 20 credits used | `astra_run_s3.log`, `review/STAGE3_REPORT.md` |
| Stage 3 fixes + stage 4 (GLB, LODs, viewer) | accepted and **installed 2026-12-18** (body, new staff file, three rows in `actors.yml`); validation and the six cleric cases pass; colours in `lead_briefs/LEAD_REVIEW_S4.md` | `astra_run_s4.log`, `review/STAGE4_REPORT.md` |
| Stage 4b (gold, skin, hair, brows under the game's light; may reinstall the two files) | accepted and installed (body 09df5289, staff f77bac23) | `astra_run_s4b.log`, `review/STAGE4B_REPORT.md` |
| Stage 5 (arms and wrists, **user finding 2026-12-18**: Cast hand looks crooked, maybe the staff hand too) | accepted and installed (body 56c470ee, staff unchanged f77bac23); own wrist gate ok in all 18 arm/clip pairs | `lead_briefs/LEAD_REVIEW_S5_ARMS.md`, `scripts/lead_wrist_gate.py`, `review/s5/before/` |
| 6 Lighter far levels (user, 2026-12-18) | **installed** (body edc2e344, staff 41667b04): with staff LOD2 4,488 → 2,172, LOD3 2,584 → 1,174; LOD0, LOD1, clips and materials unchanged; rollback pair `work/s6/source.glb`, `work/s6/staff_now.glb` | `scripts/far6.py` (`final 0.20 0.10 0.10 0.05 800`), `staff6.py` (`0.22 0.21`), `far6_poses.py`, `far6_score.py`, `lod_gate.py s6`, `review/s6/` |
| Online viewer | https://claude.ai/artifact/1i2XXgk7r6ETCwsqdrHkh8 (private); rebuild with `scripts/lead_online_viewer.py`, upload new GLBs as assets, map them in `review/online_assets.json`, publish `manifest.online.json` as `manifest.json` | `review/viewer_online/` |

Astra session id: 01a289a2-d448-7e22-8fe9-1bc467942d83. No round is running; last PID file: `astra_s5.pid` (`astra_s<n>.pid` per round).

Decisions: one-piece cloak after the sprite; scale 110 and joint/clip/variant names stay; the staff gets a new file (`mm6_cle_staff_astra.glb`) because ten
Xeen rows use `mm6_cle_staff.glb`; Attack and Cast stay the library "Spell Cast" and its mirror.
