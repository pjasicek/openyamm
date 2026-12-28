# What the first skeleton taught (lead G, 26 December 2026)

From the early shape review of `mm7_m398`. Bodies of `mm6_ske` and `mm8_m628` start with this list. You may copy `mm7_m398_opus/scripts/{sdf,geo,skel,skull,trunk,limbs,rig,clay}.py` into your own scripts folder as a start for method and bone profiles. **Skull, proportions, hands and final meshes are your own**, from your own sprite.

What worked: raw bitmaps on a grid with metres per pixel before the first vertex; sculpted parts (distance field), then a laid game mesh per part; every bone rigid on one joint; pose compared with four bitmaps of the same frame at equal height.

Also useful from its STOP A: `mm7_m398_opus/HANDOFF.md`, section "For the two other skeletons" (rigid bones, neck in profile, death by physics, see-through).

What went wrong, check it before you show anything:

1. **Sky through the skull.** Eye sockets, nose, temple and mouth get closed dark grounds. Look from front, both three-quarter views, side, below.
2. **Floating parts:** anything that sits on something else is tested for a gap from every side.
3. **Jaw as thin sheets.** Body and branch have real thickness, the joint sits in front of the ear, width as on the sprite. Measure how far the mouth is open: it was twice too far.
4. **Peg teeth.** Crowns with a slight curve that grow out of a gum line of bone; no even gaps. If the sprite shows only a dark slit, teeth stay small.
5. **Splinters at the joints** (elbow, jaw, knee) after the reduction to the game mesh: thin flakes of 1 to 3 triangles. Lay the joint by hand: two forms that fit into each other.
6. **Box hands.** Palm and back of the hand are the first thing seen on a weapon hand: metacarpals or a rounded plate, thumb base, a wrist without a step.
7. (Withdrawn: the hair-thin lines came from the shadows of the picture tool, which are off now.)
8. **Blade ends:** taper as on the sprite, sharp tip.

Look at your own mesh with `opus_wave/leadg_stills.sh <body.glb> <out dir> <clip:frame> <shots> [held.glb=node ...]` (15 s for eleven large pictures, `MODE=grey`; shots `name=az:el` or `name=az:el:bone:metres`).
