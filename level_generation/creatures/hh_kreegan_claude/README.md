# Hesper hive Kreegan ground castes (hh_kreegan_claude): Drudge, Trooper

Lane C2 of the Hesper hive slice 1 (`level_generation/projects/hesper_hive/PLAN.md`, `lanes/C2.md`). Rework of the
old `hes_drudge_codex` / `hes_kreegan_claude` bodies (never modified; copies in `work/before_texpass/`): meshes, rig
and clips kept; **new UVs and a new 4K hellworld paint** (DECISIONS.md H-3 palette, H-4 route). The Overseer and
Kennelmaster Vharg are in `../hh_overseer_claude/`.

## Runtime models

`export/hh_drudge.glb` is the bare Gate Mesa worker. `export/hh_kreegan_trooper.glb` carries a fitted shell and seven socket attachments, including its carbine. The two spare carapace pauldrons are exported alongside the active kit. `binding.yml` assigns the two bodies to `HH Kreegan A` and `HH Kreegan B`, with native spell and muzzle-release clips.

The body atlas combines the skin and white claws. `tp_dump.py`, `tp_uv.py`, `map_layout.py` and `tp_bake_ao.py` produced the frozen body layout and AO. `hkr_compose.py` and `hkr_ramps.py` grade the paint, form the Hesper flesh/chitin regions and carry them to the Trooper. The fitted four-view guides for the armour and carbine are under `references_hd/`. `kit_source.py` builds their shared charts and `kit_apply.py` returns the 4K paintings to the shell and original sockets, with 2K near and 512/256 far maps.

All eleven exports passed winding checks and were cooked into the isolated Hesper package. The [viewer](review/viewer/index.html) shows how the carbine and armour attach to the sockets. The production animation choices are recorded below.

## Ground movement and combat

The Drudge pursues with his original `Drudge_Running` gait and a 1.1026 m run stride. The Trooper carries the rifle in both hands through his original `Carbine_Running` gait and 2.946 m run stride. Their walk strides are 1.2469 m and 1.217 m respectively.

The Drudge's 0.70-second `Drudge_MM9_Claw` comes from the MM9 Lesser Demon's `AttackMelee` (`STAGE1DEMON.abc`). The skinned right claw reaches 1.34 m forward at 0.329 seconds, within one source frame of the 0.341-second contact marker. The Trooper fires his existing `Carbine_Attack` at range. Its 0.133333333-second event releases the energy bolt from `Socket_Muzzle` as the barrel levels. [Claw comparison](../../../output/hesper_hive/E/mm9_motion/drudge-claw.mp4) · [Native Drudge encounter](../../../output/hesper_hive/E/mm9_motion/selected-claw.jpg) · [Native energy shot](../../../output/hesper_hive/E/trooper/trooper-energy-sequence.jpg)

With NumPy and SciPy installed, run `python3 scripts/mm9_motion.py hh_drudge` and `python3 scripts/mm9_motion.py hh_kreegan_trooper`. The Drudge pass appends the claw to the complete body in `work/pre_mm9_motion/` using `assets_source/worlds/mm9/models/mm9_lesserdemon.glb`. The Trooper pass copies the complete equipped body from the same directory. The resulting GLBs in `work/mm9_motion/` reproduce the accepted files in `export/`. Cook each accepted export with `tools/install_model.py <export.glb> --world hesper --root output/hesper_hive/root` from the repository root. [Source, cooked tracks and native encounter checks](../../../output/hesper_hive/E/mm9_motion/selection/README.md)

## UV numbers

| Set | Before (old export) | After layout `uv_v1` |
| --- | --- | --- |
| Body `HSD_A`/`HKR_A` (2K) | atlas 33.2 %, fragments 29.7 %, stretch p90 1.64, 2,047 islands | **65.0 %**, 0.3 %, 1.20, 104 islands, spread 1.43 (head x1.8, hands x1.3 by design), zero-area 0 |
| Claws `Demon_White_Claws` (own 2K set) | 3.2 %, 75.4 %, 2.03 | merged into the body atlas |
| Trooper shell and socket armour | 15.5% shell coverage and degenerate UVs | 77.7%, 0.2% fragments, 1.11 stretch |
| Carbine | stretch 3.77, spread 7.9 | 71.3%, zero fragments, 1.26 stretch |

The body, armour and carbine used three 4K jobs at 10 credits each. Receipts and frozen uploads are registered in `creature_3d_progress.json`. The lease is stored privately under `work/`.

## Tier colours since 2026-11-25 (lane KC, DECISIONS H-77)

The ramps and glow colours of the skins the Hesper game binds are set after export by
`level_generation/projects/hesper_hive/tools/kc_apply.py` (SKINS), which also renormalises the shared HSD body mask
and gives the Pit Lord armour its pl_a/pl_b/pl_c variants. After re-exporting a model listed there, run
`kc_apply.py build <model>` and `kc_apply.py install <model>` instead of installing the export directly, or the
installed tiers fall back to the old red ramps.
