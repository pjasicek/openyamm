# kr_snapdragon_claude: the Snapdragon (Kore lane C, line C-16)

A copy of MM9's lobber (`mm9_lobber.glb`, "MM9 Lobber C", x 1.3) as Kore's own file, with Kore's skins from `kr_shared/palette.yml`. Rows 12210 to 12212 (Snapdragon, Tall Snapdragon, Tyrant Snapdragon; 60 x 200; B x 1.15, C x 1.3).

## Source version

<!-- source:begin -->
Copied by `kr_shared/copy_body.py` (rerun by `scripts/build.sh`): `assets_source/worlds/mm9/models/mm9_lobber.glb`, sha256 `7833173e9e4b149a`, 12,562,972 bytes, modified 2026-11-07T20:54:14, copied 2026-12-05T15:11:56. Rework ledger: not on the list.

Clips: AttackRanged 0.8 s, Cast 0.8 s, Dead 1 s, Death 2.1 s, Fidget 1.6 s, Hit 0.9 s, Standing 1.5 s, Fidget2 2.5 s, Aware 1.5 s, Hit2 1.5 s.
Skins: lobber_a, lobber_b. Nodes: 40 (`source/source_version.json`).
<!-- source:end -->

## Build (2026-12-05, no credits)

`scripts/build.sh` (re-runnable): `kr_shared/copy_body.py`, then the mask work, `reskin.py`, winding,
`kr_shared/copy_binding.py` (the source descriptor's binding: clips, events and sockets kept) and the skin preview
`work/skins.png`. `reskin.py` on the source's own mask (R head and bulb, G stem and leaves): skins `kr_snapdragon_a/_b/_c` (rose, darker rose, bruise and dry moss). The source's `Socket_Mouth` is the release for `KRSpit` (binding: attack_ranged and cast release `mouth`).

## Checks (2026-12-05)

Installed into `output/kore/root` (`tools/install_model.py --world kore --root output/kore/root --cooker
output/kore/bin/openyamm_model_texture_cook`); stand-ins regenerated; `build.py`; actor validation 174 descriptors on
34 models, 0 refused (`output/kore/C/validate_actors_s4_1.log`). Winding 0. Floor audit (`kr_shared/floor_audit.py`):
every binding ok. Viewer (`kr_shared/review_viewer.py`, `tools/run_creature_review.py check`): every skin and clip
loads, no console error. The rig and clips are the source's (detached parts as the source's). Left: the in-game
sheet (`kr_shared/lineup.py`).
