# MM6 sorcerer with staff (sor1) — Astra-built Blender model (started 2026-12-18)

Job: `../astra_prompts/mm6/A06_mm6_sor1.md`, guide `../astra_prompts/ORCHESTRATOR.md`. Lead: Claude. Worker: Astra (`codex exec -m gpt-6.3-astra`, xhigh), one session for the whole
model. In the game until the install: `mm6_sor1.glb` (`mm6_sor1_codex/`, `mm6_sor1_followup2_claude/`), Sorcerer A/B/C, monsters 631–633.

| Step | State | Files |
|---|---|---|
| 0 look first | done (2026-12-18): shots, brightness, gait targets, donor strips, backup of GLBs and rows | `review/ingame/before*/`, `review/inputs/`, `review/mm9_donors/`, `work/before_install/` |
| 1 HD masters | accepted by the lead (2026-12-18): heads reused from `mm6_sor1_codex/references_head/`; body views corrected towards the sprite (gathered sleeves, cloth wings with gold rim, grey-blue insert, navy trousers) | `references_hd/`, `review/inputs/masters_*.png`; old ones in `references_hd/superseded/` |
| 2 Brief | written | `BRIEF.md` |
| 3 Astra stage 1 (model) | sent back by the lead with 12 shape points (2026-12-18) | `review/STAGE1_REPORT.md`, `lead_briefs/LEAD_REVIEW_S1.md` |
| 3 Round s2: stage 1b + stage 2 (rig, clips) | reviewed 2026-12-19. Accepted: face, collar, wings, rig, Attack, Hit, Standing. Sent back: gaits (twice too fast), robe swelling, Cast, Strike, Death/Dead, Fidget, folds, hair, fingertips, staff head, belt | `work/s2/sor1_rig.blend`, `review/STAGE1B_REPORT.md`, `review/STAGE2_REPORT.md`, `lead_briefs/LEAD_REVIEW_S2.md` |
| 3 Round s2b: fixes + stage 3a (UVs, paint inputs) | accepted 2026-12-19 except three points: robe patches on the throat, Death kneels too long, Strike stands still overhead | `work/uv.blend`, `review/STAGE2B_REPORT.md`, `review/STAGE3A_REPORT.md`, `lead_briefs/LEAD_BRIEF_S3.md` |
| 3 Round s3: three fixes + stage 3 (Meshy, 20 of 60 credits used, workspace released) | accepted 2026-12-19 except nine points: blank face, wings flipping in Strike, skin outside the collar, throat line, folds, purple, staff head, bracers/belt, hand normals | `work/stage3.blend`, `textures/`, `review/STAGE3_REPORT.md`, `lead_briefs/LEAD_REVIEW_S3.md` |
| 3 Round s4: nine paint and wing fixes + stage 4 (runtime GLBs) | accepted 2026-12-19; installed as `mm6_sor1.glb` and the new `mm6_sor1_staff_astra.glb`, three rows in `actors.yml` (look ±40°, −8…+18°) | `export/`, `review/STAGE4_REPORT.md`, `review/ingame/after*/` |
| 4 Round s5: colours in the game (gold, skin, hair, shaft, collar corners) | accepted 2026-12-19, final pair installed (body `371b5af6…`, staff `93325a96…`) | `lead_briefs/LEAD_REVIEW_S4.md`, `review/STAGE4B_REPORT.md`, `review/s4b/` |
| 5 Lead's in-game checks on the final files | passed 2026-12-19: fight, Gharik's Forge, heights, every binding, validation of all worlds, gait | `review/ingame/after2/`, `final_fight/`, `forge/`, `logs/final_*.log` |
| 5 Full actor suite | 191 passed, 2 failed, neither from this model: `every_map_loads…` (107 problems in hesper, mm8, mm9, xeen; same counts in the mage's run of 2026-12-18) and `hostile_actor_uses_long…` (failed there too). The 14 extra mm6 lines of the first run were textures swapped by the reinstall; gone in the rerun with unchanged files | `review/ingame/logs/suite_actors.log`, `rerun_every_map.log`, `rerun_hostile.log` |
| 6 Round s6: dark inner robe panel behind the slit (user, 2026-12-19: "empty hole there?") | accepted and installed 2026-12-19 (source sha `756f1d15…`); 0 ground rays in the slit gate on all levels; lead checks on the installed file passed (validate, height, build, gait, shots from close up looking down in `review/ingame/after3_down/`); previous body `work/mm6_sor1_before_s6.glb` | `lead_briefs/LEAD_REVIEW_S5.md`, `review/slit/`, `astra_run_s6.log`, `review/STAGE6_REPORT.md` |

Decisions:
- **User (2026-12-18): the MM9 Lich King is the donor for animations and rig.** Attack = his AttackRanged (the sprite's raised left hand), new clip Strike = AttackMelee for the melee role, Cast = ResurrectSpell, Death = Death2.
- The staff gets a new file (`mm6_sor1_staff_astra.glb`): nine Xeen rows use `mm6_sor1_staff.glb` with their own body `xeen_sor1.glb`, which stays as it is.
- Gait targets (both rulesets): walk 1.95 m/s (1.51–2.51), run 3.89 (3.02–5.03) at scale 106.121.

- **Binding as installed (2026-12-19):** upper body `Bip01 Spine2` (keeps the robe chains out of the blend), look `Bip01 Neck` + `Bip01 Head` ±40° yaw, −8° to +18° pitch (beyond that the beard cuts the high collar), staff node `B_Staff`;
  Attack releases from the left palm at 0.75 s, Strike hits at 0.60, Cast releases from the staff head at 0.85; strides 1.56 / 2.28.
- **Strike is rare in play:** the three monsters' Attack 1 is a missile, so the engine falls back to the melee role only when they are blinded, silenced or in a dark grasp (`resolveAttackAbilityConstraints`).
- The old staff `mm6_sor1_staff.glb` must stay: Xeen and the Rise of Baa layer attach it. Old body, staff and rows: `work/before_install/`.
- Astra session id: `01a28b29-d480-7eb1-a3be-073669a132f9`. Later rounds: `scripts/lead_round.sh <round> lead_briefs/<file>.md <session id>` as one background command.
