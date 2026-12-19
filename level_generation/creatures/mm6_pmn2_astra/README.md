# MM6 mage with staff (pmn2) — Astra-built Blender model (started 2026-12-18)

Job: [`astra_prompts/mm6/A02_mm6_pmn2.md`](../astra_prompts/mm6/A02_mm6_pmn2.md) on the
[Astra Blender route](../CLAUDE_ASTRA_BLENDER_ROUTE.md). Lead: Claude. Worker: Astra (`gpt-6.3-astra`, xhigh), one session.
**Installed in the game 2026-12-18, waiting for the user's verdict**: `mm6_pmn2.glb` (PeasantM2 A/B/C, monsters 610–612; also Xeen Madman A/C/D).

| Step | State | Files |
|---|---|---|
| Look first | in-game shots of the installed model, sprite sheets | `review/ingame/before*/`, `review/inputs/` |
| HD masters | all ten made and accepted by the lead (2026-12-18) | `references_hd/`, `review/inputs/masters_*.png` |
| Brief for Astra | written | `BRIEF.md` |
| Astra stage 1 (model) | gates passed; body good, hair, beard and mantle not accepted by the lead | `review/STAGE1_REPORT.md`, `lead_briefs/LEAD_REVIEW_S1.md` |
| Stage 1b fixes + stage 2 (rig, clips) | body, face, hands, Standing and gaits accepted; armholes, elbows, back hair, recovery, Death, Fidget not | `review/STAGE1B_REPORT.md`, `review/STAGE2_REPORT.md`, `lead_briefs/LEAD_REVIEW_S2.md`, `review/lead_s2/` |
| Round 2b | accepted by the lead (2026-12-18): arms, all ten clips; five small shape points left | `review/STAGE2B_REPORT.md`, `review/lead_s2b/` |
| Stage 3a (last shape fixes, UVs, paint inputs; no Meshy) | accepted by the lead (2026-12-18); UVs, weights, clips frozen | `review/STAGE3A_REPORT.md`, `review/s3a/`, `work/s3a/uv.blend` |
| Stage 3b (Meshy body + head, paint, tiers) | likeness, hair, leather, staff accepted; cloth clouds, skin, mouth, eyes, beard edge to fix; 20/60 credits, claim released | `review/STAGE3B_REPORT.md`, `review/s3b/`, `scripts/levels.json` |
| Paint fixes + stage 4 (runtime GLBs, LODs, viewer) | accepted by the lead and installed (2026-12-18); gait gate passed, mage regression cases pass | `lead_briefs/LEAD_REVIEW_S3.md`, `review/STAGE4_REPORT.md`, `work/export_s4/` |
| Install | six binding rows (3 MM6, 3 Xeen) edited by `scripts/lead_bind.py`; old GLBs and bindings backed up | `work/before_install/`, `review/ingame/after*/`, `review/ingame/lod2`, `lod3`, `xeen/`, `review/tests/` |
| Colour round (wool and jerkin grain, tier levels, skin) | accepted by the lead and installed (2026-12-18): every Y′ target met in the game, grain 5–6 % wool, 11 % jerkin | `lead_briefs/LEAD_REVIEW_S4.md`, `review/STAGE5_REPORT.md`, `review/ingame/after/luma.txt`; first install's shots in `review/ingame/round1/` |
| User verdict 1 (2026-12-18) | walk, attack and death "ultra weak": sent back, the rest not yet judged | |
| Round 6a: gaits, Attack, Cast, Hit, Death retargeted from MM9 donors (user's wish; Lich King, guard, Evil Sorcerer, militia), else `anim_library/` (motion only) | accepted by the lead (2026-12-18) | `lead_briefs/LEAD_BRIEF_S6A.md`, `LEAD_BRIEF_S6A2.md`, `review/mm9_donors/`, `astra_run_s6a.log`, `review/STAGE6A_REPORT.md` |
| Round 6b: runtime export of the new clips | installed (2026-12-18), strides 1.375 / 1.954, impacts 0.8 / 0.8 / 0.767 by `scripts/lead_bind_motion.py`; backup in `work/before_motion/` | `lead_briefs/LEAD_BRIEF_S6B.md`, `review/STAGE6B_REPORT.md`, `review/ingame/after*/`, older shots in `review/ingame/round2/` |
| Round 7: fewer triangles on all levels (user request) | version B installed (2026-12-18): 9,000 / 4,500 / 1,900 / 1,000, staff 592 / 250 / 100 / 54; backup in `work/before_lods/`; in-game shots `review/ingame/`, older in `round3/`; the full actor suite was cancelled by the user, not rerun | `lead_briefs/LEAD_BRIEF_S7.md`, `review/STAGE7_REPORT.md` |
| Brightness targets | measured in the `before` close shot | `review/ingame/before/luma.txt`, `review/inputs/luma_before.py` |

- Astra session id: `01a289a9-0494-7e83-8b9e-64ddffc13ada`. Meshy used 20 of 60 credits. Claim released.
- Last decision (lead): new masters instead of the `mm6_pmn2_claude` ones (closed fists, short legs, frown, grey curls).
- Actor regression, full suite (2026-12-18): 190 passed, 3 failed, none from this model. `every_map_loads_and_builds_its_actor_models`:
  107 MM9, Xeen and Hesper indoor and outdoor maps with actors "without a model or textures", none MM6-MM8, same count as `mm6_fmp_astra`;
  `hostile_actor_uses_long_party_acquisition...` (monster 184, AI): fails alone too, also recorded by `mm6_fmp_astra` and `mm6_figc_astra`;
  `out05_event_clearance...` (MM8 dragons): failed once in the suite, passed 3 of 3 alone. After the final install: validation
  (1382 descriptors, 0 refused), both mage cases and the gait gate pass. Logs in `review/tests/`.
