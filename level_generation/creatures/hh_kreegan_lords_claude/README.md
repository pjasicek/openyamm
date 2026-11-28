# hh_kreegan_lords_claude: Pit Lord, Ossuary Tyrant, Sin-Harvester (lane K7a)

Hesper map 1 (`level_generation/projects/hesper_hive/MAP1_PLAN.md`, lane record `lanes/K7a.md`). Every creature is
the installed Kreegan body (`hh_drudge.glb`: MM6 Demon mesh, rig, LOD0-3, shadow LODs, HSD region mask) with new
clips, tier ramps, sockets and rigid Meshy add-ons (DECISIONS H-3, H-25, H-47, H-56). Bindings and monster rows are
proposals for lane K10: `binding.yml`, `monsters_proposal.yml`.

## Installed (assets_source/worlds/hesper/models, runtime in output/hesper_hive/root)

| Model | What |
| --- | --- |
| `hh_pitlord.glb` | body + 10 clips `PL_*` (2Hand Axe set retargeted 1:1, the rig's bones are the set's), `Socket_Scythe`; skins `pl_a`, `pl_b`, `pl_c`, `ty` (ramps, `scripts/tiers.py`) |
| `hh_pitlord_{horns,pauldron_l/r,bracer_l/r,greave_l/r,scythe}.glb` | Pit Lord add-ons |
| `hh_tyrant_{helm,ribcage,pauldron_l/r,bracer_l/r,greave_l/r,scythe}.glb` | Ossuary Tyrant bone armour and vertebra scythe (same body, skin `ty`) |
| `hh_harvester.glb` | four-armed body (second arm pair in every LOD and shadow LOD, 41 new bones), 8 clips `HV_*`, sockets `Socket_Blade_L/R`, `Socket_Graft1/2`, `Socket_Palm_L/R`; skin `hv` |
| `hh_harvester_{crown,mantle,belt,blade_l,blade_r}.glb` | Sin-Harvester add-ons |
| `hh_harvester_graft1.glb`, `hh_harvester_graft2.glb` | the H-56 grafts, attached at runtime with `evt.AttachActorItem` on `Socket_Graft1/2` |

## Route and scripts

1. Codex masters: `references_hd/<creature>/` (five views each, `scripts/creature_briefs.py`) from the Kreegan body
   masters and the concept paintings (s01 Pit Lord, h05 Sanctum); part masters `meshy/<part>/references_hd/`
   (`scripts/kit.py`, registry `props.json`).
2. Meshy (K6 kit route, `scripts/st.sh`, `run_prop.sh`, `finish.sh`): Smart Topology 5 + 4K paint 10 per part,
   PartUV/sparrow layouts gated (atlas >= 65 %, stretch <= 1.5, spread <= 1.3, fragments <= 3 %), gutter fill,
   LOD 0.5/0.25/0.12. Accepted outside the gate: `hv_blade` atlas 63.2 % (long curved blade, three layouts
   tried), `hv_graft1` fragments 4.5 % (hook tips). 17 parts, 255 credits.
3. Bodies: `scripts/pl_*.py` (Pit Lord clips and socket), `scripts/hv_*.py` (second arm pair, clips, sockets,
   gates in `work/body/gates.json`); `scripts/tiers.py` adds the ramp skins.
4. Fitting: `scripts/fit_parts.py scripts/fit_{pitlord,tyrant,harvester}.json` bakes each part into its bone's rest
   frame (right side mirrored); `scripts/preview.py` (flat numpy previews at any clip time), `scripts/part_views.py`,
   `scripts/prop_floor.py` (lowest point of the props per clip).
5. Install: `tools/install_model.py export/<model>.glb --world hesper --root output/hesper_hive/root`.
6. Native check: `scripts/capture_ingame.py` on a scratch hard-link root (`output/hesper_hive/K7a/root`) whose
   actors.yml binds the new models to existing rows (no rows exist yet).

## Checks

- Pit Lord clips: soles within ±1 cm, left hand on the haft (<= 1.6 % of height in attack, 4 % in the strike),
  wrist twist <= 77°, swing <= 60° except PL_Strike (72°), strides walk 1.14 / run 2.49 model units; attack impact
  0.729 s, strike blow 1.167 s. Scythe floor: >= +0.10 in stand/walk/attack/hit; the strike chops 0.17 (Pit Lord)
  and 0.29 (Tyrant) model units into the floor for a moment, deaths 0.1.
- Harvester: edge stretch p99 <= 1.62, soles 0-0.7 cm, lower wrist <= 60°; known faults: the right lower hand
  crosses the left lower forearm for 6 frames of HV_Attack, grazes <= 3.9 cm into the flank, lower arms join a little
  lower than the master. Blades stay 0.29+ above the floor except in the death (0.04 under).
- Winding: 0 inverted closed parts in all 26 exports.
- Native captures (outside New Sorpigal, inside Agar's Laboratory): `review/ingame/native-outside-inside.jpg`,
  `review/ingame/closeups_outside.jpg` (the Tyrant row was captured before its bracers were installed).
- Sheets: `review/pitlord_clips_sheet.png`, `review/harvester_clips_sheet.png`, `review/tyrant_fit_strike.png`.

## Not done

- Add-ons carry no per-tier colour (Pit Lord B/C differ by body ramps and scale only).
- No browser viewer and no shared `run_gates.sh` pass on the attachments (numpy previews, floor and winding checks
  and native captures instead).
- Rows, bindings, the Tyrant's charge numbers and the graft behaviour are proposals for K10/W.

## Tier colours since 2026-11-25 (lane KC, DECISIONS H-77)

The ramps and glow colours of the skins the Hesper game binds are set after export by
`level_generation/projects/hesper_hive/tools/kc_apply.py` (SKINS), which also renormalises the shared HSD body mask
and gives the Pit Lord armour its pl_a/pl_b/pl_c variants. After re-exporting a model listed there, run
`kc_apply.py build <model>` and `kc_apply.py install <model>` instead of installing the export directly, or the
installed tiers fall back to the old red ramps.

## Triangle budgets (lane MR, 2026-11-27)

The Tyrant add-ons in `export/` (`hh_tyrant_*`, `ty_*`) are the reduced ones from `../hh_tyrant_armour_reduce_mr/`
(24,502 -> 15,138 at LOD0, installed 18:01). Do not re-run `scripts/fit_parts.py` on the reduced `ty_*` parts: it
shifts the fit (ribcage about 2 % larger); the fitted `hh_tyrant_*` files are the installable ones. Rollback:
`../hh_tyrant_armour_reduce_mr/work/before/`.

The Pit Lord add-ons in `export/` (`hh_pitlord_{horns,pauldron_*,bracer_*,greave_*,scythe}`, `pl_*`) are the reduced
ones from `../hh_pitlord_armour_reduce_mr/` (18,232 -> 9,391 at LOD0, installed 18:56 through `kc_apply.py` and
`install_model.py`). Do not re-run `scripts/fit_parts.py` on the reduced `pl_*` parts (they would refit up to 6 mm
off). Rollback: `../hh_pitlord_armour_reduce_mr/work/before/export/`.
