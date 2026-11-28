# Lane MR: Hesper monster triangle budgets

Brief: `lanes/MR_brief.md` (2026-11-27, session openyamm-b4). Installs are logged here for lane HR (its model and
texture cooks, step 6, wait for this lane).

## State

2026-11-27 18:56: all three families installed; post-install checks below.

## Counts (what the game draws at LOD0)

Recomputed from `output/hesper_hive/root/worlds/hesper/models/actors.yml` (137 descriptors), the GLBs' mesh extras
`openyamm_lods`, body plus every attachment (`MR/counts_before.txt`). Attachments have their own LOD chains and
follow the carrier's colour LOD level (`ModelRenderer.cpp` attachment groups), so they do not draw at full detail at
every distance. The orchestrator's table summed LOD0+LOD1+LOD2+LOD3: Pit Lord attachments 18,232+9,231+4,688+2,297 =
34,448 ("34k"), Tyrant 46,135 ("46k"), Sin-Harvester 21,839 ("22k"), Overseer about 38k.

Over budget (the only ones):

| Descriptor(s) | Model | LOD0 now | Budget | Plan |
| --- | --- | ---: | ---: | --- |
| Pit Lord A/B/C, Pit Lord II A/B/C | `hh_pitlord.glb` 9,411 + armour/scythe 18,232 | 27,643 | 10-15k | reduce the 8 rigid add-ons to about 5k |
| Ossuary Tyrant | `hh_pitlord.glb` 9,411 + bone armour/scythe 24,502 | 33,913 | 25k | reduce the 9 add-ons to about 14k |
| Hound D, Hound II C (Three-Jaws shares it) | `hh_cerberus.glb` 20,937 + collars 1,574 | 22,511 | body regular, 15k | reduce the body to about 13k |

Inside budget, left as they are: every other regular mob (Ashkite 13.5-14.2k, Kreegan Trooper 14.2k, Overseer /
Kreegan C 13.8k, Lancer 11.1-11.5k, Hound A-C 11.7-12.0k, Pyre-Gog 9.9k, Cinderling 9.5k, Gloamer 9.1-9.6k, Bile
Bloat 8.6k, Crawler 7.6-8.3k, Sentinel machines and Lightning Turret 12.6k, Siege Turret 10.4k, pods 12.0k, hearts
11.9k, Bulwark 11.3k, Great Cannon 10.9k) and every boss under 25k (Sin-Harvester 24.0k, Hive Queen 21.8k, Conductor
19.5k, Hierarch 19.4k, Gatekeeper 19.7k, Lord Mraal 19.3k, Cinder Matriarch 18.0k, the rest lower).

Overseer: LOD0 is already the reduced export (body 10,402, with collar rod and pulse pistol 13,802); its far chain
(8,120 / 5,701 / 4,349) is the C2 repaired, gated one. Not reduced again.

## Installs

Hesper is mounted on `assets_dev` since HR's 17:07 mount: `install_model.py --root output/hesper_hive/root` lands in
`assets_dev/worlds/hesper/models` (the root's `worlds/hesper` is a link) and cooks the runtime copy.

- **17:47:10-17:47:13 `hh_cerberus.glb`** (Hound D, Hound II C, Three-Jaws), under `world_install.lock`:
  `hh_cerberus_reduce_mr/export/hh_cerberus.glb` copied over `hh_hound_claude/export/hh_cerberus.glb`, then
  `kc_apply.py build hh_cerberus.glb` + `install hh_cerberus.glb`. Runtime LOD0-3 20,937 / 10,485 / 5,263 / 2,677 ->
  13,143 / 6,586 / 3,293 / 1,623; descriptor 22,511 -> 14,717. Changed files: `assets_source/worlds/hesper/models/
  hh_cerberus.glb`, `assets_dev/worlds/hesper/models/hh_cerberus.glb` and its cooked textures. Rollback:
  `level_generation/creatures/hh_cerberus_reduce_mr/work/before/hh_cerberus_project_export.glb` through the same calls.
- **18:00:55-18:01:24 Ossuary Tyrant add-ons** (`hh_tyrant_{helm,ribcage,pauldron_l/r,bracer_l/r,greave_l/r,scythe}.glb`),
  under `world_install.lock`: the 15 files of `hh_tyrant_armour_reduce_mr/export/` (fitted `hh_tyrant_*` and the
  single-side `ty_*`) copied into `hh_kreegan_lords_claude/export/`, then `install_model.py <export> --world hesper
  --root output/hesper_hive/root` per part (not in kc_apply). Add-ons 24,502 / 12,337 / 6,306 / 2,990 -> 15,138 /
  7,757 / 4,010 / 2,059; descriptor 33,913 -> 24,549. Changed: those 9 sources in `assets_source/worlds/hesper/models`
  and their runtime copies in `assets_dev/worlds/hesper/models`. Rollback: `hh_tyrant_armour_reduce_mr/work/before/`.
- **18:55:51-18:56:31 Pit Lord add-ons** (`hh_pitlord_{horns,pauldron_l/r,bracer_l/r,greave_l/r,scythe}.glb`), under
  `world_install.lock`: the 13 files of `hh_pitlord_armour_reduce_mr/export/` copied into
  `hh_kreegan_lords_claude/export/`, `kc_apply.py build` + `install` for the seven armour parts (pl_a/pl_b/pl_c
  variants present), `install_model.py` for the scythe. Add-ons 18,232 / 9,231 / 4,688 / 2,297 -> 9,391 / 4,755 /
  2,535 / 1,280; descriptor 27,643 -> 18,802 (target 15,000 not reached: see the sub-agent's reasons below). Changed:
  those 8 sources in `assets_source/worlds/hesper/models` and their runtime copies in `assets_dev`. Rollback:
  `hh_pitlord_armour_reduce_mr/work/before/export/` through the same calls.

**All MR installs are done (18:56). HR's step 6 cooks may start (orchestrator told 18:57).** Lane MR finished 20:32. Counts after: `output/hesper_hive/MR/counts_after.txt`.

## Checks after install

- Windowed loads on assets_dev (`MR/tools/win_loads.sh`, build-hesper): Kreegfall, D07, Vharakesh, D11, D12, D02,
  Cinder, D14: exit 0, 0 "load failed" each (`output/hesper_hive/MR/win/`).
- In-game captures before (17:04, pre-mount root) and after (18:57) at the MM6 art cameras, outside and inside, Pit
  Lord A/B/C, Crown Pit Lord, Tyrant, Cerberus, Crown Cerberus, Three-Jaws, far and close
  (`MR/tools/capture_mr.py`; sheets `MR/ingame/sheet_{outside,inside}.jpg`): same look and tiers, 0 load problems.
- Hesper suite (`lanes/ES/hesper_suite.sh`, ES_SUITE=mr_after, build-hesper of 17:02, mounted assets_dev): 69/70;
  `tests_ki_evolution` dumped core at step 1 (new_game_flow, before any map or monster load) and passed on rerun
  (`ES/mr_rerun`); it passed in every earlier suite, so a one-off crash, not the models. Worth a look by whoever owns
  new_game_flow if it recurs (`ES/mr_after/tests_ki_evolution.log`).
- `tools/item_model_shapes.py`: not applicable (no ground item models changed).
- Review page: `output/hesper_hive/MR/review/index.html` (before/after per model, close-ups, counts per LOD, in-game pairs).

