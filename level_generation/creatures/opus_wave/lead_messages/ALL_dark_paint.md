# Black holes in the paint (user, 28 Dec): applies to all five characters, not started

User: "overall shadings are too saturated, like pitch black there?" Arrows: warrior's sockets, mouth and inside of the boots; lich's sockets and
the inside of the hood beside the jaw; archer's inside of the hood beside brow and jaw.

Measured with `opus_wave/leadg_dark.py <glb>...` (run with claude_shared/gltf_venv/bin/python): share of the LOD0 surface whose brightest base colour
channel is below 32, body / head. The cause is the paint, not the viewer's light.

| | installed | ours |
|---|---|---|
| mm7_m398 | 0.6 % | 32.8 / 32.0 % |
| mm7_m270 | 17.7 % | 39.3 / 38.9 % |
| mm8_m628 | 10.7 % | 37.8 / 55.9 % |
| mm6_ske | 1.2 % | 2.5 / 23.8 % |
| mm8_m468 | 0.1 % | 6.8 / 13.9 % |

The figures count hidden inner faces too. The sprites have black sockets and mouths, but as small spots (3 to 6.5 % of the head picture below 32).

Lead's proposal: holes stay dark but show form and material. Base colour only: a smooth gradient from the rim into the depth, in the hue of the
material (bone: dark brown; mail and steel: dark grey; boots: dark leather or steel). Deepest point about 28 to 40 in the brightest channel, most of
the lining 45 to 65, nothing at 0 to 16. On all tiers and all levels, LOD1 to LOD3 too. Mesh, clips and skeleton stay identical. Teeth and glowing
eyes must stay as readable at 3 to 10 m as now. Check in the viewer, by day and in a dungeon, beside the installed model and the sprite.

mm7_m398 was finished and is reopened for this only. The user has not seen a repaired example yet: do one first and show it.

Cause (corrected 28 Dec, 11:45): the base colour alone. Linings were painted at 4 to 10, the skull was shaded twice. The red channel of our ORM maps is the
highlight mask (`openyamm_specular_mask`), NOT occlusion: a low value there takes no ambient light, leave it as it is. Anything I wrote about an
occlusion floor is void. Sample on mm7_m398 seen: **strength b is chosen** (`mm7_m398_opus/review/dark/`).


## Recipe (sample b, chosen by the lead)
Files, all in `mm7_m398_opus/`: `scripts/compose.py` function `holes()`, numbers in `scripts/tune.json` `holes.b`, `scripts/swap_maps.py`, `work/dark/shots.sh`, `sheet.py`, `game_sheet.py`. sRGB, brightest channel; measured 5 / 50 / 95 %:
- Steel, hue (1, .90, .81): boots 36 / 58 / 85, gloves 50 / 72 / 85, cuirass 35 / 61 / 83, helmet 28 / 49 / 80. Back of the mouth, bone hue (1, .78, .60): 30 / 36 / 43. Inside of the breeches: the cloth keeps its paint, only its black waist part is lifted, 34 / 49.
- Linings: d = distance of the texel to the lining's open border edges that lie at a rim (edges used by one face, within 30 mm of the rim part). Value = deep + (near - deep) * exp(-(d / reach)^1.3), reach 32 to 80 mm; then 14 % of AO and a weak large-scale mottling (9 + 5 %). No noise as gradient.
- Sockets, nose, jaw: no open edge there, so the baked AO is the depth: below .42 blend to bone brown, 36 deepest to 74 at the edge. Take that colour from the paint BEFORE any darkening.
- Our skull was shaded twice: AO in the material step, then x .10 again in the holes (`skull_dark`). Look for the same: a second factor on top of AO, family gains, seam dirt, "cage" factors.
- Everything else gets a soft floor, (x^4 + f^4)^(1/4) with f 24 (ribcage 42): only creases change, paint above 64 stays.
- Freeze medians and percentiles that tier ramps use to the values from before the hole step, or the outer cloth shifts.
- Drowned at first: ribs in the slit and teeth, because the wall behind became as light as they are. Cure: the wall you look at THROUGH a hole goes to the deep end (cuirass 35, helmet 34, mouth 32, short reach), ribs x 1.5. Judge crops at 3, 5 and 10 m, not only the shares.
- Measuring: `leadg_dark.py` for the texture; visible pixels: same pose and camera for installed / before / new, share below 16 and 32 inside the figure (pixels that differ from the viewer's grey); in the game a fixed crop around the body, background included. Paint fine but pixel black = light: test once with a flat debug colour per part.
- Pictures go into the finished GLB with `swap_maps.py`: it asserts that every mesh, UV, bone and clip keeps its bytes. Before you trust a game picture, `cmp` the cooked source with the GLB: one of my rounds showed a stale model.

- `wave_heavy.sh` does not pass on environment variables: set them inside the command (`wave_heavy.sh g 8 env NAME=value ...`), otherwise the bake silently uses the old paint.

- Outer cloth counts too (vampire): folds of dark cloth read as black in the viewer; the dark end of the tier ramps about 36 to 42, below 32 at most about 3 % of the cloth.

- **Judge by what one sees, not by the paint value** (lich): a wall that lies in shade as well needs more. Hood wall beside a face: visible 45 to 70; back of the mouth: visible 30 to 42; below 32 at most about 1 % of the head view in the viewer. Archer (hood) and MM6 skeleton (mouth): the same.

- If a hole stays flat whatever you paint, look at its UVs: linings often share one tiny patch (lich: 78 faces on 6 x 6 texels). They need their own chart.
