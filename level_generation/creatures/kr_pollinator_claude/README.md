# kr_pollinator_claude: the Pollinator (Kore lane C, line C-18)

A copy of MM8's Wasp Warrior (`mm8_m556.glb`, "Wasp Warrior A") as Kore's own file, with Kore's skins from `kr_shared/palette.yml`. Rows 12220 to 12223 (Pollinator, Forager, Soldier Pollinator, Brood Pollinator; 50 x 120; C x 1.15, D x 0.75; the brood wears A).

## Source version

<!-- source:begin -->
Copied by `kr_shared/copy_body.py` (rerun by `scripts/build.sh`): `assets_source/worlds/mm8/models/mm8_m556.glb`, sha256 `90549cff6a408b3d`, 12,465,200 bytes, modified 2026-11-12T15:57:17, copied 2026-12-05T15:11:19. Rework ledger: not on the list.

Clips: Attack 1.25 s, Dead 1 s, Death 0.875 s, Fidget 0.875 s, Fly 0.625 s, FlyFast 0.625 s, Hit 0.625 s.
Skins: wasp_a, wasp_b, wasp_c. Nodes: 50 (`source/source_version.json`).
<!-- source:end -->

## Build (2026-12-05, no credits)

`scripts/build.sh` (re-runnable): `kr_shared/copy_body.py`, then the mask work, `reskin.py`, winding,
`kr_shared/copy_binding.py` (the source descriptor's binding: clips, events and sockets kept) and the skin preview
`work/skins.png`. The source mask holds only the eyes and leg joints: `add_region.py` adds channel 1 (the yellow bands, `scripts/bands_region.json`) and channel 2 (the dark stripes and legs, `scripts/dark_region.json`); `reskin.py` maps bands = 1, dark = 2, wings = 0 (the eyes and joints take the wing ramp: the translucent wings are in the same atlas but not separable by colour). Skins `kr_pollinator_a/_b/_c` (bee yellow, amber, russet).

## Checks (2026-12-05)

Installed into `output/kore/root` (`tools/install_model.py --world kore --root output/kore/root --cooker
output/kore/bin/openyamm_model_texture_cook`); stand-ins regenerated; `build.py`; actor validation 174 descriptors on
34 models, 0 refused (`output/kore/C/validate_actors_s4_1.log`). Winding 0. Floor audit (`kr_shared/floor_audit.py`):
every binding ok. Viewer (`kr_shared/review_viewer.py`, `tools/run_creature_review.py check`): every skin and clip
loads, no console error. The rig and clips are the source's (detached parts as the source's). Left: the in-game
sheet (`kr_shared/lineup.py`).
