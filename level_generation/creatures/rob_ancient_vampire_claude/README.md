# rob_ancient_vampire: Ancient Vampire (Rise of Baa 741), lane L9

## F5 installation on 2026-12-12

Installed 72a76afe over 32d7fcca. Restored cloth grain across the dark hem patches.
Run bash work/f5.sh. The LOD1 refit cleared 156 body and 140 head chart flags. The posed silhouette matches the previous export at all three distances. The 450 px switch measured 1.2% outline difference and 8.4 colour error in both builds. All 3,740 animation channels match. Spiked sleeves remain outside this repair.
Winding clean on both copies. Desktop and Android textures checked. Actor validation refused no models.
The viewer switched 17 times with no failures. Composite viewer passed. Logs in
rob_recruit_claude/work/install_batch.pQanspp8/.

Earlier build notes below describe their individual revisions.

R route ([ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.4) on the installed `mm9_nosferatu.glb` (sha256 4a65a15c…, equal to
the lod_repair_claude/export; copies in `work/before/`, `base/`, `work/before_texpass/`; `rise_of_baa/scripts/l9_copy_base.sh`). Mesh, skin,
sockets and clips stay the base's; one new body layout, a 4K Meshy body paint per tier, region mask and ramps from the
new paint (`rob.json`, `scripts/tier_regions.json`; the lane L7 scripts with L9's `dark_floor`/`value_gain` additions).

## State (2026-12-11): installed

Installed 2026-12-11 (coordinator: "ANCIENT VAMPIRE: install") with `tools/install_model.py --engine` as `assets_source/engine/models/rob_ancient_vampire.glb` (sha256 32d7fcca91cb3aeec80b0b05c965816b88d51951ee8f4e3201192644e0306d92, equal to `export/rob_ancient_vampire.glb` and to the final gates' `review/gates/final/sha256.txt`; `review/gates/final/install_sha256.txt`). Viewer rebuilt from the engine copy, check_viewer passed; composite row published (check_composite.mjs: every family ready). Draft binding: `rise_of_baa/bindings_draft.yml` block "L9 ancient_vampire" (monster 741, the MM9 Nosferatu's clips, events and script clips, scale 100 kept). Lease released.

Base-shape departure (coordinator, 2026-12-11): Maestro xm1219's spiked sleeves (long fringed sleeves with spikes hanging from the arms) are not modelled; the base Nosferatu robe's shape is kept and only repainted (`review/vs_maestro_a.png`).

### Candidate notes

- Lease `engine:rob_ancient_vampire` (owner rob_L9). Single tier A (`rob_ancient_vampire_a`).
- Body UVs: Nosferatu #0: 62.1 % → `work/uv_rob1.npz` 80.4 %, stretch 1.14, fragments 0.1 %. AO `textures/tp_ao_2k.png`.
- Meshy body retexture (10 credits, succeeded first time): A 01a2643b-7fe1-7232-98b4-66da0f73ba97.
- Master edits: `scripts/align_head.py` (02_back head and ears aligned to the base outline, dx -3 dy -7), then `scripts/vampire_edits.py work/masters_a work/masters_a_edit` (eyes toward dark sockets; the orange front-panel strip below the belt replaced by robe; `review/masters_prep/vampire_*.png`). Regions: robe, orange fur, skin.
- Body value: `rob.json` value_gain a 0.82 (`compose_tier.py`); value vs Maestro xm1219 0.99 (per view 0.88-1.12). Before the gain 0.80.
- Head set (Soldier route, coordinator decision 4): NosferatuHead #1 re-laid with `texpass_head.json` + `work/head_uv.sh`
  (uv_atlas, 1024): 55.1 % → `work/uv_head1.npz` 71.6 %, stretch p90 1.24, fragments 1.5 %, 124 islands. AO `textures/tp_head_ao_1k.png`.
  Masters L1 `references_hd/head/` → `scripts/prep_head_masters.py` (alpha < 16 → 0, RGB zeroed) → `requests/head_masters_a/`.
  Meshy head retexture (10 credits, succeeded first time): retexture_head_a_v1 01a264a0-e302-73c6-9cb4-81ef23f851fe
  (`work/head_submit.sh`). Then `scripts/compose_head.py a`, `scripts/head_tier_regions.py a` (`scripts/head_regions.json`:
  skin 89.7 %, mouth 4.5 %, teeth/eyes 1.9 %), `scripts/finalize_head.py a`. `build_candidate.sh` applies body then head
  (`TEXPASS=texpass_head.json apply.py`); `add_tiers.py` writes the head ramps to rob.json `head_materials`.
  The whole pass: `work/head_build.sh` (log `work/head_build.log`).
- Final gates (`l9_final.sh ancient_vampire "Bip01 L " "Bip01 R "`, `review/gates/final/`): far-LOD repair r25_12 accepted;
  winding 0; shared gates 2256 FAIL rows = base 2256; arm/hand gate identical to the base; check_viewer 17 clips, no failures;
  lod_check LOD1 7.4/31.5, LOD2 9.6/26.5, LOD3 10.4/28.6. Open: reduction_uv LOD1 head faces off chart 140 (base 64),
  cross-chart 32 (base 0); body 156 (base 160), cross-chart 57 (base 0).
- Viewer `review/viewer/`, shots `review/shots_sheet_a.png`, head close-ups `review/shots/a_head_{front,quarter,left}.png`,
  Maestro `review/vs_maestro_a.png`.
