# MM7 human peasant woman in a laced dress (`mm7_m342`): Astra-built Blender model (started 2026-12-19)

Job: `../astra_prompts/mm7/A02_mm7_m342.md`, guide `../astra_prompts/ORCHESTRATOR.md`. Lead: Claude. Worker: Astra (`codex exec -m gpt-6.3-astra`, xhigh), one session for the whole model.
In the game until 2026-12-19: `mm7_m342.glb` (`mm7_m342_rework_codex/`, backup in `work/before_install/`); since then this project's `export/mm7_m342.glb`, Peasant Human1 FemaleA/B/C A/B/C, monsters 349-357, and Xeen's Alicia the Just, Camilla the Captured, Aretha the Helpless, Isabella the Victim.
Allowed without asking: up to 60 Meshy credits, install over `mm7_m342.glb` after the backup. Not allowed: commits, other models.

| Step | State | Files |
|---|---|---|
| 0 Look first | done: 9 MM7 rows, 4 Xeen rows (Alicia, Camilla, Aretha, Isabella); nine looks, fight, head turns, LOD2 shot in the game; luma per look; backup of GLB (SHA-256 `3d2d54a7...`) and 13 rows | `review/ingame/before*/`, `review/inputs/before_nine.png`, `before_faces.png`, `luma_before.txt`, `work/before_install/` |
| Native study | sheets of views, actions, walk, nine tiers | `review/inputs/native_*.png` |
| MM9 donors | chosen against the sprite (below) | `review/mm9_donors/pick_*.png`, `review/inputs/mm9_female_strength.txt`, `installed_strength.txt`, `gait_targets.txt` |
| 1 HD masters | existing ones accepted (body 00-04, head 06/07/09/10; 08 = 10 mirrored) with six rulings | `references_hd/`, `references_hd/MASTERS_READY` |
| 2 Brief | written | `BRIEF.md` |
| Astra stage 1 (model) | gates passed; body, dress, lacing, dagger accepted; hair wings, smirk, covered shoulders, faceted cloth, claw hands, boot tubes not (`lead_briefs/LEAD_REVIEW_S1.md`) | `work/mm7_m342_astra.blend`, `review/STAGE1_REPORT.md`, `review/gate.json`, `NOTES.md` |
| Astra stage 1b (model fixes) | **accepted** with two small fixes (shoulder caps, hairline) carried into stage 2; head IoU 06/07 waived (narrower hair is the lead's ruling) | `review/STAGE1B_REPORT.md`, `review/s1b/`, `lead_briefs/LEAD_REVIEW_S1B.md` |
| Astra stage 2 (fixes, rig, MM9 clips) | shoulders, crown, rig (116 joints), Standing, Walk2/Walking, Death, Dead, Fidget, donors **accepted**; side hair stretching in head turns, hairline slits, Hit without lean back, Jog elbows out not (`lead_briefs/LEAD_REVIEW_S2.md`). Strides proposed 1.28 / 1.799 | `review/STAGE2_REPORT.md`, `work/stage2.blend`, `review/*.png|mp4` |
| Astra stage 2b + UV half of stage 3 (no Meshy) | **accepted**: head-turn weights, look limits 45 / 20, Hit with lean back, Jog, all eight clips, body UVs (81.5 %), region mask; body geometry, rig, clips and body UVs frozen. Crown dome, ragged hairline, crevice above the left brow not (`lead_briefs/LEAD_REVIEW_S2B.md`) | `review/STAGE2B_REPORT.md`, `review/s2b/`, `work/uv.blend`, `requests/` |
| Astra stage 2c (body retexture submitted; hair fixes; head UVs again) | **accepted**: crown locks with parting, smooth hairline, crevice filled, head UVs 72.5 %, raw body paint (10 credits; one HTTP 403 moderation retry cost nothing). Paint fixes for stage 3: neckline brown, back lacing panel, gold mark (`lead_briefs/LEAD_REVIEW_S2C.md`) | `review/STAGE2C_REPORT.md`, `review/s2c/`, `textures/raw/` |
| Astra stages 3-4 (head retexture, paint fixes, nine looks, runtime GLB, LODs, viewer, candidate) | **accepted**: head paint first try (10 credits), neck seam 2.1 / 4.1 luma, nine looks within the brightness targets, LODs 11,996 / 5,200 / 2,400 / 1,218, viewer 320/320, candidate in game | `review/STAGE3_REPORT.md`, `review/STAGE4_REPORT.md`, `review/s3/`, `review/s4/`, `review/viewer/`, `export/mm7_m342.glb` |
| Install (lead, 2026-12-19) | `tools/install_model.py` (SHA-256 `3096f67e...`); 9 MM7 + 4 Xeen rows: strides 1.28 / 1.799, look 45 / 20 (`scripts/update_bindings.py`); validate-actor-models 0 refused (1382 descriptors); `mm6_mm7_mm8_actor_models_build_every_binding` passed; full actors suite 190 passed, 3 failed, all three failing before the install too (every_map_loads 107 MM9/Xeen/Hesper problems, hostile_actor_uses_long_party_acquisition, out05_event_clearance); after shots MM7 and Xeen X1 (Alicia, Camilla) | `review/ingame/after_*/`, `review/final/`, `review/actor_suite.log` |
| User review (2026-12-19) | "quality is fine, but looks like clay/wax": flat skin (body skin luma sd 5.3 vs 38 on m352), airbrushed face, flat normals (`review/wax/`, `review/inputs/wax_probe.py`) | `lead_briefs/LEAD_REVIEW_S5_WAX.md` |
| Astra stage 5 (textures only: occlusion, cavity, skin variation, pores; no Meshy) | **installed** 2026-12-19 (SHA-256 `2f4d3c67...`): body skin luma sd 5.3 -> 22.1, head 16.4 -> 22.5, head fine detail 2.68 -> 4.52, normals 0.9/1.2 -> 1.8/2.5; validate 0 refused, binding case passed. Neck, collarbones and chest clearly better; face only a little. **User: "yeah better" (accepted)** | `review/STAGE5_REPORT.md`, `review/s5/`, `review/final/wax_*.png` |
| Astra stage 6 (LOD0 reduction, user asked; fresh Astra session, the main thread was held by the Codex app) | **installed** 2026-12-19 (SHA-256 `ab889017...`): LOD0 11,996 -> 10,152 (-15.4 %), LODs 1-3 kept; Highwayman pose-aware `mpqem.py` + chart guard, exact vertices, no repaint; 9.9k pinched a sleeve; UV audit 0 LOD0 escapes, winding 0, validate 0 refused, binding case passed; lead pre-screen: same at game size, slightly more angular lower sleeve edge up close. Rollback `work/before_reduce/mm7_m342.glb` | `review/STAGE6_REPORT.md`, `review/s6/`, ledger `../REDUCTION_LEDGER.md` |

**Lead decisions (2026-12-19).** Rig: MM9 `peasantf1` (FHP names and skirt chains, as installed), at most 116 joints. Clips: Standing and Walk2/Walking `peasantf1`; Jog, Hit, Death, Fidget from
`peasanthof1` (Running, Hit, Death, Fidget: arms flung wide, falls on her back, hands wrung at the waist, as the sprite); second choices pf Wince2, pf Die1, pf Fidget3, ebora Running. Scale 102.77
stays. Brows follow the hair ramp at about 60 % value. Two dyed regions: dress and hair.

Astra session id: `01a28d6c-6aa6-7072-9f94-4e8396fced86`. PID file per round: `astra_s<n>.pid`. Meshy credits used: 20 of 60 (body 10, head 10; claim released).

## User points from the history (binding)

- 2026-10-20: feet on the floor, no floating; a natural walk ("walks very funny" was rejected).
- 2026-11-01: faces seamless, one skin tone across face, neck and hands in every look; hair not flat or smeared; eyes not blocky.


**LOD0 reduced on 2026-12-19 (stage 6).** A rebuild from `work/uv.blend` restores the 11,996-triangle mesh: re-run the stage 6 reduction (`review/STAGE6_REPORT.md`, `NOTES.md`).
