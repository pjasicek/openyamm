# kr_islandback_claude

## Source version

<!-- source:begin -->
Copied by `kr_shared/copy_body.py` (rerun by `scripts/build.sh`): `assets_source/worlds/mm8/models/mm8_m580.glb`, sha256 `2e642ecd4a222587`, 8,503,364 bytes, modified 2026-11-07T08:32:15, copied 2026-12-05T20:39:48. Rework ledger: not on the list.

Clips: Bite 1.1 s, Dead 1 s, Death 0.875 s, Fidget 0.5 s, Hit 0.75 s, Swim 1 s, SwimIdle 1 s.
Skins: turtle_a, turtle_b, turtle_c. Nodes: 20 (`source/source_version.json`).
<!-- source:end -->

## Build (stint 8, 2026-12-05)

`scripts/build.sh` (re-runnable): `kr_shared/copy_body.py`; `add_region.py` twice (channel 1 `scripts/shell_region.json`:
the shell's golden rim and the plates' greens outside the source's own green patches, channel 0; channel 2
`scripts/skin_region.json`: the grey skin); `reskin.py --family islandback --from turtle_b --map shell=0+1,skin=2`
(skin `turtle_a` has no region mask: its materials cannot be recoloured, so the skin is made from turtle_b's);
`boss_death.py` (Death_Boss 1.4 s: the neck rears 28 degrees and shudders, it rolls 14, then the family's death);
`claude_shared/floor/floor_fix.py --ground-loop` on SwimIdle, Swim, Fidget, Bite and Hit (the row is a ground row,
`fly: N`: it wades in the Lilymere's shallows with its flippers on the bed, as the concept shows; the source's swim
clips hung the body 258 units over its origin); winding; `copy_binding.py --scale 1363.6445` (the source binding is
sized by its sprite: the scale by hand for the row's height 700 at the shell's top in the bind pose) with the two
parts as attachments on Shell and `--boss-death`.

Palette `islandback`: shell cap_umber 0.85 (stone-brown plates, the concept's), skin wolf_grey 0.95.

Parts (`scripts/parts.py compose|export`, both on Shell, skins named as the body's: `carrier: islandback`):

| Part | Mesh | Layout | Paint | Placement |
| --- | --- | --- | --- | --- |
| meadow `export/kr_islandback_meadow.glb` | Smart Topology `kr_islandback_meadow_st_v1`, 2,674 triangles (turf, young oak, 264 grass and leaf cards) | `meadow_v2` (paid, never re-run): the cards (pieces under 24 triangles, 2,375 triangles) carry the turf's paint (`sample_small 24`, `sample_from_over 64`: the orchestrator's ruling); gate on the 272 laid-out turf and trunk triangles: atlas 66.0 %, spread 1.10, 8 islands, fragments 1.5 %, stretch p90 1.11, PASS. `meadow_v1` (cards laid out) failed on fragments 31.9 % | `kr_islandback_meadow_retex_v2` (10); grass region (moss) 42 % | the turf's underside on the shell top (0, 0.47, -0.10), 0.55 |
| canister `export/kr_islandback_canister.glb` | `kr_islandback_canister_st_v1`, 3,022 triangles | `canister_v1` (paid): atlas 68.6 %, spread 1.11, fragments 0.7 %, stretch 1.10, PASS | `kr_islandback_canister_retex_v1` (10); shell (bone) 63 %, fittings (verdigris) 11 %; the cyan eye glows (`emission.py`, mask from the paint, pulse 6 % over 2.4 s) | its foot on the turf beside the oak toward the head, 0.13 tall |

Checks: winding 0 on all three (part winding now judged on float32 positions, `kr_shared/part_export.py`); installed
into `output/kore/root` with lane E's cooker; `build.py`; validation 174 descriptors, 0 refused; viewer
`review/viewer/` check ok (1 skin, 9 clips; the viewer shows no attachments), shots read; floor audit ok after the
grounding (`output/kore/C/audits/kr_islandback_floor.json`); detached audit 0 visibly detached
(`output/kore/C/audits/kr_islandback_detached.md`). The in-game sheet: `kr_shared/lineup.py` group `islandback`
(summoned at the Lilymere view of kr_firstleaf: the boss is not placed yet).
