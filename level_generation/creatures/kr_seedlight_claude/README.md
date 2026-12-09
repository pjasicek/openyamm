# kr_seedlight_claude: the Seedlight (Kore lane C, line C-23)

A copy of MM8's Will o' Wisp (`mm8_m528.glb`, "Will ' O Wisp A", x 1.0) as Kore's own file, with Kore's skins and glows from `kr_shared/palette.yml` (family `seedlights`). Rows 12310 to 12312 (Seedlight, Pollen Light, Corona Seedlight; 40 x 80; C x 1.2) and 12490 to 12492 (Chaff Light, Ember Seedlight, Harvest Corona; C x 1.2), the second family all in the amber skin.

## Source version

<!-- source:begin -->
Copied by `kr_shared/copy_body.py` (rerun by `scripts/build.sh`): `assets_source/worlds/mm8/models/mm8_m528.glb`, sha256 `88c30cec70f8a094`, 1,510,064 bytes, modified 2026-10-18T16:30:56, copied 2026-12-05T20:47:18. Rework ledger: not on the list.

Clips: Attack 1 s, Dead 1 s, Death 0.5625 s, Hit 0.375 s, Standing 2.5 s, Walking 1.25 s.
Skins: none. Nodes: 26 (`source/source_version.json`).
<!-- source:end -->

## Build (2026-12-05, no credits)

`scripts/build.sh` (re-runnable): `kr_shared/copy_body.py`, then the mask work, `reskin.py`, emission, winding,
`kr_shared/copy_binding.py` (the source descriptor's binding: clips, events and the core socket kept) and the
previews. The source is an effect body with no skins and no mask: two unlit, blended materials, the WispSmoke ring
(grey, alpha 0.45, UV scroll) and the WispLight atlas (sparks, cores, flash glows). `new_mask.py` adds a working skin
`src` with an empty mask; `add_region.py` makes channel 0 the whole wisp (`scripts/mote_region.json`; the atlas's
transparent black texels stay out). `reskin.py` maps mote = 0 with `--no-normalise`: the sparks keep their designed
brightness and take the key's hue (normalising to the key's mid lit the dim smoke into a bright olive cloud,
`work/try_wisp.png`). `claude_shared/emission.py` then gives every WispLight material its skin's palette glow
(`mote` #fff2b0, the amber skin `amber_glass` #ffb347; linear colour read from palette.yml in the build, strength
0.8) through the atlas's own luminance times alpha (`scripts/glow_mask.py`, `work/glow_mask.png`), so the sparks and
cores bloom and the dim puffs do not; the smoke does not emit. Skins `kr_seedlight_a/_b/_c` (pale pollen yellow,
dimmer, gold) and `kr_seedlight_amber` (orange). `xeen_tiers_claude/preview_tiers.py` draws blended cards opaque
(`work/skins.png` only shows the mask covers the wisp); judge the tiers on `work/skins_textures.png`
(`scripts/texture_preview.py`: each skin's ramps on both atlases over grey; emission not drawn).

## Checks (2026-12-05)

Installed into `output/kore/root` (`tools/install_model.py --world kore --root output/kore/root --cooker
output/kore/bin/openyamm_model_texture_cook`, under `output/kore/locks/package.lock`). Winding 0. Floor audit
(`kr_shared/floor_audit.py` on a scratch root holding this binding at each row's size,
`output/kore/C/copies/floor_scratch.py`, because `build.py` has not merged it yet): every binding ok, judged as a
flyer by its z offset (`output/kore/C/audits/kr_seedlight_floor.json`). Detached parts
(`claude_shared/detached_parts_audit.py --threshold 0.004`, `output/kore/C/audits/kr_seedlight_detached.md`): 11
components, 4 visibly detached in some pose (the Core and Flash cards and a smoke puff: loose effect cards by design),
1 out of sight; as the source. Left for C1: stand-ins, `build.py`, the actor validation, the viewer
(`tools/run_creature_review.py check`) and the in-game sheet (`kr_shared/lineup.py`), where the glow's strength is
judged under the map's sky.
