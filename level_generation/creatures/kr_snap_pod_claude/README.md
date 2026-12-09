# kr_snap_pod_claude: the Snap Pod (Kore lane C, line C-15)

A copy of MM9's lobber pod (`mm9_lobberpod.glb`, "MM9 Lobber A", x 1.4) as Kore's own file, with Kore's skins from `kr_shared/palette.yml`. Rows 12033 and 12093 (Snap Pod, 45 x 90, rooted).

## Source version

<!-- source:begin -->
Copied by `kr_shared/copy_body.py` (rerun by `scripts/build.sh`): `assets_source/worlds/mm9/models/mm9_lobberpod.glb`, sha256 `84e04b087b295c6a`, 12,105,560 bytes, modified 2026-11-07T20:54:16, copied 2026-12-05T15:11:51. Rework ledger: not on the list.

Clips: AttackMelee 0.6 s, AttackRanged 0.7 s, Dead 1 s, Death 1.1 s, Fidget 1.8 s, Hit 0.7 s, Running 0.3 s, Standing 1.6 s, Walking 0.6 s, Projectile 0.3 s, Land 0.7 s, Taunt 1 s, Hit2 0.8 s, Backpedal 0.5 s, BackpedalRun 0.3 s.
Skins: pod_a, pod_b, pod_c. Nodes: 31 (`source/source_version.json`).
<!-- source:end -->

## Build (2026-12-05, no credits)

`scripts/build.sh` (re-runnable): `kr_shared/copy_body.py`, then the mask work, `reskin.py`, winding,
`kr_shared/copy_binding.py` (the source descriptor's binding: clips, events and sockets kept) and the skin preview
`work/skins.png`. `reskin.py` on the source's own mask (R pod shell, G legs): one skin `kr_snap_pod` (rose pod, stem legs), palette family `snap_pods` (new).

## Checks (2026-12-05)

Installed into `output/kore/root` (`tools/install_model.py --world kore --root output/kore/root --cooker
output/kore/bin/openyamm_model_texture_cook`); stand-ins regenerated; `build.py`; actor validation 174 descriptors on
34 models, 0 refused (`output/kore/C/validate_actors_s4_1.log`). Winding 0. Floor audit (`kr_shared/floor_audit.py`):
every binding ok. Viewer (`kr_shared/review_viewer.py`, `tools/run_creature_review.py check`): every skin and clip
loads, no console error. The rig and clips are the source's (detached parts as the source's). Left: the in-game
sheet (`kr_shared/lineup.py`).
