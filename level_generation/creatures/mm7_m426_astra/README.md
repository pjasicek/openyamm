# MM7 Warlock woman (m426) — Astra-built Blender model (started 2026-12-18)

Job: `../astra_prompts/mm7/B01_mm7_m426.md`, guide `../astra_prompts/ORCHESTRATOR.md`. Lead: Claude. Worker: Astra (`codex exec -m gpt-6.3-astra`, xhigh), one
session for the whole model. In the game until the install: `mm7_m426.glb` (`mm7_m426_claude/`, `_reduce_`, `_gait_h11_`, `_attacks_`), Warlock A/B/C, monsters 418–420.
Allowed without asking: up to 60 Meshy credits, install over `mm7_m426.glb` after a backup. Not allowed: commits, other models.

| Step | State | Files |
|---|---|---|
| 0 look first | done (2026-12-18): shots, gait targets, old motion strength, MM9 donor strips, backup of GLBs and rows | `review/ingame/before*/`, `review/inputs/`, `review/mm9_donors/`, `work/before_install/` |
| 1 HD masters | all ten accepted by the lead (2026-12-18); rulings where views differ are in the brief | `references_hd/`, `review/inputs/masters_*.png` |
| 2 Brief | written | `BRIEF.md` |
| 3 Astra stage 1 (model) | gates passed; layers and proportions good; hair, collar, chest, folds, feet, hands, wand not accepted by the lead (2026-12-18) | `review/STAGE1_REPORT.md`, `lead_briefs/LEAD_REVIEW_S1.md`, `review/inputs/s1_slices.txt` |
| Stage 1b (shape only, no rig) | accepted for rigging with seven small shape fixes (2026-12-19): collar humps, hair kink, hairline, chin and nose, bodice under the arm, hands, wand head | `review/STAGE1B_REPORT.md`, `lead_briefs/LEAD_REVIEW_S1B.md`, `review/inputs/s1b_slices.txt` |
| Those fixes and stage 2 (rig, clips) | rig, walk and timing good; strike arm, cast speed, fidget, death, jog, hit and gown bends sent back (2026-12-19) | `review/STAGE2_REPORT.md`, `lead_briefs/LEAD_REVIEW_S2.md`, `review/inputs/s2_pose.txt` |
| Stage 2b (motion and cloth) | accepted with five fixes (2026-12-19): wand length and height, one start pose, gown in the fall, brow dents and temples, grip | `review/STAGE2B_REPORT.md`, `lead_briefs/LEAD_BRIEF_S3.md`, `review/inputs/s2b_pose.txt` |
| Those fixes and stage 3 (UVs, Meshy, paint) | accepted with eleven fixes (2026-12-19): tiptoe at the strike, head 7 % too small, violet too pink, skirt folds, stepped gold edges, skin weave, behind the ears and others; **20 Meshy credits** | `review/STAGE3_REPORT.md`, `lead_briefs/LEAD_REVIEW_S3.md`, `review/inputs/s3_feet.txt` |
| Those fixes and stage 4 (runtime GLB, LODs) | gates passed, **installed 2026-12-19** with the new wand and the three rows; in the game LOD0, motion, fight and look are good, the faces of LOD1-3 are broken, skirts about 15 % too bright | `review/STAGE4_REPORT.md`, `lead_briefs/LEAD_REVIEW_S4.md`, `review/ingame/after*/`, `lod2/`, `lod3/` |
| Stage 5 (LOD faces, small paint) | **installed 2026-12-19**, checked in the game at every level, in the fight and looking; waiting for the user's verdict. Triangles 11,962 / 5,792 / 2,592 / 1,346; 20 Meshy credits in all | `review/STAGE5_REPORT.md`, `review/ingame/after5*/`, `before_after5.png`, `lodface5.png`, `review/inputs/s5_*.txt` |
| Stage 6 (lighter LOD2 and LOD3, asked by the user) | **installed 2026-12-19 07:51**, the current version. Body 11,962 / 5,792 / 2,500 / 1,014, wand 692 / 346 / 110 / 40; LOD0 and LOD1 unchanged. Going to 1,870 / 790 failed 145 and 100 of 180 views | `review/STAGE6_REPORT.md`, `review/s6/switch.png`, `review/ingame/mid_5_6.png`, `lods6.png`, `review/inputs/s6_*.txt`; stage 5 files in `work/stage5/` |

Decisions:
- **User (2026-12-18): use the MM9 Lich King for attack, cast and rig if he fits; other MM9 monsters (Ebora or others) for the walk and the rest.** He holds
  his staff in the RIGHT hand, she her wand in the LEFT: his clips are mirrored.
- **User (2026-11-12): no loose ring at the throat.** The chain bow lies flat on the skin.
- Gait targets at scale 109: walk authored 1.90 model units/s (1.47–2.45), run 3.79 (2.94–4.89).
- Donor picks (lead, 2026-12-18; `review/mm9_donors/pairings.png`): Attack = Lich King AttackMelee mirrored with the coil of his AttackRanged; Cast = his ResurrectSpell mirrored with
  Evil Sorcerer AttackRanged's gather (alone too weak); Hit = his Hit2 mirrored; Walking, Jog, Death = Ebora first, Evil Sorcerer second (her walk turns the shoulders only 21°, so
  it is auditioned against stronger ones); Fidget = Tryggva. Rig = Lich King's joint chain with the installed `B_*` names and a completed left hand.
- The wand gets a new file (`mm7_m426_wand_astra.glb`): Xeen's `xeen_m426.glb` rows use `mm7_m426_wand.glb`, which stays as it is.
- Xeen's body is its own copy (`xeen_m426.glb`) and is not touched by this job.

- Astra session id: `01a28b39-063c-72d2-9532-6ad696c65f62`. Later rounds: `scripts/lead_round.sh s2 lead_briefs/<file>.md <session id>` as one background command.

- In the game (Rec.709, clean boxes): skirt A 83.9, B 73.6, C 99.6 (targets 75-90, 60-75, 85-100; old model 104 / 90 / 116).
- Known and left: forced at 5 m, LOD3 (stage 6) has a smeared mouth, a rough belt and waist cords and dark bits at the hem; LOD2 is clean since stage 6. In play LOD2 starts below about 180 px and LOD3 below
  about 72 px of body height, where they are not visible.
- To go back: `work/before_install/` holds the old GLB, the old wand and the three old rows (install the GLB with `tools/install_model.py --world mm7 --name mm7_m426.glb`).
- Full actor suite after the final install (2026-12-19, `review/inputs/s5_regression_full.txt`): 190 passed, 3 failed, none from this model. The same three failed on 2026-12-18 before the first
  install (`mm6_pmn2_astra/review/tests/regression_full.log`): `every_map_loads...` (the same 107 MM9/Xeen/Hesper map problems), `hostile_actor_uses_long_party_acquisition...`
  (fails alone too) and `out05_event_clearance...` (fails in the suite, passes alone).
- The 03:50 install ran while other sessions' suites were loading maps and cost them 12-14 extra "missing texture" problems; their reruns gave 107 again. Install when no suite is running.
