# Codex brief: HD prop masters for the Baa crossbow (`rob_crossbowman`, one prop shared by tiers A, B, C)

Lane L1, 2026-12-11 (user-approved "Helmets + crossbow"; `rob_crossbowman_claude/README.md` next task 2). Procedure:
`level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`. Scope: image generation only. Write ONLY into
`level_generation/creatures/rob_crossbowman_claude/references_hd/prop_crossbow/`. No builds, no Meshy.

## What it is for

The Crossbowman (706, Maestro `xm1004`), Veteran Crossbowman (707, `xm1005`) and Marksman of Baa (708, `xm1006`) all
carry the same crossbow. Lane L6 builds it as a rigid attachment in the hands, in Blender if possible; these masters are
its shape and paint authority, and the inputs of a Meshy Smart Topology and retexture if the Blender model falls short.
So **clean, flat, orthographic views of one consistent object matter more than a pretty render**.

## Native sources (all Maestro's original frames; transparent PNGs, palette index 0 is background)

1. `raw/native_crossbow_frames.png`: an enlarged sheet (x4, nearest) of the crossbow in Maestro's frames, labelled.
2. `level_generation/creatures/rise_of_baa/native/xm1004/standing_views.png` (views 0 front .. 4 back; the crossbow hangs
   in his left hand, nose down).
3. `level_generation/creatures/rise_of_baa/native/xm1004/attack_front.png` (the attack: raised, aimed level).
4. `level_generation/creatures/rise_of_baa/native/xm1006/standing_views.png` (the Marksman: the same crossbow).

## The shape, as the frames show it

- **Stock (tiller)**: a straight, fairly heavy wooden beam of warm mid-brown wood with visible grain, rectangular in
  section with softened edges, about 70 cm long. Toward the butt it deepens slightly with a gently curved underside
  (shoulder-less medieval stock, braced against the chest). A shallow groove for the bolt along the top, a dark iron
  nut (the string catch) about two thirds of the way back, and a long, thin, dark iron trigger lever under the stock
  hanging back along it.
- **Prod (bow)**: mounted across the stock's front end, perpendicular to it, in the horizontal plane of the stock. Broad,
  flat limbs, very dark (blackened steel or dark lacquered composite, satin), each limb curving forward and then
  recurving slightly at the tip; total span a little longer than the stock (about 80 cm). Small pale-tan horn nocks
  with thin brass ferrules at both tips. Bound to the stock with dark cord or an iron bridle.
- **Stirrup**: a small dark iron foot loop (a U / fork shape) on the stock's nose, in front of the prod (visible in the
  side frames as a little fork past the bow).
- **String**: thin, tan/hemp, spanned and drawn back to the nut (cocked), straight from tip to nut to tip. No bolt
  loaded.
- No ornament, no engraving, no blood, no rust; the same in all five views.

## Views (PNG, plain flat mid-grey background #808080, no shadow, no ground, soft even studio light, orthographic look)

| File | View |
|---|---|
| `00_three_quarter.png` | the whole crossbow from above-front-right, camera about 35 degrees above the stock's plane; the butt toward the lower left, the prod toward the upper right, both limbs and the string clearly visible; square canvas |
| `01_top.png` | straight down onto the top (plan view): stock horizontal, butt to the LEFT, nose to the RIGHT; the prod spans vertically at the right end, the string a V back to the nut; landscape canvas |
| `02_bottom.png` | straight up at the underside: butt to the LEFT, nose to the RIGHT (the mirror image of 01 top-to-bottom); the trigger lever visible; landscape canvas |
| `03_left_side.png` | pure side profile of the crossbow's LEFT side (camera on the shooter's left), top UP, butt to the LEFT, nose to the RIGHT; the prod seen edge-on as a thin vertical band at the nose, the stirrup just past it, the trigger lever under the stock; landscape canvas |
| `04_right_side.png` | pure side profile of the RIGHT side: top UP, butt to the RIGHT, nose to the LEFT; landscape canvas |

All five show the same object at the same proportions; 01 and 02 share an outline (mirrored top-to-bottom), 03 and 04
share an outline (mirrored left-to-right). Leave a generous margin; nothing cropped.

## Runs

- RUN 1: `00_three_quarter.png` only, from the native frames. Stop for Claude's gate.
- RUN 2 (after the gate): `01`-`04` with the selected `00` as input 1.
- At most one corrective regeneration per view; then select the draft truest to the frames and to 00. Raw returns in
  `raw/` named `<run>_*`; records in `generation_runs.json` (id, prompt, input sha256, output, selected, reason) and
  `selected_views_review.png`.
