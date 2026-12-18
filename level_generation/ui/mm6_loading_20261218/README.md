# MM6 and MM7 loading screens, 2026-12-18

> Superseded the same day: the installed page and layers are the 1920 x 1440 rebuild in
> [loading_hires_20261218](../loading_hires_20261218/README.md), which uses this folder's Codex returns. The
> reverse engineering below still holds.

MM6 and MM7 maps showed the engine's MM8 loading pages (`loading1`-`loading5`): no MM6-MM8 world declared its own.
Now `worlds/mm7/world.yml` lists MM7's five pages and `worlds/mm6/world.yml` MM6's page with its own progress
animation (`loadingAnimations`, drawn by `LoadingOverlayScreen` in place of the bar).

## MM6: how the original animated its loading

MM6.exe (patched, sha256 `fe3adb9e…`, `reference/Misc-MM8Patch-2.5.7/MMPatches/Install/MM6patch/Files/MM6.exe`):
`0x438c30` loads `loading.pcx` (MMerge's `6load1.pcx`), `womover.pcx`, `demover.pcx`, `womover2.pcx`, `demover2.pcx`
and the `fireball` icon, sets 20 steps, and `0x438e20` draws step s of 20 on the 640 x 480 screen:

| Step | Drawn over the page |
|---|---|
| 0 | `womover` at (122, 151): her hand closing on a small fireball |
| 1 | `womover2` at (122, 151): the fireball released |
| 2-18 | `fireball` at x = 205 + (303 - 2 x 29)(s - 1)/17, y = 173 + 10(s - 1)/17: (219.4, 173.6) to (450, 183) |
| 19 | `demover` at (449, 56): the fireball bursts on the demon's cheek |
| 20 | `demover2` at (449, 56): his face scorched |

There is no bar. `smokover.pcx` is in the LOD but the executable never names it. The engine's progress steps are the
same twenty five-percent steps, so `world.yml` gives these layers with their steps verbatim.

## MM6 art at x2

- `native/`: the originals from `reference/mmerge_data_forus/Data/mm6.icons.lod/` (identical to the archived
  `assets_legacy/icons_20260926/engine/icons/` copies).
- Page: Codex built-in image generation ([brief](CODEX_BRIEF_PAGE.md)), two 1448 x 1086 candidates in `raw/`
  (`page_runs.json` has the prompts). Both register with the native at scale 1.0 and no offset (edge correlation
  0.919 and 0.926); **B** is selected for the closer hair, face and demon (blood streak kept), Lanczos to 1280 x 960:
  `selected/6loading.png`.
- Overlays: Codex restored each state as a 4:3 or 3:4 context crop around the patch, given the native state, the
  native page and the x2 page crop as the style reference ([brief](CODEX_BRIEF_OVERLAYS.md), `raw/overlay_runs.json`).
  [`compose.py`](compose.py) registers each return, fits its colour to the page on the unchanged pixels and blends it
  into the x2 page's own pixels only where the native state differs from the native page (dilated two native pixels,
  feathered). Outside that mask every overlay pixel equals the page, so the patches cannot seam. `review/check.json`
  records the registration and errors; `review/steps.png` and `review/steps.gif` show all 21 steps as the engine
  draws them.
- The fireball is the existing restored `fireball.png` (MM6's own icon, in `engine` and `worlds/mm6` `icons_x2`).

Installed in `assets_dev/worlds/mm6/icons_x2/` as `6loading`, `6womover`, `6womover2`, `6demover`, `6demover2`
(the `6load1` name is taken by MM6's 215 x 39 load-menu strip).

## MM7

The five pages were already restored at x2 (`engine/icons_x2/7load1`-`7load5`, accepted 2026-09-27). Pages 2-5 keep
the native bar slot at (168, 455)-(472, 474), where the engine draws `loadprog` (MM7's `7loadprog` is the same
bitmap; OpenEnroth draws it at (172, 459), ours at (173, 459)). The accepted `7load1` had painted the slot out, so
[`fix_7load1_bar.py`](fix_7load1_bar.py) copies 7load2's x2 frame and well onto it with a four-pixel feather;
`out/7load1.png` is installed.
