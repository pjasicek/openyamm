# MM7 human peasant woman with veil (`mm7_m372`): Astra-built Blender model (started 2026-12-19)

Job: `../astra_prompts/mm7/A03_mm7_m372.md`, guide `../astra_prompts/ORCHESTRATOR.md`. Lead: Claude. Worker: Astra (`codex exec -m gpt-6.3-astra`, xhigh), one session for the whole model.
In the game since 2026-12-19: this model. Before it: `mm7_m372.glb` (`mm7_m372_rework_codex/`), Peasant Human2 FemaleA/B/C A/B/C, monsters 376-384, and Xeen's Princess Sheewana.
Allowed without asking: up to 60 Meshy credits, install over `mm7_m372.glb` after the backup. Not allowed: commits, other models.

| Step | State | Files |
|---|---|---|
| 0 Look first | done: six looks, fight and head turn in the game; backup of GLB (SHA-256 `29e7b325...`), nine MM7 rows and the Xeen row | `review/ingame/before_*/`, `work/before_install/` |
| Native sheets | standing, actions, six palettes, heads | `review/inputs/native_*.png` (`native_sheets.py`) |
| Brightness of the old model in the game | measured for all six looks; `python3 review/inputs/luma.py <prefix>` repeats it | `review/inputs/luma_before.txt` |
| 1 HD masters | existing ones accepted, left head view mirrored, rulings written | `references_hd/`, `references_hd/MASTERS_READY` |
| 2 Brief | written | `BRIEF.md` |
| Astra stage 1 (model) | gates passed; height, body, hands, shoes, cord **accepted**; face (smirk, too close to pfem), side hair, fringe, faceted beads, flat cowl, skirt without folds, stiff sleeve bells not | `work/mm7_m372_astra.blend`, `review/STAGE1_REPORT.md`, `lead_briefs/LEAD_REVIEW_S1.md` |
| Stage 1b + donor strips | mouth, jaw, side hair, neckline, sleeves, bead size **accepted**; eyes half closed, thin lips, fringe visor, gem beads, flat cowl rolls, faint skirt flutes not; donors chosen | `review/STAGE1B_REPORT.md`, `review/s2/donors.png`, `lead_briefs/LEAD_REVIEW_S1B.md` |
| Stage 1c fixes + stage 2 (rig, clips) | eyes, lips, fringe, cowl, flutes, rig, Standing, Walk2, Jog, Fidget, Death, Dead **accepted**; sleeve mouths facing the camera, weak Hit, 35° down look, short nose in profile not | `review/STAGE2_REPORT.md`, `review/s2/`, `work/rig.blend`, `lead_briefs/LEAD_REVIEW_S2.md` |
| Stage 2b fixes + stage 3 up to the Meshy submit | Hit, sleeves from the front, profile, look 20°, UVs, regions, ramps **accepted**; lining now shows from behind | `review/STAGE2B_REPORT.md`, `review/s3/`, `lead_briefs/LEAD_REVIEW_S2B.md` |
| Sleeve mouths to the floor + stage 3 (Meshy, paint, ramps) | sleeves, paint, six looks **accepted**; face reads older (eye bags, tan skin, green irises, heavy brows) | `review/STAGE3_REPORT.md`, `review/s3/`, `lead_briefs/LEAD_REVIEW_S3.md` |
| Face paint fixes + stage 4 (runtime GLB, LODs, viewer) | face, LODs, looks, clips, binding **accepted** in the game (candidate 1, private copy `output/mm7_m372_candidate/`); skin too dark (cheek 102-112) | `review/STAGE4_REPORT.md`, `review/s4/`, `review/ingame/cand1_*`, `lead_briefs/LEAD_REVIEW_S4.md` |
| Skin brightness (paint only) | skin x1.18; cheek luma in the game 120-131 (was 102-112), the rest unchanged; **accepted** (candidate 2) | `review/STAGE4B_REPORT.md`, `review/ingame/cand2_*`, `review/ingame/faces_cand2.png` |
| Install | installed 2026-12-19: GLB with `tools/install_model.py` (source SHA-256 `15eac0991e2f...`), nine MM7 rows and Sheewana's row with `review/inputs/set_bindings.py` (strides 1.35 / 1.597, look pitch 20); lead gait gate passed (`review/gait_gate_final.txt`); not committed | `work/before_install/` holds the old GLB, the rows and both whole actors.yml files |
| Checks after the install | nine looks, LOD2, LOD3, fall, chase, head turns and Princess Sheewana seen in the game; luma as candidate 2 (`review/inputs/luma_after.txt`); validator: 1382 descriptors, 0 refused; regression case passed; full `actors` suite 190 passed, 3 failed: the same three as the run just before the install (`../mm7_m342_astra/review/actor_suite.log`), none about this model | `review/ingame/after_*`, `review/ingame/after_sheet.png`, `review/validate_models.txt` |
| User report after the install: "hands bent the wrong way?" | wrists straight (-2° Standing, -6° walk, like the old model); the sleeve bell had folded into a flat panel, so from the side the sleeve ends at the wrist like a stump with the rim across it and the bell is gone | `review/hands/side_compare.png`, `review/hands/user_wrist_report.png`, `lead_briefs/LEAD_REVIEW_S5.md` |
| Stage 5: trumpet bell rebuilt | **rejected**: puffed upper sleeve, bare forearm, bell sticks out back like a fin, bell stretch 4.1/4.8 | `review/STAGE5_REPORT.md`, `review/s5/`, `lead_briefs/LEAD_REVIEW_S6.md` |
| Stage 6: hanging sleeve to the old model's outline (from 4B) | **accepted**: arm outline IoU 0.82-0.85 against the old model, bell point 442 mm below and 78 mm behind the wrist, lining a strip (front 28 %, sides 30-31 %), no rim over the wrist, frozen UVs and paint kept; candidate 3 seen in the game | `review/STAGE6_REPORT.md`, `review/s6/`, `review/ingame/cand3_*`, `review/ingame/sleeves_cand3.png` |
| Reinstall | 2026-12-19: stage 6 GLB with `tools/install_model.py` (source SHA-256 `1d6828a27386...`); the first install (4B) kept as `work/before_install/mm7_m372_install1_4B.glb`; bindings unchanged; gait gate passed; validator 1382 / 0 refused; regression case passed; six looks, Sheewana, fall and head turns seen in the game (`review/ingame/after2_sheet.png`); full `actors` suite 190 passed, 3 failed: the same three as before both installs, none about this model (`review/regression_actors_s6.txt`); not committed | |
| Test copy | `output/mm7_m372_candidate/` (hard-linked play root for `review/inputs/test_candidate.sh`); can be deleted | |

**Looks:** six, not nine. FemaleC (382-384) uses FemaleB's palettes 376-378 in the native data, so the binding maps them to `m372_ba`/`bb`/`bc`; six variants cover all nine monsters.

**Lead decisions (2026-12-19).** Skeleton: MM9 townswoman (`mm9_peasantf1`, pfem's library), with `B_Spine`, `B_Neck`, `B_Head` kept for the binding. Clips chosen from `review/s2/donors.png`: Standing, Walk2/Walking, Death, Dead `peasantf1`;
Jog `ebora` Running (flat feet); Hit `nobleman` Hit; Fidget `peasantf1` Conv1 mirrored with the hands put on the hips (no captured hands-on-hips clip exists). Head started from
pfem's accepted head and made into this woman. Scale 102.9 stays.

Astra session id: `01a28d6d-b258-7050-9476-fc645c12737d`. PID file per round: `astra_s<n>.pid`. Meshy credits used: 20 of 60.
