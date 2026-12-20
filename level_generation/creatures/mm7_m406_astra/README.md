# MM7 town guard and swordsman (`mm7_m406`): Astra-built Blender model (started 2026-12-19)

Job: `../astra_prompts/mm7/A05_mm7_m406.md`, guide `../astra_prompts/ORCHESTRATOR.md`. Lead: Claude. Worker: Astra (`codex exec -m gpt-6.3-astra`, xhigh), one session for the whole model.
In the game until the install: `mm7_m406.glb` (`mm7_m406_rework_codex/`), Swordsman A/B/C, monsters 403-405 (67 placed by hand in 4 maps).
Allowed without asking: up to 60 Meshy credits, install over `mm7_m406.glb` after the backup. Not allowed: commits, other models.

| Step | State | Files |
|---|---|---|
| 0 Look first | done: three tiers close/near/mid, fight and death, line-up with the MM7 peasant man (358) in the game; backup of both GLBs and the three rows | `review/ingame/before*/`, `review/ingame/lineup_before/`, `work/before_install/` |
| Brightness of the old model in the game | measured; `python3 review/inputs/luma.py <run>` repeats it at the same camera | `review/inputs/luma_before.txt`, `review/ingame/before/luma_crops.png` |
| MM9 donors | chosen against the sprite (below) | `review/mm9_donors/*.png`, `review/inputs/motion_installed_and_donors.txt` |
| 1 HD masters | existing `mm7_m406_claude` masters accepted; left head view mirrored from the right profile | `references_hd/`, `review/inputs/copy_masters.py` |
| 2 Brief | written | `BRIEF.md` |
| Astra stage 1 (model) | delivered 09:11; gates pass. Kept: arms and armholes, helmet, grip, height. Sent back: flat tabard, tube coif, long narrow smirking face, tube greaves, dark gap bands, gauntlet plates | `review/STAGE1_REPORT.md`, `lead_briefs/LEAD_REVIEW_S1.md` |
| Astra stage 1b + 2 (corrections, rig, clips) | delivered 09:57. Accepted: body fixes, rig (94 joints), Standing, gaits, Hit, Death, Dead, Fidget, look limits 45/25/-18. Sent back: Attack wind-up sideways (needs clansoldier's overhead right arm), beard edge a straight line | `review/STAGE1B_REPORT.md`, `review/STAGE2_REPORT.md`, `lead_briefs/LEAD_REVIEW_S2.md` |
| Astra stage 2b + 3 (attack arm, beard, UVs, Meshy, tiers) | delivered 10:24, **20 of 60 credits**. Accepted: overhead Attack, beard, head paint, mail, tabard cloth, UVs frozen. Sent back: cell pattern on plate and glove leather, plastic knee gold, sawtooth hem | `review/STAGE2B_REPORT.md`, `review/STAGE3_REPORT.md`, `lead_briefs/LEAD_REVIEW_S3.md` |
| Astra stage 3b + 4 (paint fixes, hem, runtime GLB, LODs, in-game candidate) | delivered 10:57. Accepted: hem, gloves, LODs 11,688 / 4,998 / 2,020 / 1,202 (shadows the same), dyes, skin, face in the game. Sent back: plate steel flat plastic, knee brass flat yellow | `review/STAGE4_REPORT.md`, `review/ingame/s4review*/`, `lead_briefs/LEAD_REVIEW_S4.md` |
| Astra stage 4b (steel and brass maps only) | **accepted** 11:19: steel with the helmet's material and broad variation, brass knee Y 108-128; only nine maps changed | `review/STAGE4B_REPORT.md`, `review/s4b/*.png`, `review/ingame/s4bfinal*/` |
| Lead gait gate | passed on the final export (walk 1.70, jog 2.08, sprint 2.71; Standard and MAW windows; floor) | `review/gait_gate_lead.txt` |
| **Installed** 12:46 | `tools/install_model.py` → `assets_source/worlds/mm7/models/mm7_m406.glb` sha256 `fe3e8633…`; sword unchanged (`7c198a5a…`); Swordsman A/B/C rows: strides 1.70/2.08/2.71, look 45° / 25° / −18° (`review/inputs/set_bindings.py`). Old model and rows in `work/before_install/` | |
| After-install checks | validate 1382 descriptors 0 refused; `mm6_mm7_mm8_actor_models_build_every_binding` passed (647 / 0 failed); shots close, LOD2, LOD3, fight, look, lineup with the peasant. First fight/look/lineup try hit a concurrent install's cook (missing .oytex), rerun clean | `review/validate_models.txt`, `review/actor_suite.log`, `review/final/`, `review/ingame/after*` |

**Lead decisions (2026-12-19).**
- Skeleton and clips: MM9 town militiaman `dookmilitia` (`Bip01 *` names as the binding, fingers, skirt chains for the tabard). He carries his sword across the body like `m406sa*`.
  Standing `dookmilitia` Standing; Attack `dookmilitia` AttackMelee (overhead from the right shoulder, left arm out, as `m406aa-af`) with a forward step in the lower body;
  Fidget `dookmilitia` Taunt (sword raised, left arm flexed, as `m406fa-ff`); Hit `dookmilitia` Hit2; Death `dookmilitia` Death2 (on his back, as `m406d*`); Walking `dookmilitia` Walking with the trunk turn of
  `clansoldier` Walking; Jog, Running, Sprint from `clansoldier` / `dookmilitia` Running.
- The sword attachment `mm7_m406_sword.glb` stays unchanged: Rise of Baa's `rob_swordsman.glb` attaches the same file (`assets_dev/engine/layers/rise_of_baa/actors.yml`).
- Steel gauntlets as in the masters; skin clean (the sprite's blood stays only as a few old stains on the tabard's white half).
- Height: about 10 % taller than the MM7 peasant man to the helmet dome, as today (`review/ingame/lineup_before/02-near.png`); scale 119 stays.

Astra session id: `01a28d6e-6577-7a82-8fe1-2f7d28d428e9` (resume: `lead_briefs/run_astra.sh <round> "<prompt>" <id>`). PID file per round: `astra_s<n>.pid`. Meshy credits used: 20 of 60 (claim released).

## Eye fix after the user's review (2026-12-19 afternoon)

| Step | State | Files |
|---|---|---|
| User: eyes read as pale bands, pupils pushed sideways | Cause: stage 3 painted its own eyes into the openings (flat near-white almond, small iris at one end, mirror-gloss roughness) | `review/user/eyes_20261219.png`, `lead_briefs/LEAD_REVIEW_S5.md` |
| Astra stage 4c (head eye maps only) | accepted: centred irises 43 % of the opening, lid covers 22 %, shaded sclera 0.84× lid skin, lash lines, skin roughness; eye/cheek in game 0.93-1.16× (was up to 1.51×); only six head images changed | `review/STAGE4C_REPORT.md`, `review/s4c/` |
| Reinstalled 14:10 | source sha256 `b2e64041…`; binding unchanged; validate 1382 / 0 refused; `mm6_mm7_mm8_actor_models_build_every_binding` passed; close and look shots (first try met another session's cook again, rerun clean) | `review/ingame/after_eyes*/`, `review/final/head_closeup_3x_eyes.png` |

## LOD0 reduction and Attack arm (2026-12-19 afternoon)

| Step | State | Files |
|---|---|---|
| Astra stage 5: texture-aware MeshLab reduction (house route, `mm7_m406_reduce_claude/` scripts) | **accepted at 10,560** (−9.65 %; body 6,750, head 3,810, face 1,636); 0 UV escapes, motion p99 3.38 mm, all gates passed. The 9,454 / 8,670 / 8,530 trials broke greave rims and shin plates, failed the shape limit and had UV escapes. About 5,700 triangles sit in exactly kept parts (hands 1,596, helmet 1,484, face 1,636, knees 608, belt 384), so going lower needs remodelling, not reduction. LOD1-3 unchanged | `review/STAGE5_REPORT.md`, `review/s5/` |
| User: is the sword arm natural? Lead trace against the donor | No: the arm straightens forward with the blade upright before the blow, then the elbow folds to 42° and pulls the cut into the chest (donor ≥ 113°), dead stop, stiff left arm | `review/attack_lead/`, `review/inputs/arm_trace.py`, `attack_trace.py`, `lead_briefs/LEAD_REVIEW_S7.md` |
| Astra stage 5b (Attack only, on the stage 5 export) | **accepted**: one arc over the top, elbow 142° at impact and ≥ 131° after (was 91° → 42°), trunk turn 66.8° (was 94°), soft follow-through, left arm moves 19.6°; all contacts, grip, wrist and floor checks passed; lead trace confirms | `review/STAGE5B_REPORT.md`, `review/s5b/`, `review/attack_lead/s5b/` |
| **Reinstalled** 15:00 (stage 5 + 5b) | source sha256 `9efd41e3…`; binding unchanged; validate 1382 / 0 refused; `mm6_mm7_mm8_actor_models_build_every_binding` passed; in-game close and fight shots | `review/ingame/after_s5b*/`, `review/final/fight_s5b.png` |

## Shoulder fix after the user's review (stage 6, 2026-12-19)

The user's shot (`review/user/shoulder_20261219.png`): the sword shoulder balloons into a flat slab with a crease
in the Attack follow-through. The lead's measurements: hard single-bone weight seams at both shoulders (clavicle to
`R UpperArm_0`, triangles up to ×105 at Attack 0.85 s), clavicle weight 0.36-0.45 down to 0.6 of the upper arm
(donor 0 beyond 0.3), and the `UpperArm_0..3` helpers turning 116/90/50/17° against the arm. It was already there
at stage 4c. Brief: `lead_briefs/LEAD_REVIEW_S8.md`; tools: `review/inputs/stretch_spots.py`,
`cap_weights_side.py`, `helper_probe.py`, `shoulder_views.sh`; pictures: `review/shoulder_lead/`. Astra round `s6`.

Stage 6 accepted and installed (2026-12-19, sha256 `995786f4…`; previous `9efd41e3…` kept in
`work/before_s6/`). Lead re-measure at Attack 0.85 s: right shoulder > 2× 147 → 2 (peak ×105 → ×2.05), left
107 → 1; single-influence vertices 4,941 → 4,542. Only weights changed (clips, geometry, UVs, textures byte-equal).
Validate 1382 / 0 refused; regression case passed; in-game `review/ingame/after_s6*`, sheets
`review/final/fight_s6.png` and `fight_s6_followthrough_2x.png` (same moment as the user's shot).
