# kr_mantis_claude: the Orchid Mantis and the Pale Lady (Kore lane C, line C-12)

A copy of Xeen's mantis (`xeen_mantis.glb`, "Xeen Mantis A") as Kore's own file, with Kore's skins from `kr_shared/palette.yml`. Rows 12230 to 12232 (Orchid Mantis, Petal Mantis, Ghost Mantis; 60 x 200; C x 1.2) and 12239 The Pale Lady (D04 boss, x 1.65, 90 x 330). Xeen's binding x 1.0 (the baseline's scale_x): the bind pose is 1.10 model units, 147 game units in the 200 row.

## Source version

<!-- source:begin -->
Copied by `kr_shared/copy_body.py` (rerun by `scripts/build.sh`): `assets_source/worlds/xeen/models/xeen_mantis.glb`, sha256 `1e22a7d00ada4458`, 12,802,172 bytes, modified 2026-11-21T05:02:45, copied 2026-12-05T15:20:34. Rework ledger: not on the list.

Clips: Attack 1 s, Dead 1 s, Death 1.5 s, Fidget 2 s, Hit 0.5 s, Running 0.5 s, Standing 2 s, Walking 0.8 s.
Skins: mantis_a, mantis_b, mantis_c, mantis_lava, mantis_ash. Nodes: 27 (`source/source_version.json`).
<!-- source:end -->

## Build (2026-12-05, no credits)

`scripts/build.sh` (re-runnable): `kr_shared/copy_body.py`, then the mask work, `reskin.py`, winding,
`kr_shared/copy_binding.py` (the source descriptor's binding: clips, events and sockets kept) and the skin preview
`work/skins.png`. The source's four mask channels are all used (body, joint rings, eyes, the abdomen band) and its red abdomen has none: `kr_shared/extend_region.py` (new) widens channel 2 (the eyes) over the abdomen (`scripts/abdomen_region.json`), then `reskin.py` maps body = 0 and petals = 1+2+3. Skins `kr_mantis_a` (orchid white, pink petals), `_b` (orchid, rose), `_c` (frost lavender: the Ghost Mantis), `kr_pale_lady` (orchid white 1.25: pure white, blank eyes).

## Checks (2026-12-05)

Installed into `output/kore/root` (`tools/install_model.py --world kore --root output/kore/root --cooker
output/kore/bin/openyamm_model_texture_cook`); stand-ins regenerated; `build.py`; actor validation 174 descriptors on
34 models, 0 refused (`output/kore/C/validate_actors_s4_1.log`). Winding 0. Floor audit (`kr_shared/floor_audit.py`):
every binding ok. Viewer (`kr_shared/review_viewer.py`, `tools/run_creature_review.py check`): every skin and clip
loads, no console error. Shots `review/shots/` (the Pale Lady standing, attacking, rearing in Death_Boss, dead on her back) read. The rig and clips are the source's (detached parts as the source's). Left: the in-game
sheet (`kr_shared/lineup.py`).
