# kr_couatl_claude: the Couatl (Kore lane C, line C-24)

A copy of MM8's Couatl (`mm8_m408.glb`, "Couatl (winged snake) A", x 1.5) as Kore's own file, with Kore's skins from `kr_shared/palette.yml` (family `couatls`). Rows 12300 to 12302 (Plumed Couatl, Sun Couatl, Feathered Elder; 60 x 180; C x 1.15, summoned only). The source is on the MM6 to MM8 rework list (`rework_20261202/ORCHESTRATOR.md` A18, not yet in its LEDGER): rerun `scripts/build.sh` after it is reinstalled.

## Source version

<!-- source:begin -->
Copied by `kr_shared/copy_body.py` (rerun by `scripts/build.sh`): `assets_source/worlds/mm8/models/mm8_m408.glb`, sha256 `1551e2e5afc4dcd5`, 12,469,740 bytes, modified 2026-11-12T15:48:53, copied 2026-12-05T19:38:30. Rework ledger: not on the list.

Clips: Attack 1.25 s, Cast 1.25 s, Dead 1 s, Death 0.875 s, Fidget 1.125 s, Hit 0.75 s, Run 0.625 s, Standing 2 s, Walk 0.875 s.
Skins: m408_a, m408_b, m408_c. Nodes: 39 (`source/source_version.json`).
<!-- source:end -->

## Build (2026-12-05, no credits)

`scripts/build.sh` (re-runnable): `kr_shared/copy_body.py`, then `reskin.py`, winding, `kr_shared/copy_binding.py`
(the source descriptor's binding: clips, events, sockets and `animation.cast: Cast` kept) and the skin preview
`work/skins.png`. The source mask uses all four channels, by colour band, each spanning body and wings
(`work/source_mask.png`): 0 the dorsal scales and the upper wing and crest, 1 the flank stripe and the middle feathers,
2 the belly and the wing tips, 3 the wing's leading-edge band. No new region: `reskin.py` maps scales = 0+2, plumes =
1+3, so the scales key carries each tier and the plumes key bands the wings and flanks. Scales = 0 with plumes =
1+2+3 made A gold and B orange, too close (`work/try_ab.png`). Skins `kr_couatl_a/_b/_c` (jade with gold plumes; gold
with russet; peacock blue with white).

## Checks (2026-12-05)

Installed into `output/kore/root` (`tools/install_model.py --world kore --root output/kore/root --cooker
output/kore/bin/openyamm_model_texture_cook`, under `output/kore/locks/package.lock`). Winding 0. Floor audit
(`kr_shared/floor_audit.py` on a scratch root holding this binding at each row's size,
`output/kore/C/copies/floor_scratch.py`, because `build.py` has not merged it yet): every binding ok
(`output/kore/C/audits/kr_couatl_floor.json`). Detached parts (`claude_shared/detached_parts_audit.py --threshold
0.004`, `output/kore/C/audits/kr_couatl_detached.md`): 31 components, 6 visibly detached in some pose, 0 out of sight,
inherited from the source and not fixed here. The worst is part 6, a right wing panel on WingMid_R, 114 mm off at bind
and lifted in 243 of 299 poses; four crest pieces part from the head in Death and Attack frames. Left for C1:
stand-ins, `build.py`, the actor validation, the viewer (`tools/run_creature_review.py check`) and the in-game sheet
(`kr_shared/lineup.py`).
