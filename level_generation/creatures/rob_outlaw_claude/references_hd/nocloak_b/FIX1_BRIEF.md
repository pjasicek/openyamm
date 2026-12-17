# Outlaw no-cloak tier B (Cutthroat, Maestro xm1209): targeted fix 1 (review r1, 2026-12-11)

The five tier B masters passed the outline gate but not the paint review. This is a targeted EDIT of each current
master, not a new drawing.

## Inputs

1-5. The current tier B masters, in the order 00_three_quarter, 01_front, 02_back, 03_left, 04_right
     (`nocloak_b/raw/before_fix1/`). Each is 1024x1536 RGBA; its outline is exact and final.
6.   Maestro's xm1209 sheet (transparent PNG, palette index 0 is background): views 0 front, 1 front three-quarter,
     2 the figure's RIGHT side, 3 rear three-quarter, 4 back. In view 0 the figure's right hand is on the IMAGE LEFT.
7.   The same sheet's upper bodies enlarged 1.7x: the white wrap on the right upper arm only, the dark mail sleeves
     and the dark mail skirt from the belt down.

## Keep exactly as they are

Every outline pixel, the canvas, scale and position. The hood's shape, ragged mantle hem and colour, the black mask,
the eyes. The studded brown jerkin ABOVE the belt with its X straps (front and back) and the painted pauldrons. The
belt and buckle, the pouch, the dagger sheath. The wrist bracers with their white trims, the hands, the boots.

## Change

1. **Skirt.** Everything below the belt, down to the hem, is mail: front, both sides and back, the same chain mail as
   the sleeves. No studded leather and no leather band under the belt anywhere. In 00 and 01 keep a dark
   centre-front slit line in the mail skirt, as in Maestro. The belt, pouch and sheath stay painted over the mail.
2. **Arm wrap.** The white cloth wrap is on the figure's RIGHT upper arm only (Maestro views 0, 2 and 4). Where a wrap
   goes, paint that band as the mail sleeve, continuous with the mail above and below it.
   - 00_three_quarter and 01_front: keep the wrap on the IMAGE-LEFT arm; the image-right arm has none.
   - 02_back: keep the wrap on the IMAGE-RIGHT arm; the image-left arm has none.
   - 03_left (faces image left, so the near arm is the figure's LEFT arm): no wrap.
   - 04_right (faces image right, so the near arm is the figure's RIGHT arm): keep the wrap.
3. **Mail colour.** All mail (sleeves and skirt) is Maestro's dark slate grey with a slight blue-teal lean, not silver
   and not bright steel: mid-tone about RGB (45, 52, 55), shadows about (25, 29, 31), ring highlights no brighter
   than about (110, 118, 120). Keep a fine, even ring texture.
4. **Leggings.** From the current red-leaning magenta to Maestro's violet purple, with blue at least equal to red:
   mid-tone about RGB (95, 20, 120), shadows about (45, 0, 60), the glossy highlights kept but violet (about
   (170, 110, 200)), not pink.
5. **Hood (mild).** Calm the embossed brocade and lattice texture toward plain light-grey cloth with soft folds; keep
   the colour, shading, ragged hem and shape exactly.

## Process

- Make 00_three_quarter first. Then make 01, 02, 03 and 04, each matching the new 00's mail colour, ring size,
  legging colour and hood cloth.
- One generation per view, with no corrective regenerations (coordinator's order).
- Compare each return's alpha with its input's alpha (IoU) and note it. Claude conforms the outline afterwards.
- Keep each return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha.
- Raw returns go in `nocloak_b/raw/` named `fix1_<view>`. The selected outputs overwrite `nocloak_b/<view>`.
- Append to `nocloak_b/generation_runs.json`, build `nocloak_b/selected_views_review.png` of the five views, and stop.
