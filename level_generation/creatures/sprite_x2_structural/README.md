# Original monster sprites at 2×, without drift

How the native MM6–MM8 monster bitmaps ([Original sprites](../../../docs/ORIGINAL_SPRITES.md)) are brought to twice
their resolution while every frame keeps its place, outline and shading. User request of 2026-12-25: ESRGAN-style
enlargement looked poor, and frames redrawn by image generation drifted, both in position and in the art itself.

## The rule

**The native frame decides everything it can show. A redraw supplies only what is finer than a native pixel.**

| Taken from the native frame | Taken from the redraw |
|---|---|
| position, pose, outline | how much lighter or darker a spot is than its close surroundings |
| shading and colour, in every palette | nothing else: its shapes, colours, light and position are discarded |

No image is generated and no upscaler runs. The redraws are the frame-by-frame image-generation sets made in
October 2026 for the earlier restoration.

## Steps (`restore_x2.py`)

1. **Read** the native palette indices from the packed native atlas, and the redraw of the same frame name.
2. **Fit each redraw to its native frame** (`register`): a dense motion field from coarse to fine. The two are compared
   by silhouette, hue ratios and local contrast (`features`), because their light and colours differ.
3. **Take the detail** (`detail`): the logarithm of brightness over a blurred copy of itself, in the redraw, moved by
   that field. A trust value falls to zero where redraw and native do not match.
4. **One master per action and view** (`chain`): the third frame's detail is carried to its neighbours along the motion
   measured between the *native* frames, which are consistent with each other. For each pixel the first source that
   can be trusted wins:
   1. the master, directly;
   2. what the neighbouring frame already has;
   3. the frame's own redraw (parts the master does not show, such as the far arm);
   4. nothing: the smooth native colour.
5. **Colour** (`colours`): native colours with the pixel blocks smoothed, times the detail. Every palette uses the same
   detail, so the tiers match. Almost white metal and fire get little detail, or they sparkle.
6. **Outline**: the native mask with its stairs smoothed. A native pixel that smoothing would drop (sparks, wisps,
   hair-thin lines) or an empty one it would fill keeps its native state.
7. **Back to the palette** (`quantise`): one index per pixel, the best fit for all the tiers' palettes together.
8. **Pack** with the native sprites' own packer and cooker, `pixels_per_logical_pixel: 2`. The game needs no change.

## Running

```sh
python restore_x2.py OUTPUT                  # every family that has a redraw
python restore_x2.py OUTPUT mm6_gob m406     # some
tools/run_game.sh --isolated x2 --extra-mount OUTPUT/mount ...   # with `render original_sprites on`
```

Installing: copy `OUTPUT/mount/engine/original_sprites/atlases/<family>` to
`assets_dev/engine/original_sprites_x2/atlases/<family>` (all 192 since 2026-12-25), then run the unit tests
`*original sprites*`.

Python needs numpy, scipy and opencv. A family takes 1–4 minutes on one core; use `nice` and `tools/heavy.sh 24`.
`OUTPUT/review/<family>.png` shows native above new. `goblin_x2.py` is the first pilot, kept for its numbers only.

## Reading `OUTPUT/report/<family>.json`

| Value | Meaning | Look closer when |
|---|---|---|
| `centre_shift_px` | largest shift of a frame's centre, native pixels | over 0.3 |
| `outline_overlap` | worst frame, overlap of old and new outline | under 0.98 (thin or loose shapes) |
| `stick_native`, `stick_redraw`, `stick_new` | does fine detail stay on the body between neighbouring frames: in the original, the redraw, the result (1 is perfect) | `stick_new` far under `stick_native` |
| `trust` / `worst_trust` | share of redraw detail used, mean and worst frame | `worst_trust` under 0.5: that frame is mostly smoothed native |
| `tracked` | share of detail that came from the master rather than the frame's own redraw | low on fast or turning motion |
| `palette_error` | error of the return to 256 colours, of 255 | over 8 |

The numbers do not replace watching the animation.

## Redraw sources

HD masters (`references_hd/`) are **not** a source: one neutral pose, no weapon, other proportions. The method needs a
redraw per frame, or at least one per action and view.

- **MM6:** `assets_legacy/sprites_new_mm6_20261015/<family>`, all 59 families.
- **MM7, MM8:** `redraws_mm7_mm8.json` names the folder of all 133 families. 92 are the project folders themselves.
- **The other 41** had lost their finished PNGs. `recover_redraws.py OUTPUT` cuts them out of the raw Codex sheets again:
  each project's `registration.json` gives a frame's sheet (SHA-256), rectangle, scale and offset, and the sheets are
  found by content in `~/.codex*/generated_images`. The result is in `output/mm78_redraws_recovered` (1.4 GB). **Do not
  clean the Codex folders:** they are the only source of these 41.
- **Frames without a redraw** (`m422` 53 of 118, `m504` 8, `m496` 4) take their detail from their neighbours, or from the
  best fitting drawing of the same view; where nothing fits they are smoothed native. The video-upscaled frames of some
  projects are not used.

## Results of 2026-12-25

- **MM6, all 59 families, 3,184 drawings:** worst centre shift 0.27 native pixels (air elemental), 0.21 or less for the
  rest; outline overlap 0.989 or better except the air (0.959) and fire (0.967) elementals. In 57 of 59 families fine
  detail stays on the body better than in the redraws; the air and fire elementals have no steady surface to follow.
- **Weak spots:** the ooze (trust 0.45) and the land dragon (0.60) take little detail, so they are mostly smoothed
  native. Lone pixels round the air and fire elementals can come out too dark.
- **MM7 and MM8, all 133 families, 15,338 drawings:** worst centre shift 0.43 native pixels (`m432`; `m508` 0.40,
  `m174` 0.39), under 0.3 for the rest; outline overlap 0.98 or better except bodies of sparks and lightning
  (`m528` 0.88, `m508` 0.92, `m206` 0.94).
- **Weak spots there:** `m422` (the vampire, trust 0.13), `m476` (0.23), `m230` (0.28), `m262` (0.45), `m472` (0.50) and
  `m442` (0.53) take little detail, so they are mostly smoothed native.
- Installed in `assets_dev/engine/original_sprites_x2`; working files in `output/mm6_x2_20261225` and
  `output/mm78_x2_20261225`.

## Size and colour depth

| | MM6 on disk | Video memory per creature, all tiers |
|---|---|---|
| Native 1×, 8-bit | 38 MB | about 2.6 MB |
| **2×, 8-bit indices + palettes (built)** | **120 MB** (MM7 and MM8: 341 MB, all three 461 MB) | **about 10.5 MB** |
| 2×, native index + 8-bit detail, multiplied in the shader (estimate) | 130–150 MB | about 13 MB |
| 2×, 32-bit colour per tier (estimate from 12 frames) | 1.2–1.6 GB | about 125 MB |

- Eight bits lose 2–9 of 255 per colour channel on average (4 for most). Side by side at 3× zoom it is hard to see:
  `output/mm6_x2_20261225/depth_*_8bit_top_truecolour_bottom.png`.
- **Packing on disk is near its limit:** empty atlas space compresses to almost nothing. Stronger Zstandard saves 3–6 %,
  xz 10–13 % (and loads slower), reordering the palette nothing.
- **Video memory has room:** rectangles fill 83–87 % of a page, but the figure only 32–50 %. Storing only the 16×16
  blocks that hold something would take 38–58 % off, at the price of a more complex sprite draw.
