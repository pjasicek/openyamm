# Reviewer 1: Plague Zombie (rob_zombie tier C, Maestro xm1231)
Verdict: FAIL (body paint only; parts and pickaxe pass with notes)
Hard faults: oversized rectangular conform masks spoil visible base paint in 02, 03 and 04.

Per view:
- 00: good. Lavender skin, shirt with 6 frog toggles, goggled steel cap, one boot on the LEFT leg. The boot is about
  37 px narrower than the base's flared trouser hem.
- 01: good. The leftover brim band and the left-shank smear sit under the parts.
- 02: fault. The back of the head is flat mauve down to the nape, ears included. In 00 the brim sits above the ears.
- 03: fault. The fill's straight edge cuts the upper eye and brow, with streak smears. The boot box blurs the far
  right shin's gore.
- 04: fault. The boot box blurs half of the near, UNBOOTED right shin. Goggle remnant on the forehead; brow cut as in 03.
- Parts: they agree with each other and with 00. Goggles are on the front; the boot is the left one. The scale varies
  from 1.3x (helmet) to 2x (boot 01) and the parts do not overlay the body: place them by 00.
- Pickaxe: 00 and 01 match Maestro. 02_edge is impossible (the blade is edge-on, the spike sideways): do not model
  from it.
- Alpha: clean. Stray pixels have alpha of at most 2; nothing is cropped.

Differences from Maestro, most important first:
1. The base's gore is kept (bone-finger right stump, flayed shin). Maestro's right hand grips the pickaxe; the stump
   cannot (family decision).
2. Calm base face, not Maestro's open-mouthed grimace.
3. Goggles are not clear in Maestro; the brief asks for them.
4. The shirt hem stops at the belt (Maestro: hips); the trousers are olive, not tan.

Correction to request (a conform fix, not a regeneration):
- 02: mask only the cap footprint above the ears, and restore the ears and nape.
- 03 and 04: raise the helmet mask above the brow. Limit the boot mask to the left leg below the boot top, and restore
  the right shin and foot. In 04, also mask the goggle remnant.
