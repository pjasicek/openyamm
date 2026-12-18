# MM6-MM9 loading pages at 1920 x 1440, cooked (2026-12-18)

Every world's loading page at 1920 x 1440 (3x MM6-MM8's 640 x 480, 2.4x MM9's 800 x 600), installed as cooked
textures, with MM6's fireball and MM9's boat as progress animations. The user asked for at least 1600 x 1200, cooked,
MM9 with its boat "similar to mm6 fireball", and no new Xeen art.

## Pages

| World | Page (icon name) | Source | Progress |
|---|---|---|---|
| MM6, Xeen | `loading_mm6` | Codex restoration of MM6's `loading.pcx`, 1448 x 1086 (`../mm6_loading_20261218/raw/page_b.png`) | fireball layers |
| MM7 | `loading_mm7_1`..`_5` | accepted x2 restorations of `7load1`-`7load5` (`7load1` with its bar slot repaired) | bar |
| MM8 (engine default) | `loading1`..`loading5` | x2 restorations (copies in `sources/`); MM8's own `loading3` and `loading5` are the same picture | bar |
| MM9 | `loading_mm9` | `LOCALART/LOADSCREEN/LOADINGBG.pcx`, 800 x 600 (`native/9loadingbg.png`) | boat |

`build.py pages`: Real-ESRGAN x4plus (`tools/upscaling/`) on the source, Lanczos down to 1920 x 1440, blended with a
plain Lanczos resize of the same source (ESRGAN weight 0.6-0.8): ESRGAN alone over-sharpens painted rock and foliage.
Codex image generation returns at most 1448 x 1086 for a 4:3 page, so an upscaler is needed for this size anyway.

## Animation layers

`world.yml` `loadingAnimations` (`WorldLoadingLayer`, `LoadingOverlayScreen`): positions in the page's 640 x 480
units; each layer image is drawn at its page's scale, so layers are made at the page's resolution. Even pixel sides,
because the x2 icon tier halves them.

- MM6 (`build.py layers`): the four overlay states rebuilt at 3x from the Codex returns of the x2 work
  (`../mm6_loading_20261218/raw/`), same registration and difference mask as its `compose.py`; the fireball is the
  restored x2 icon at 1.5x. Icons `loading_mm6_wom1`, `loading_mm6_wom2`, `loading_mm6_dem1`, `loading_mm6_dem2`,
  `loading_mm6_fireball` (engine).
- MM9: `loading_mm9_boat` (`worlds/mm9/icons_x2`), Codex restoration of `LOADINGBOAT-RIGHT.pcx`
  ([brief](CODEX_BRIEF_BOAT.md), `raw/codex/boat.png`), magenta keyed out with edge unmixing. `LOADINGCOORDS.txt`:
  "Boat Space 298x 346y 209x36", so the boat's left edge goes from x 298 to 463 (298 + 209 - 44), times 0.8 in page
  units. The original moved it back and forth on a timer (LOADINGBOAT-LEFT is the exact mirror, unused here); deciders
  (2, agreed) ruled one trip, left to right, driven by progress, like MM6's fireball.
- Xeen: MM6's page and layers, repeated in `worlds/xeen/world.yml` (deciders (2), agreed; D-256 in
  `devdocs/xeen/DECISIONS.md`).

## Install and cook

Page PNGs are sources in `assets_source/engine/icons_x2/loading*.png` and
`assets_source/worlds/mm9/icons_x2/loading*.png`; `tools/cook_ui_textures.py` cooks them (BC7 for desktop into
`assets_dev`, ASTC for Android into `assets_cooked/android`, no mips) beside each package's icons, about 2.1-2.6 MB
each, and the packager replaces them per profile like the Obsidian art. The animation layers are cooked
the same way, under the same `loading` prefix. `assets_dev` holds no PNG of either.

After changing a page or layer: copy it to `assets_source`, then `tools/cook_ui_textures.py` and
`tools/cook_ui_textures.py --profile android`.

## Check

`review/`: `loading_mm6_steps.png`, `loading_mm9_steps.png` (all 21 steps as the engine draws them), `check.json`,
and `ingame_*.png`, real game frames. The game's own screenshots start after the loading overlay closes, so
`capture_loading.sh <world> <map> <out.mkv>` runs the game on a private Xvfb display and records it.
