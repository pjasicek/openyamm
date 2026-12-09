# MM7/MM8 minimaps: the Arcane guilds drawn over the accepted art (2026-12-09)

The MM7 and MM8 minimaps are ESRGAN upscales of the native paintings ([ESRGAN revision](../esrgan_study_20260928/README.md)),
not renders of the current geometry, so a new building cannot be captured. Instead `overlay.py` draws the guild's
installed BModels top-down in the painting's own building style and composites only them onto the accepted x2 image.
Every pixel outside the guild's box stays as it was (`validation.json`).

| Map | Town | Changed pixels |
|---|---|---|
| `7out02` | Harmondale | 308 |
| `7out06` | the Bracada Desert | 378 |
| `out02` | Ravenshore | 381 |

[All three before/after](before_after_all.png) · per map: `maps/<world>/<map>/before_after.png`, `calibration.png`

## Style (`style.json`, recorded as `approved_recipe.json`)

- One building tone per map, measured from the painting: the lit half of the pixels under the town's BModels that
  the painting shows as buildings (at least 30 brighter than the ground around them; Harmondale's ruined fort is
  not painted), preferring buildings that share the guild's textures (its kit), nearest first.
- Faces seen from above shaded by slope, light from the north-west; walls add nothing.
- A cast shadow to the south-east from a height capped at 450 (the painting's shadows are short whatever the
  height), only on the ground: never on a neighbouring BModel's footprint.
- Drawn at 8x the x2 grid, reduced by box filter, 0.6 px blur at the edited pixels to match the ESRGAN softness.
- Check: `overlay.py --calibrate` draws the reference buildings over themselves (`calibration.png`: native | drawn).

## Use for another building on an MM7/MM8 map

1. Install the map, then add its entry to `MAPS` and the BModel names to `GUILD_MODELS` in `overlay.py` (or copy
   this folder into a new dated revision: a published revision is immutable).
2. `python3 -I overlay.py --calibrate`, look at the sheets, then `python3 -I overlay.py` (writes x2, master,
   sources, exports, scope and validation).
3. Look at `before_after.png`, write `visual_review.json`, then
   `python3 -B level_generation/minimaps/publish.py --workspace <this folder> [--apply]` (`method.json` labels the
   method in the ledger).
4. Install: `deploy_icons.py --install` when its check passes. On 2026-12-09 it refused on unrelated runtime icon
   drift (`engine--icons--sp21a10.bmp` and others), so the five Arcane minimaps (these three and the two MM6 ones of
   [mm6_arcane_20261209](../mm6_arcane_20261209/README.md)) were installed one by one with the deployer's checks:
   `installed.json`.
