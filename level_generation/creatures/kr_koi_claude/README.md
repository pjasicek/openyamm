# kr_koi_claude: the Koi Serpent and the Thawed (Kore lane C, line C-09)

A copy of MM7's Sea Monster (`mm7_m394.glb`, "Sea Monster A", a shark) as Kore's own file, with Kore's skins from `kr_shared/palette.yml`. Rows 12280 to 12282 (Koi Serpent, Brocade Serpent, Dragon Koi; 100 x 260; B x 1.12, C x 1.25), 12289 The Thawed (the Rind's boss, x 1.7) and 12500 to 12502 (Lastleaf, skins B, C, C).

## Source version

<!-- source:begin -->
Copied by `kr_shared/copy_body.py` (rerun by `scripts/build.sh`): `assets_source/worlds/mm7/models/mm7_m394.glb`, sha256 `81ae1f0f59ee4482`, 10,758,164 bytes, modified 2026-12-03T07:26:39, copied 2026-12-05T15:21:09. Rework ledger: A18 done.

Clips: Attack 1.2667 s, Dead 1 s, Death 1.5 s, Hit 0.8667 s, Standing 1 s, Walking 1.2667 s.
Skins: m394_a, m394_b, m394_c. Nodes: 16 (`source/source_version.json`).
<!-- source:end -->

## Build (2026-12-05, no credits)

`scripts/build.sh` (re-runnable): `kr_shared/copy_body.py`, then the mask work, `reskin.py`, winding,
`kr_shared/copy_binding.py` (the source descriptor's binding: clips, events and sockets kept) and the skin preview
`work/skins.png`. The source masks only its back. `kr_shared/pattern_region.py` (new) replaces the mask on every LOD atlas with ground, kohaku patches (3D value noise on the bind pose, above the white belly) and fins (the fin bones; the dorsal and tail fins by box), `scripts/koi_pattern.json`; `reskin.py` maps ground = 0, patches = 1, fins = 2. Skins `kr_koi_a` (kohaku: white, red patches), `_b` (brocade: gold, black), `_c` (dragon koi: black, gold, red fins), `kr_the_thawed` (frost rime, faded red). No credits (the work list planned one paint).

## Checks (2026-12-05)

Installed into `output/kore/root` (`tools/install_model.py --world kore --root output/kore/root --cooker
output/kore/bin/openyamm_model_texture_cook`); stand-ins regenerated; `build.py`; actor validation 174 descriptors on
34 models, 0 refused (`output/kore/C/validate_actors_s4_1.log`). Winding 0. Floor audit (`kr_shared/floor_audit.py`):
every binding ok. Viewer (`kr_shared/review_viewer.py`, `tools/run_creature_review.py check`): every skin and clip
loads, no console error. Shots `review/shots/` (kohaku A, the Thawed standing and in Death_Boss) read. The rig and clips are the source's (detached parts as the source's). Left: the in-game
sheet (`kr_shared/lineup.py`).
