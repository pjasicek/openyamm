# MM6 chain fighter with axe and shield (figc) — Astra-built Blender model (started 2026-12-18)

Prompt: `astra_prompts/mm6/A04_mm6_figc.md`; guide: `astra_prompts/ORCHESTRATOR.md`. Worker: Astra (`gpt-6.3-astra`, xhigh; session 01a289a0-9dab-7ff3-a036-45bfb18231c1). Lead: Claude.
In the game until the install: `mm6_figc.glb`, FighterChain A/B/C, monsters 535–537.

| Step | State | Files |
|---|---|---|
| Before shots | taken | `review/ingame/before/`, `review/ingame/before_fight/` |
| HD masters | all ten generated and accepted by the lead; rulings where views differ in `MASTERS_READY` | `references_hd/`, `CODEX_BRIEF.md`, `generation_runs_*.json` |
| Brief | written | `BRIEF.md` |
| Backup of the installed model and binding | done | `work/before_install/` |
| Astra stage 1 (model) | gates passed, not accepted as it is: `lead_briefs/LEAD_REVIEW_S1.md` | `work/figc_astra.blend`, `review/STAGE1_REPORT.md` |
| Stage 1b (fixes) + stage 2 (rig, clips) | accepted as a base; seven corrections in part A of `lead_briefs/LEAD_REVIEW_S2.md` | `review/STAGE1B_REPORT.md`, `review/STAGE2_REPORT.md` |
| Stage 2b (clip fixes) + stage 3 (UVs, Meshy, textures) | 2b accepted; stage 3 accepted as a base, nine paint corrections in part A of `lead_briefs/LEAD_REVIEW_S3.md`; 20 of 60 Meshy credits used | `review/STAGE2_REPORT.md`, `review/STAGE3_REPORT.md` |
| Stage 3b (paint) + stage 4 (runtime GLB) | accepted as a technical base; installed 2026-12-18 for the first look in the game (sha256 46205268d817…) | `review/STAGE4_REPORT.md`, `review/ingame/after*/` |
| Stage 4b (steel, mouth, trims, two tier colours) | accepted, installed 2026-12-18 (sha256 3ed0a5730ad0…), pictures in `review/ingame/after_4b/`, `after_fight_4b/`, `lod2_4b/`, `lod3_4b/` | `lead_briefs/LEAD_REVIEW_S4.md` |
| Stage 4c (shoulder steel only) | done, not installed on its own; goes in with stage 5, `lead_briefs/LEAD_REVIEW_S4B.md` | `astra_run_s6.log` |
| Stage 5 (arms joined to the body; fault reported by the user 2026-12-18) | arms accepted, plates rejected (they bend and shrank); installed for the time being (sha256 bc569dcd30f1…) | `lead_briefs/LEAD_REVIEW_S5_SHOULDER.md`, `review/STAGE5_REPORT.md` |
| Stage 5b (rigid plates in the 4c size) | accepted by the lead (bend 0.0 mm, 26.8 × 16.3 × 31.2 cm) | `lead_briefs/LEAD_REVIEW_S5B.md`, `review/STAGE5_REPORT.md` |
| Final (5b with a smaller LOD2, built by the lead) | **installed 2026-12-18, sha256 304a5d230b84…**, rejected by the user: plate floats, attack and death without energy | `export/mm6_figc_astra.glb`, `review/ingame/after_final/`, `lod2_final/`, `lod3_final/`, `after_fight_final/`, `review/final/` |
| Stage 6 (Attack, Death, Hit from the MM9 clan soldier; plate follows and sits on the arm) | **installed 2026-12-18** (a4a83518…, copy `work/s6_installed/`), all game checks passed | `review/STAGE6_REPORT.md`, `review/ingame/after_fight_s6/` |
| Stage 7 (walk, run, fidget from the clan soldier; swing without hesitation) | **installed 2026-12-18** (ed57abde…, copy `work/s7_installed/`), user: the axe cuts sideways and ends out to his right | `review/STAGE7_REPORT.md`, `review/ingame/after_fight_s7/` |
| Stage 8 (downward chop from the MM9 dwarf) | **installed 2026-12-18** (e8221956…, copy `work/s8_installed/`), all game checks passed, **accepted by the user 2026-12-19** | `review/STAGE8_REPORT.md`, `review/ingame/after_fight_s8/` |

**Binding from the user:** dull grey steel on every tier; keep the installed axe and shield (`mm6_figc_axe.glb`, `mm6_figc_shield.glb`);
never use the RelaxRunForward clip.

**Lead decisions (2026-12-18).** The old masters `03`/`04` were mirrored, and there were no true head profiles, so the set is made again. The
sprite wins over them on the sword (guard, grip, slanted scabbard), the lilac sash, the dark plate trims (a tier colour: olive, maroon, gold)
and the embroidered serpent emblem.

**Skin of the installed model in the game** (`before/01-close.png`, Rec.709 luma, for the stage 4 targets): face A 52, B 47, C 38 (saturation 0.53);
hands A 82, B 74, C 70 (0.41). The old face is darker than his hands; the new one should sit near the hands.

**User, 2026-12-18 (binding):** with the axe raised the arm was cut off from the body and the shoulder plate floated (`review/shoulder_fault/user_attack.png`). The lead had passed it: the
zero-penetration gate forbade the arm to touch the shoulder. Arms are joined to the torso in one surface; that gate does not apply at joints.

**Actor regression, full suite (2026-12-18, run while other sessions installed models and rebuilt the game): 172 passed, 21 failed, none from this model.**
18 cases, the fighter's own among them, stopped on one texture of `mm6_cle.glb` that another session was installing; `mm6_fmp` was being installed too. Rerun alone
afterwards: the fighter's case and the `mm6_fmp` case pass. Every-map case: 107 lines, all MM9, Xeen or Hesper, none MM6-MM8. `hostile_actor_uses_long_party_acquisition...`
fails again alone: it uses monster 184 and no model of this project, and the actor AI sources have uncommitted changes of other sessions. The other 17 were not rerun.
After the final install: validation and the two direct cases again.

**Stage 5 in the game (2026-12-18, `review/ingame/after_5/`, `after_fight_5/`, crops in `after_fight_5/raised_axe_crops.png`):** no gap between arm and chest in the raised-axe pictures. The kinked
plate edge is visible there too, so 5b is needed. Validation: 1382 descriptors on 420 models, 0 refused; the fighter's regression case passes. LOD2 and LOD3 were not captured for this version.

**Far LODs (user question, 2026-12-18):** LOD2 4,196 → 2,999 triangles (ladder 0.25/0.20). LOD3 stays at 2,399: at 1,500, 1,680 and 1,920 the sash vanishes, at 2,160 only 31 texels of it are left. This
replaces the LOD3 figure in `lead_briefs/LEAD_NOTE_5B_LODS.md`. Triangles now 11,998 / 5,998 / 2,999 / 2,399; before 6,797 / 3,610 / 1,693 / 843. Against 5b only LOD2, its shadow and its maps differ.

**Final checks (2026-12-18):** stage 4/5 gates with gait, reimport and contacts pass; all-worlds validation 1382 descriptors on 420 models, 0 refused; `mm6_fighter_chain` and
`mm6_mm7_mm8_actor_models_build_every_binding` pass. Wrist gate (`scripts/lead_wrist_gate.py`): Attack right up to 40.5° sideways after the blow (old model 74.5°), Hit left 35.3°, the guideline is 25°;
looked at in `review/final/wrists.png` and accepted. Not checked: frame rate with a crowd, Android. Meshy 20 of 60 credits. Nothing committed.
Rollback: `tools/install_model.py work/before_install/mm6_figc.glb --world mm6 --name mm6_figc.glb`.
