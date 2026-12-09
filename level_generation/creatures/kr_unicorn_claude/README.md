# kr_unicorn_claude: the Unicorn (Kore lane C, line C-26)

A copy of MM8's Unicorn (`mm8_m544.glb`, "Unicorn A", x 1.0) as Kore's own file, with Kore's skins from `kr_shared/palette.yml` (family `unicorns`). Rows 12250 to 12252 (Ribbon Unicorn, Banded Unicorn, Herd Sire; 60 x 200; C x 1.12). The Cast clip, which `kore/unicorn.lua` performs for its mend, stays bound as `animation.cast` with the source's horn glow and release sockets.

## Source version

<!-- source:begin -->
Copied by `kr_shared/copy_body.py` (rerun by `scripts/build.sh`): `assets_source/worlds/mm8/models/mm8_m544.glb`, sha256 `a77b4831544586c1`, 8,466,216 bytes, modified 2026-11-11T16:42:07, copied 2026-12-05T19:34:50. Rework ledger: not on the list.

Clips: Attack 1.5 s, Cast 1.5 s, Dead 1 s, Death 0.75 s, Fidget 0.625 s, Hit 0.625 s, Running 0.75 s, Standing 2 s, Walking 1 s, Walk2 0.8125 s.
Skins: unicorn. Nodes: 32 (`source/source_version.json`).
<!-- source:end -->

## Build (2026-12-05, no credits)

`scripts/build.sh` (re-runnable): `kr_shared/copy_body.py`, then the mask work, `reskin.py`, winding,
`kr_shared/copy_binding.py` (the source descriptor's binding: clips, events and sockets kept) and the skin preview
`work/skins.png`. The source mask holds the coat (channel 0) and the mane and tail (1); the palette's third region is
the ribbon, bands dyed across the mane and tail (art/batch_bestiary "a white unicorn with a ribbon-banded mane",
batch_firstleaf "a mane dyed in bands like a show ribbon"). `scripts/ribbon_bands.py` (this project's step, spec
`scripts/ribbon_bands.json`) makes it per texel from the bind-pose point under it: `add_region.py`'s `bounds` keep whole
triangles grown by 4 texels, which on this hair (a soup of thin UV charts) swallowed neighbouring charts. It also
returns to the coat the texels of the source's channel 1 that lie on the body skin forward of the tail (the largest
welded piece; a slab of neck and spots on the cheeks, invisible while every ramp kept the paint, a white block on the
grey Herd Sire). Then three bands across the mane, four across the tail, channel 2; the forelock stays mane. Mask
view: `work/source_mask.png` (the file's first mesh is the BreathCloud card, so previews use `--mesh 1`).
`reskin.py` maps coat = 0, mane = 1, ribbon = 2; the horn and hooves keep the source paint. Skins `kr_unicorn_a/_b/_c`
(white coat and mane with red bands; buckskin coat, white mane, teal bands; ash-grey coat, white mane, gold bands).

## Checks (2026-12-05)

Installed into `output/kore/root` (`tools/install_model.py --world kore --root output/kore/root --cooker
output/kore/bin/openyamm_model_texture_cook`, under `output/kore/locks/package.lock`). Winding 0. Floor audit
(`kr_shared/floor_audit.py` on a scratch root holding this binding at each row's size,
`output/kore/C/copies/floor_scratch.py`, because `build.py` has not merged it yet): every binding ok
(`output/kore/C/audits/kr_unicorn_floor.json`). Detached parts (`claude_shared/detached_parts_audit.py --threshold
0.004`, `output/kore/C/audits/kr_unicorn_detached.md`): 41 components, 2 visibly detached in some pose, both
two-triangle Breath cards floating in Fidget (the breath-cloud effect, by design), 0 out of sight; as the source.
Left for C1: stand-ins, `build.py`, the actor validation, the viewer (`tools/run_creature_review.py check`) and the
in-game sheet (`kr_shared/lineup.py`).
