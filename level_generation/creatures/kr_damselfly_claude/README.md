# kr_damselfly_claude: the Damselfly (Kore lane C, line C-19)

A copy of MM7's Dragonfly (`mm7_m186.glb`, "Dragonfly A", x 1.4) as Kore's own file, with Kore's skins from `kr_shared/palette.yml`. Rows 12270 to 12272 (Damselfly, Jewel Damselfly, Emperor Damselfly; 60 x 90; C x 1.2).

## Source version

<!-- source:begin -->
Copied by `kr_shared/copy_body.py` (rerun by `scripts/build.sh`): `assets_source/worlds/mm7/models/mm7_m186.glb`, sha256 `f82840e86e43014e`, 9,288,532 bytes, modified 2026-11-11T15:22:56, copied 2026-12-05T15:11:37. Rework ledger: not on the list.

Clips: Attack 0.875 s, Cast 0.875 s, Dead 1 s, Death 1.125 s, Fly 1 s, Hit 0.875 s.
Skins: m186_a, m186_b, m186_c. Nodes: 22 (`source/source_version.json`).
<!-- source:end -->

## Build (2026-12-05, no credits)

`scripts/build.sh` (re-runnable): `kr_shared/copy_body.py`, then the mask work, `reskin.py`, winding,
`kr_shared/copy_binding.py` (the source descriptor's binding: clips, events and sockets kept) and the skin preview
`work/skins.png`. The source (a winged worm) masks only its dorsal spines: `add_region.py` adds channel 1, the segmented brown trunk (`scripts/body_region.json`); `reskin.py` maps body = 1, wings = 0 (the spines; the translucent wing material has no mask and keeps its look). Skins `kr_damselfly_a/_b/_c` (jewel, jade, peacock; the C spines gold).

## Checks (2026-12-05)

Installed into `output/kore/root` (`tools/install_model.py --world kore --root output/kore/root --cooker
output/kore/bin/openyamm_model_texture_cook`); stand-ins regenerated; `build.py`; actor validation 174 descriptors on
34 models, 0 refused (`output/kore/C/validate_actors_s4_1.log`). Winding 0. Floor audit (`kr_shared/floor_audit.py`):
every binding ok. Viewer (`kr_shared/review_viewer.py`, `tools/run_creature_review.py check`): every skin and clip
loads, no console error. The rig and clips are the source's (detached parts as the source's). Left: the in-game
sheet (`kr_shared/lineup.py`).
