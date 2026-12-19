# Lead review of stage 1 (Claude, 2026-12-18)

Good: the helmet (bands, studs, nasal), both fists on the shaft, forearms, cuffs, belt, hauberk length and front
split, overall proportions. Keep them. The gates pass, but the points below are visible in the full-size renders.
Fix them (stage 1b), then continue straight into stage 2 without stopping.

## Stage 1b: fixes

1. **Coif is a rigid bucket** (`collar`, `clay_02`, `clay_03`, `comparison`). It is a straight cylinder cut off
   level, with a dark gap between its lower edge and the hauberk at the sides and back. Mail is heavy and hangs: let
   it narrow slightly under the jaw, then flare and **lie on the shoulders, chest and upper back** with a soft,
   uneven lower edge touching the hauberk all round. Keep the bib shape over the chin and the V of the collar as in
   `01`/`00`. The two vertical ridges beside the bib start and end in sharp points: make them an overlapping mail
   edge that runs from the face opening to the hem.
   Gate: no gap over 4 mm between the coif's lower edge and the surface below it, zero intersections; no background
   or dark slit visible there from front, side, back and three-quarter at eye height.
2. **Shoulders end in corners** (`clay_01`, `clay_02`, `clay_03`). The hauberk has a flat shelf at the collar with a
   hard peak on each side, then a straight slope. The masters have a continuous trapezius-to-deltoid curve. Rebuild
   it round, and round the angular outline of the upper back and seat in the side view (too few rings there).
   Gate: front, back and side outline overlays at the shoulders within 1.5 % of body height.
3. **Eyes** (`clay_06`, `clay_07`). The irises are rounded squares. Make them round, partly covered by the upper lid,
   both looking straight ahead at the same height. The skin round them is a flat plate: set the sockets in under the
   brow, give the nose bridge volume beside the nasal bar, and let the cheekbones round into the coif. Brows are drawn
   as thin dark arcs: keep a soft brow ridge and leave the brow itself to the texture.
4. **Trouser folds** (`clay_01`, `clay_03`, `comparison`). The knee and ankle folds are horizontal rings that
   scallop the outline on both sides, the same on both legs. The masters have nearly straight outlines, with shallow
   diagonal folds behind the knee and a soft break over the shoe. Rework them as asymmetric diagonal folds that fade
   out before the outline; left and right should differ.
5. **Shoes** (`clay_00`, `clay_03`, `standing`). Blocky, with an angular toe and an underside that looks cut out at
   the instep. Rounded toe, a continuous sole of even thickness, a low separate heel, flat contact with the floor.
6. **Hands** (small). The palm is flat: add the thenar and little-finger pads. Soften the sharp triangular crease at
   the thumb base in the fist (`fist_thumb_*`) and the faceted knuckle webs on the back (`open_back_*`). Repeat the
   finger-separation test and both shaft trials.
7. **Budget.** Keep LOD0 ≤ 12,000. Take triangles from the helmet (2,412; the studs can be much cheaper), not from
   hands, eyes or the bending areas.

Re-run Gate S1, re-render the whole stage 1 set, keep the old pictures as `review/before_1b/`, and write
`review/STAGE1B_REPORT.md` with before/after of the head, collar, shoulders, trousers and shoes.

## Then stage 2 (rig and animate) of `BRIEF.md`, completely

Points to watch, besides the brief:

- **Read the installed guard's clips before writing your own chain.** Its final exported motion
  (`assets_source/worlds/mm6/models/mm6_gua.glb`, read only) already has MM9's clips with the grips, wrist roll and
  re-timing solved. Compare your result with it in every clip.
- **Halberd in Standing.** In `standing.png` the back spike passes in front of his shoulder and chest. In the real
  Standing, Fidget and gaits the head of the halberd must be clear of helmet, shoulder and arm (aim for 5 cm), with the
  crescent leading the blows in Attack and Attack2.
- **Shoulder.** Your quick pose creased it. The A-pose is about 36° and MM9 lowers the arms close to the body, so show
  close-ups of both shoulders and armpits in Standing, Walk2 and at the top of Attack: no collapse, no sleeve or mail
  cutting through the arm.
- **Coif.** It now rests on the shoulders, so it must slide, not tear or sink in, when the head turns. The game turns
  Neck and Head by up to 60° yaw and 35° pitch on top of the clip: test those extremes over Standing as well.
- **Mail skirt.** No bell in the gaits and no thigh through the mail; the front split opens naturally with the step.
- **Death and Dead.** The halberd, hands and hem must rest on the floor, not under it or floating above it.

Write `review/STAGE2_REPORT.md` with the gate numbers, the per-clip contact strips, and clay close-ups of head, hands
and shoulders in pose. Then stop. No UVs, no Meshy.
