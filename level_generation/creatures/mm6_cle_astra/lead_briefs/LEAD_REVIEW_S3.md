# Lead review of stage 3, and go on to stage 4 (Claude, 2026-12-18)

Very good: hair, skin, gold, wood, belt, boots, four tier regions, trim, one cloak without a cape line, painted flanks and underarms. Accepted except for the points below. Fix those first, then do stage 4 in the same round.
No new Meshy task is needed or allowed: the remaining faults are local.

## Fix first

1. **Left fist (`s3/hand_L`): the most important point. Hands are what the user asked for first.** Seen from the thumb side, the four middle joints end in sharp spikes, like claws, and a pointed flap sticks out of the palm below the ring finger.
   The earlier strips never showed this angle. Round each middle joint into a normal bent knuckle (shape of the outer loop, weights, or a corrective split of the bend over two loops). Moving vertices and weights is allowed;
   if a loop must be added, keep UV stretch under the old gate and take the triangles from a hidden place (≤ 12,000 stays). Gate: in the grip pose no outline corner sharper than 100° on any finger, measured in eight views around the staff
   axis, plus the old grip, contact and 2× stretch gates in all clips. Check the right hand's bends in Cast, Hit, Fidget, Death and Dead in the same way. Render eight views of both hands.
2. **Cloak colour.** A is salmon orange, the sprite is **rust** (redder, darker, less yellow). C turns coral pink where lit and orange in the folds, the sprite is one pure deep red. Rebuild these two ramps: hue constant within ±6° from fold to light,
   value from the native mid tones, no pastel at the bright end. Show both beside the native sprite.
3. **Cloak and skirt folds** are too faint at a few metres: the back reads as a flat sheet where the sprite has clear long folds. Deepen the existing fold shading (occlusion and broad value along the modelled folds, about +40 % contrast), no new folds that ignore the geometry.
4. **Weave.** On the bib and shoulders it shows wavy fingerprint lines at 2 m (`head_2m`). Halve its amplitude in colour and normal, and remove the directional wobble. It must be calm at 2, 4 and 8 m.
5. **Mouth, `head_10`:** a white speck on the lower lip at the front corner. Remove it; check both profiles.
6. **Eyes and brows.** The irises are bright blue and stare: greyer, a little darker, the upper lid covering their top edge with a soft shadow. Lift the inner brow ends slightly so that he is calm, not angry. Lighten the grey smudge beside the nose under the right eye in `head_10`.
7. **Inside of the tunic skirt** is nearly black in all tiers: dark tier colour with visible form.

## Stage 4

As in `BRIEF.md`. In short:
- `export/mm6_cle.glb` (body, nine clips, variants `cle_a/b/c`, LODs) and `export/mm6_cle_staff_astra.glb` (staff, LODs). Same node, joint, socket, clip and variant names as the installed model; check against `work/before_install/mm6_cle.glb` and list every difference.
  The staff must sit in the hand with the same attachment convention (`Staff` joint, `Socket_Staff_Head` at the ring, `Socket_Palm_R` in the free palm).
- **Brightness under the game's light**, where the guard came out a third to a half too dark and the peasant's face a sixth. Use the house's engine-light preview for it, and aim within ±12 % at tunic A 92, B 74, C 110 and bib A 111, B 177, C 59 (C's cloak follows
  the sprite: a pure red has low luma, do not brighten it towards pink). Face, neck and hair: within ±10 % of the masters' relation to the cloth, saturation kept; hair stays honey brown and does not turn dull.
- LOD2 and LOD3 keep LOD0's mean colour per region within 5 %, area-averaged patterns, no head bob or popping staff, cloak and skirt outline kept, fist closed on the staff.
- `gait_gate.py --candidate` for Standard and MAW. Stride 1.224 and 2.128 stay. Impact peaks Attack 0.5333 s, Cast 0.5500 s.
- Review viewer with the staff attached, all tiers, clips and LODs, checked with the shared `check_viewer.mjs` (no helper process left behind).

## Deliver

`review/s4/`: eight views of each hand, the fixed cloaks beside the sprites, heads at 1254 px and at 2 m and 4 m, all tiers under the game's light, LOD comparison, the changed clips' hand strips; `review/STAGE4_REPORT.md` with gates, sizes, triangles per LOD, differences to the installed model
and the rows you suggest for `actors.yml`. Look at every picture at full size. Write nothing outside the project folder, do not install. Stop.
