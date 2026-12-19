# MM7 human peasant man (`mm7_m352`): Astra-built Blender model (started 2026-12-18)

Job: `../astra_prompts/mm7/A01_mm7_m352.md`, guide `../astra_prompts/ORCHESTRATOR.md`. Lead: Claude. Worker: Astra (`codex exec -m gpt-6.3-astra`, xhigh), one session for the whole model.
In the game until the install: `mm7_m352.glb` (`mm7_m352_rework_codex/`), Peasant Human1 Male A/B/C x A/B/C, monsters 358-366, and Xeen's Rhett the Wimp.
Allowed without asking: up to 60 Meshy credits, install over `mm7_m352.glb` after the backup. Not allowed: commits, other models.

| Step | State | Files |
|---|---|---|
| 0 Look first | done: nine looks, fight and head turn in the game; backup of GLB and ten rows | `review/ingame/before*/`, `review/inputs/before_nine.png`, `work/before_install/` |
| MM9 donors | chosen against the sprite (below) | `review/mm9_donors/pick_*.png`, `review/inputs/mm9_civil_*`, `installed_strength.txt`, `gait_targets.txt` |
| Brightness of the old model in the game | measured for all nine looks; `python3 review/inputs/luma.py after` repeats it | `review/inputs/luma_before.txt` |
| 1 HD masters | existing ones accepted, left head view mirrored | `references_hd/`, `references_hd/MASTERS_READY` |
| 2 Brief | written | `BRIEF.md` |
| Astra stage 1 (model) | gates passed; body good, **head not accepted by the lead** (smirk, stare, strap of a beard, veil of hair) | `review/STAGE1_REPORT.md`, `lead_briefs/LEAD_REVIEW_S1.md` |
| Stage 1b + 2 (head, body fixes, rig, MM9 clips) | face, body, rig, Standing, Walking, Jog **accepted**; hair not | `review/STAGE1B_REPORT.md`, `review/STAGE2_REPORT.md`, `lead_briefs/LEAD_REVIEW_S2.md` |
| Stage 2b (hair, head turns, Hit, corpse, fists) | Hit, Death, corpse, head turns (45/20), crown of the hair **accepted**; hair ends and thumb not | `review/STAGE2B_REPORT.md`, `lead_briefs/LEAD_REVIEW_S2B.md` |
| Stage 2c (hair ends, thumb, UVs, region mask) | **accepted; geometry, rig, clips and UVs frozen** | `review/STAGE2C_REPORT.md`, `review/hair_masters.png`, `work/uv.blend`, `lead_briefs/LEAD_REVIEW_S2C.md` |
| Stage 3 + 4 (Meshy paint, nine looks, runtime candidate, LODs) | tunic, hair strands, clips, variants **accepted**; face paint, beard colours, shoes, ankles of LOD1/2 not | `review/STAGE3_REPORT.md`, `review/STAGE4_REPORT.md`, `lead_briefs/LEAD_REVIEW_S3.md`, first candidate in `work/candidate_v1/` |
| Stage 4b (face paint, beard colours, shoes, LODs) | accepted but for the head paint: scowls at game distance, grey beard rim (`LEAD_REVIEW_S4B.md`) | `review/STAGE4B_REPORT.md`, `review/ingame/cand2_*`; lead gait gate passed |
| Stage 4c (head paint, LOD2 armpit) | accepted but for the brows, now too thin and worried (`LEAD_REVIEW_S4C.md`) | `review/STAGE4C_REPORT.md`, `review/ingame/cand3_*` |
| Stage 4d (brows in two versions, A and B; no Meshy) | **B accepted** after both ran in the game; A kept as `work/candidate_v1/mm7_m352_v4A.glb` | `review/STAGE4D_REPORT.md`, `review/ingame/heads_four.png` (old, candidate 2 / A, B) |
| Astra stage 5 (installed B) | Graded head matches B. Refreshed six sheets, the textured turntable and the viewer. All 280 browser checks passed. | `textures/graded/`, `review/STAGE5_REPORT.md`, `review/Turntable.mp4`, `review/viewer/`, `review/s5/viewer_check.json` |
| Install | installed 2026-12-19: GLB with `tools/install_model.py`, nine MM7 rows and Rhett's row with `review/inputs/set_bindings.py --apply` (strides 1.25 / 1.833333, look 45 / 20); lead gait gate passed; not committed | `work/before_install/` holds the old GLB and rows |
| Checks after the install | nine looks, LOD1-3, flight, death, head turns and Rhett seen in the game; luma as in the candidate runs; validator: 1382 descriptors, 0 refused; full `actors` suite 190 passed, 3 failed: the same three, with the same map list, as the run of 2026-12-18 20:34 before the install (`../mm6_pmn2_astra/review/tests/regression_full.log`). Hit not seen clearly in the game | `review/ingame/after_*`, `before_after.png`, `review/inputs/luma_after.txt`, `review/validate_models.txt`, `review/regression_actors.txt` |
| LOD1 trim (user: "ok try lod1") | 4,626 -> 3,536 triangles, colour and shadow; no visible difference at the switch in the game; installed 2026-12-19 (source SHA-256 `50aaa70a29bd...`). The version before it: `work/candidate_v1/mm7_m352_v4B.glb` | `review/LOD1_TRIM_REPORT.md`, `review/lod1_trim.png`, `review/ingame/trim_close.png`, `trim_zoom.png`, `review/regression_actors_lod1.txt` |
| Test copy | `output/mm7_m352_candidate/` (hard-linked play root for `review/inputs/test_candidate.sh`); can be deleted | |

**Binding from the user (2026-12-18):** check MM9 for the best fitting donors for clips and rig before hand-made clips, Mixamo or library clips.

**Lead decisions (2026-12-18).** Rig: MM9 townsman `peasantm1`, with the installed names `B_Spine`, `B_Neck`, `B_Head`. Clips: Standing and Walking `peasantm1` (legs straightened, MM9 men crouch), Jog `nobleman` Running, Hit `nobleman` Hit,
Death `highwayman` Death2, Fidget library `fidget8` mirrored. Scale stays 105.74 (1.650 m standing). Brows take the beard's ramp. No attack clip: the sprite has none and the binding plays Walking.

Astra session id: `01a28b33-45a2-7a01-9324-6c81b06aa6ee`. PID file per round: `astra_s<n>.pid`. Meshy credits used: 20 of 60.
