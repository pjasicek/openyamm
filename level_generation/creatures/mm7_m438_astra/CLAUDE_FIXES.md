# Fix log of mm7_m438 (MM7 zombie), Claude round, December 2026

What was wrong in the model as Astra delivered it (STOP B3), why, and what repaired it. Lengths in mm in the bind pose
(z up, front -y, his right -x). All scripts of the round are in `scripts/claude/`, all measured values were read there.
Pictures: `review/claude/fixes/F<n>_before.jpg` and `F<n>_after.jpg` for F4 and F8 to F11 (Astra's mesh and the new one, same pose, same camera, plain colours); F1 `review/claude/stopA/attack_side.jpg` (rows old and new); F12 `review/claude/stopA/detailed_grey_close.jpg`. F2, F3, F5, F6, F7 and F13 were made and repaired within this round; no picture of the fault was kept. F15 to F22: STOP A of this round against the corrected mesh, grey. F23 to F27: Astra's STOP B3 against the candidate, textured. F28 to F32: faults of this round and what the lead's review list of 26 December turned up. State: STOP B, near model painted, no far levels.

F68 to F75: paint round (STOP C2). Pictures of F68 to F73 by `scripts/claude/fixpics6.py` (before = `work/before_final1/ready`), of F74 by `tx_zoom.py`. F75 was made and repaired in this round; no picture of the fault was kept.

F35 to F49 and F53: repairs after review pass 1 (`review/final/merged_1.md`), before = the version the reviewers saw (`work/before_final1/`), grey; F50 to F52, F54 and F55 were made and repaired in the same pass. Pictures of this pass: `scripts/claude/fixpics4.py`; state STOP C1.

Rebuild, in this order: `sim.py` (Blender, through `leadf_heavy.sh`), `headform.py` (partuv_venv, slow), `flesh.py` (with `claude_shared/partuv_venv`),
`skin.py`, `assemble.py`, `blow.py C`, `raise.py work/cand/attack_C.glb work/cand/raised0.glb 9`, `hitstep.py work/cand/raised0.glb work/cand/raised1.glb`, `stance.py work/cand/raised1.glb work/cand/raised.glb` (needs the new `work/body.npz`), `clay.py`. Boards beside the sprite: `stopc.py <folder>`.
After the freeze: `softplaces.py` (keeps the painted shape as `work/f2/body_paint.npz`) and `tx_collar.py`.
Then the textures: `tx_freeze.py`, `tx_lining.py`, `tx_uv.py` (Blender), `tx_bake.py`, `tx_views.py`, `tx_codex.sh <set>`, `tx_project.py`, `tx_merge.py`, `tx_maps.py` (numbers in `tune.json`), `tx_export.py --ready`. Since STOP E between `tx_collar.py` and `tx_maps.py`: `shape3.py`, `patchfix.py` twice, `clay.py`, copy of `export/mm7_m438.glb` to `work/f2/clay.glb`; after `tx_maps.py`: `far3.py` (LOD1 to LOD3, shadows, their textures), then `tx_export.py --ready`; checks `clothgate.py`, `corpse.py`, `farlook.py`. Game: `game.sh`, colours `gamelum.py`. A changed clip alone needs only `clay.py`, a copy of `export/mm7_m438.glb` to `work/f2/clay.glb` and `tx_export.py`. Pictures: `look.py`, `strip.py`, `film.py`. Gates: `clear.py`,
`thickness.py <out.png> limbs.json`, `energy.sh`.

### F1. The blow with the severed arm stops dead in the air instead of running through the player
- Seen: Attack, side view, frames 18 to 22 of 51. The arm brakes on the hit frame and then drifts sideways a second time.      Severity: high
- Cause: `scripts/motion.py` gives the donor clip a weight of only 0.18 during the cut. The rest is hand-set keys, and the last strong key is the hit itself.
- Fix: `blow.py`. One donor blow at full weight for trunk, both arms and weapon direction. Four donors were tried on the own body (`work/attack_donors.json`, names not in git): A too low and short, B straight overhead, D a good coil but a sword cut, C chosen. C is a zombie's own blow, nearest to the sprite (overhead, forward at face height, across to his right). Timing warped so that the hit stays on frame 18. Feet planted with IK, one short step of the right foot, hips two frames ahead of the chest.
- Proof: speed of the club's end, frames 18 to 22, before 20.8, 6.4, 2.6, 3.3, 5.4 m/s (a stop and a second start); after 25.5, 13.2, 7.7, 6.4, 5.0 m/s. Height of the club's end at the hit 0.96 m before, 1.37 m after (the sprite strikes at the face). Hips, chest, upper arm and club peak on frames 15, 17, 18, 18. Length 1.70 s and hit 0.600 s are unchanged.
- Rule: one frame after the hit the weapon's end keeps at least half of its top speed, two frames after it a quarter. A donor clip in a blow has weight 1, or it is not used.
- Catch it earlier: STOP A of the clips, `scripts/claude/energy.sh <glb>`, column "tip speed" from the hit to four frames after it.

### F2. A donor that strikes with the bare hand gives a club that leads the hand
- Seen: first version of candidate C, side view, frames 12 to 17: the club points at the player during the wind-up.      Severity: high
- Cause: a bare-handed donor's hand axis says nothing about a weapon.
- Fix: own direction track for the club in `OPT['C']['club']`: behind the head on frames 12 to 16, trailing the fist on 17, passing it on 18. The wrist is limited to 54 degrees.
- Proof: side strip, frames 14 to 18. The club's end is 0.64 m behind him on frame 14 and 1.09 m in front on frame 18. The angle between the direction of the club and the line to the player falls from 148 to 44 degrees between frames 16 and 18.
- Rule: with a bare-handed donor take the body and the arm only. Set the weapon direction yourself: back at the top, trailing at the start of the cut, on the line at the hit.
- Catch it earlier: strip from the side, frames top to hit, before the numbers.

### F3. The shoulder skin twists during the wind-up
- Seen: `motion_trace/scan.py` flag SPIN on Attack: upper arm turned 46 degrees about its own axis within 0.1 s while it swung only 13.      Severity: medium
- Cause: the retarget takes the turn of the upper arm from the elbow plane, which flips quickly while the arm is nearly straight.
- Fix: `blow.py`, end of `solve`: the spin about the bone's own axis is summed up, smoothed with a Gaussian of 4.5 frames and put back. The swing and the forearm are untouched.
- Proof: 46 degrees (swing 13) before, 29 degrees after, no flag.
- Rule: run `motion_trace/scan.py` on every new clip. Smooth the spin alone, never the whole rotation, or the blow loses its speed.
- Catch it earlier: the same scan, before the first film.

### F4. Trousers with regular ripples, painted holes and a gap in the crotch
- Seen: `fixes/F4_before.jpg`, front and back. Ripples round the knee and hem, red spots instead of holes, background visible through the crotch.      Severity: high
- Cause: `scripts/anatomy.py`, `trousers`: the folds are sums of sines round the leg, so they repeat. The holes are vertex colours on closed cloth.
- Fix: `sim.py`: cloth run in Blender. The rest shape is a straight leg 13 % longer and 9 % wider than the pose, so slack has to go somewhere. Hem and knee lightly pinned, foot taken out of the collider, 60 frames, about 3 minutes. Then `assemble.py`: `folds` (crotch pull lines, rolls at the knee, stack above the hem, 3 to 5.5 mm, with noise in the phase), `stitch_relief` (seams, hem, gathers, two patches), `tear` and `hemline` cut real holes along a noise field, `finish_rim` turns the edge in (3.2 mm thick in the detailed mesh), `behind` puts skin with a wound behind each hole, `threads`.
- Proof: `fixes/F4_after.jpg`, `stopA/detailed_grey.jpg`. Detailed trousers 404,002 triangles, game trousers 1,424. No gap in the crotch.
- Rule: a cloth run needs a rest shape larger than the body. If the rest shape already has the pose, there are no folds, whatever the settings.
- Catch it earlier: grey picture of the detailed mesh before UVs. If the folds are not there, no paint puts them there.

### F5. The torn cloth cannot be reduced: 9,958 triangles left instead of 2,000
- Seen: count after decimation of the cut trousers.      Severity: medium (cost an hour)
- Cause: MeshLab's quadric decimation keeps every point of an open border. The torn edges have 1,984 of them.
- Fix: `meshops.simplify`, a small wrapper for meshoptimizer (`work/c/meshopt.so`, compiled from the copy in `build/_deps`).
- Proof: 1,499 triangles, distance to the detailed mesh 0.64 mm on average, 1.6 mm at 95 %, 4.3 mm at most.
- Rule: reduce sheets with torn borders with meshoptimizer, not with MeshLab.
- Catch it earlier: compare the triangle count with the request after every reduction.

### F6. Pale strips cut through the trousers when the knee bends
- Seen: Attack from the player's eye, frames 12 to 20, left thigh; also Walk2.      Severity: high (made in this round)
- Cause: the skin behind each hole had weights from its own bind position, the cloth had weights from the flat pattern, so the two moved apart.
- Fix: `assemble.py` `behind`: the patch takes its weights from the nearest point of the cloth and lies 6 to 13 mm behind it.
- Proof: `stopA/attack_eye.jpg`, frames 14 to 21: no pale strip. `clear.py` reads the same 1.4 cm in every clip, also in the corpse: that is the turned-in edge of the cloth, not the patch.
- Rule: everything that lies under cloth with holes takes the weights of the cloth in front of it, not of the body.
- Catch it earlier: knee bent to the largest angle of any clip, from the front, before the first film.

### F7. Belly skin shows through the waistband
- Seen: game mesh, belt from the front.      Severity: medium (made in this round)
- Cause: the band stood 2 mm off the belly; the long triangles of the reduced belly bulge further than that.
- Fix: `clear_waist` pushes the band to 6.5 mm outside the reduced torso.
- Rule: the gap between two layers must be larger than the error of the reduction, here at least 5 mm. Test against the game mesh, not the detailed one.
- Catch it earlier: close-up of the belt on the game mesh.

### F8. Stripped shin: flat red ribbons, daylight between the bones, a red ball round the ankle
- Seen: `fixes/F8_before.jpg`.      Severity: high
- Cause: `scripts/sculpt.py` builds each rag as its own tapered ribbon with five or six sides; nothing joins them, and the ankle is one lump.
- Fix: `flesh.py` joins muscle strands, calf rags and ankle clot in one distance field with fibres along the leg; `solids.py` gives shin bone, calf bone and four tendons as separate solids. The tendon ends dive under the skin of the foot (the first version ended as a cut strip on the heel).
- Proof: `fixes/F8_after.jpg`. Flesh 504, bones 140, tendons 124 triangles.
- Rule: bone and tendon are separate shapes, flesh is one joined shape between them. Every end lies under another surface.
- Catch it earlier: grey picture from three metres and from the side.

### F9. Arm stump and end of the club: a star of facets without fibres
- Seen: `fixes/F9_before.jpg`. Attack frame 18 from the player's eye looks straight into the club's end.      Severity: medium
- Cause: `scripts/sculpt.py`, `broken`: seven rings of sixteen points with a sine on the radius. The outline was good, the surface had nothing to bake.
- Fix: `flesh.py`: distance field with a bitten, hollow end, fibres and rags, two broken bones in it. The club's closed skin is cut along a noise line (`cutl` in `assemble.py`) and ends under the flesh.
- Proof: `fixes/F9_after.jpg`. Two of my own versions were worse than Astra's: flesh just under the old skin (red scraps on a grey dome), then a flat disc with a pale ring. The knob must be wider than the arm, as on the sprite.
- Rule: if flesh replaces an end, delete the old cap and let the flesh reach over the skin's edge. Compare the outline with the version you replace.
- Catch it earlier: old and new side by side, straight along the bone (`fixpics.py`).

### F10. Limbs thinner than the sprite
- Seen: outlines over each other at equal height, front, side and back; `fixes/F10_before.jpg`.      Severity: medium
- Cause: width was never compared with the sprite. The tight left trouser leg came from my own cloth run.
- Fix: `common.py`, `warp`: one change in bind space for the game mesh and the detailed mesh, by the way along the bone; normals turned with it (`warp_normals`). Weights and skeleton stay.
- Proof: `stopA/thickness.png`, table in `README.md`. Before and after against the sprite: forearm -15 and 0 %, elbow -18 and -5 %, waist -15 and -4 %, left hem -29 and 0 %, knee flesh -20 and -7 %, neck from behind -27 and -9 %. The wrist stays 32 % under the sprite; it was 54 %.
- Rule: measure neck, elbow, forearm, wrist, waist, thigh, knee and calf square to the bone (`thickness.py`) before any UV work. Limit 10 %. One pixel of this sprite is about 5 % of a limb, so smaller differences mean nothing. Mask accepted parts out: my first neck change gave the face jowls.
- Catch it earlier: STOP A.

### F11. Headband without a knot, rope as a smooth hose
- Seen: `fixes/F11_before.jpg`.      Severity: medium
- Cause: `scripts/sculpt.py`: `band` is a plain ring; the rope is one tube with raised crests ("envelope of three twisted strands"), not three strands.
- Fix: `solids.py`: `band` (folded cloth, knot and two tails at the back, as the lead asked; the sprite shows no tails) and `rope` (three twisted strands, knot, frayed ends). Noise round a ring must repeat after one turn: use sine and cosine of the angle as input, else there is a step in front.
- Proof: `fixes/F11_after.jpg`, `stopA/detailed_grey_close.jpg`.
- Rule: a twisted rope needs strands in the detailed mesh; the game mesh may stay a five-sided hose of 32 sections.
- Catch it earlier: grey picture of the detailed mesh.

### F12. Wounds and skin existed only as paint
- Seen: chest from one metre.      Severity: medium
- Cause: the detailed skin had muscles but no wound relief, so there was nothing to bake.
- Fix: `skin.py`: eight wounds with a torn, lifted rim, 2 to 7 mm deep, fibres in the floor; veins on the arms, dry cracks in patches, creases at waist and neck. Two extra subdivisions below the neck (1.2 million points).
- Rule: wounds, veins and creases belong into the detailed mesh first, the paint follows them.
- Catch it earlier: grey picture of the chest from one metre.

### F13. A clearance or distance reading of rubbish because the search range is short
- Seen: wound patches flew 100 mm off the leg.      Severity: medium (made in this round)
- Cause: `scripts/bvh.py`, `Tree.near(p)` searches 9 mm by default and returns a meaningless triangle beyond that, without a warning.
- Fix: pass the range, `near(p, 999)`.
- Rule: always give the range, or test the returned distance against it.
- Catch it earlier: first picture after the step.

### F14. After the blow the loose hand goes through his own thigh
- Seen: Attack, frames 23 to 37, side view: the severed arm's hand sinks up to 4.6 cm into the right thigh.      Severity: medium (made in this round)
- Cause: the donor is bare-handed; its arm may hang close to the thigh, an arm with half a metre of forearm in the fist may not.
- Fix: `blow.py`, option `clear` of candidate C: the arm's direction is turned forward by up to 0.34 between frames 19 and 42.
- Proof: `clear.py`, column "club in body", Attack: 4.6 cm before, 0.0 cm after. Frames 0 to 18 unchanged.
- Rule: check the whole weapon, both ends, against trunk and legs on every frame, also in the recovery. Strips of the blow alone do not show it.
- Catch it earlier: `clear.py` directly after the retarget.

### F15. Side view: chest too far back, seat flat
- Seen: Standing, side, sprite outline over ours; `fixes/F15_before.jpg`.      Severity: medium
- Cause: the trunk was widened only for the front view; the side was never laid over the sprite.
- Fix: `common.py`, `warp`: rib cage forward, seat and upper back of the thighs fuller, same function for game and detailed mesh.
- Proof: `fixes/F15_after.jpg`, `stopB/outline_overlay.png`. Chest from the side -5 to -1 %, thigh -14 to -9 %. Arms in trunk 0.0 cm in all clips.
- Rule: outline overlay from the front AND the side at equal height before the UVs.
- Catch it earlier: STOP A.

### F16. Wrist of the club hand too thin
- Seen: `fixes/F16_before.jpg`.      Severity: medium
- Cause: Astra shaped the wrist after the grip, not after the sprite; my first widening stopped short.
- Fix: `common.py`, `warp`, wrist ring; the paint makes it swollen and bloody as on the sprite.
- Proof: `fixes/F16_after.jpg`. Front -32 to +8 %. From behind it is now 27 % too wide (the sprite shows the narrow edge of the wrist there).
- Rule: measure a wrist in two views; one width cannot fit both if hand and forearm are turned differently from the sprite.
- Catch it earlier: STOP A, `thickness.py`.

### F17. Club thin towards the torn end and carried too low
- Seen: `fixes/F17_before.jpg`.      Severity: medium
- Cause: the loose forearm was a copy of the slim living one; the hand hung with the arm.
- Fix: `solids.py` (thicker torn end), `raise.py` 9 degrees at the elbow, as a constant on top of the clip, blended out in Attack, Hit and Death.
- Proof: `fixes/F17_after.jpg`; the hand stands 18 mm higher, the accepted middle of the clips moves 0 mm.
- Rule: correct a pose with a constant turn on top of the clip; do not key it again.
- Catch it earlier: STOP A, side overlay.

### F18. Stripped calf is a smooth balloon, shin too thick
- Seen: `fixes/F18_before.jpg`.      Severity: medium
- Cause: the game mesh was reduced from a smooth muscle; torn fibres existed only in the detailed mesh.
- Fix: `flesh.py`, `solids.py`: three torn flaps in the outline, slimmer above the ankle.
- Proof: `fixes/F18_after.jpg`. Shin +17 to +9 %.
- Rule: what tears must show in the outline of the game mesh, not only in the normal map.
- Catch it earlier: STOP A, grey game mesh from behind.

### F19. Stump and club end are hollow cups with open square tubes
- Seen: `fixes/F19_before.jpg`.      Severity: high
- Cause: `solids.py` of this round built only the walls.
- Fix: flesh filled up to the bones, bones closed, six sides, a sunk marrow face.
- Proof: `fixes/F19_after.jpg`.
- Rule: look straight into every cut end from 30 cm.
- Catch it earlier: STOP A, camera on the axis of the limb.

### F20. Rope stands off his back like a hoop, belly comes through the waistband
- Seen: Attack, frames 18 to 20; `fixes/F20_before.jpg`.      Severity: high
- Cause: rope, waistband and belly had different bone weights, and the rope lay 4 to 5 mm off the cloth already in the bind pose.
- Fix: the rope takes the weights of the nearest cloth and sinks 4.5 mm (`solids.py`, `rope_path(sink)`); the trunk is drawn in 11 mm below the waistband (`assemble.py`).
- Proof: `fixes/F20_after.jpg`; `ropegap.py`, all clips: at most 2.8 mm off the cloth.
- Rule: things worn on cloth copy the weights of that cloth; skin under a waistband lies at least 10 mm inside.
- Catch it earlier: `ropegap.py` before the UVs, and the frame with the deepest bend from behind.

### F21. Left hem stands round the ankle like a plate
- Seen: `fixes/F21_before.jpg`.      Severity: medium
- Cause: the cloth run ended without the foot as an obstacle.
- Fix: `assemble.py`: the hem falls on the instep, uneven, with three tears.
- Proof: `fixes/F21_after.jpg`; hem -4 % in front.
- Rule: run cloth against the whole foot, and look at the hem from 25 degrees above.
- Catch it earlier: STOP A.

### F22. Trouser legs are smooth tubes in the game mesh
- Seen: `fixes/F22_before.jpg`.      Severity: medium
- Cause: the reduction removed every fold because each lies under its error limit.
- Fix: `assemble.py`: edges kept along the few big folds (hollow of the knee, crotch, above the hem).
- Proof: `fixes/F22_after.jpg`; 11,986 triangles in all.
- Rule: folds that show in the outline are geometry, the others normal map.
- Catch it earlier: STOP A, grey game mesh.

### F23. Trousers are a smeared green-brown film
- Seen: Standing from two metres; `fixes/F23_before.jpg`.      Severity: high
- Cause: five pictures of the whole figure; the legs were 587 px high in the source.
- Fix: `tx_sets.py`, `tx_views.py`, `tx_codex.sh`: 70 pictures in 17 sets of one part each (seat 4, legs 4, shin 6, feet 6 and so on), projected by `tx_project.py`, weave, seams, patch and mud from the paint and the detailed mesh, dirt at hem and blood round holes in `tx_maps.py`.
- Proof: `fixes/F23_after.jpg`, `stopB/render_a_legs.jpg`. Body sheet 71.9 % used (65.4 before).
- Rule: one part and one direction per picture; at least 1000 px of height per part.
- Catch it earlier: read the pixel height of each part in the source picture before projecting.

### F24. Skin is cloudy grey, mottled at the armpits
- Seen: `fixes/F24_before.jpg`.      Severity: high
- Cause: noise in the base colour instead of veins and cracks; nothing in the detailed mesh to follow.
- Fix: painted sets torso, arms, hand, face, neck, feet over the detailed skin of F12; bruises in `tx_maps.py` as broad, soft fields stronger where a surface looks down.
- Proof: `fixes/F24_after.jpg`.
- Rule: bruises need five sizes of noise (61 to 4 mm), one of them turned; two sizes show square corners (my first version did).
- Catch it earlier: skin at one metre, arm raised.

### F25. Wounds look sprayed on
- Seen: chest and shoulder; `fixes/F25_before.jpg`.      Severity: high
- Cause: red colour without relief, soft edge.
- Fix: relief of F12, wound colours in `tx_maps.py` by material and depth (dry dark rim, fresher floor, gloss only there), reddened skin 17 mm round it. The image service painted the wounds as "dried dark red-brown tissue of a stylised fantasy monster prop"; the final red is my own step. One set was refused at first (`violence`), the headband, and went through at the second try.
- Proof: `fixes/F25_after.jpg`.
- Rule: a wound needs edge, depth and gloss; let the image service paint structure and set the red yourself.
- Catch it earlier: STOP B, chest from one metre.

### F26. Muscle, tendon and bone of the stripped shin cannot be told apart
- Seen: `fixes/F26_before.jpg`.      Severity: high
- Cause: one paint for all of it, thin light streaks on the muscle.
- Fix: own material per part from the mesh (flesh, tendon, bone, clot), each with its own colour, contrast and gloss in `tune.json`; colours of a neighbouring part at the border are thrown away (`tx_merge.py`).
- Proof: `fixes/F26_after.jpg`, and `stopB/game_day.jpg` from about 3 m.
- Rule: carry a material label per texel from the detailed mesh into the grading.
- Catch it earlier: picture from 3 m.

### F27. Relief lit upside down on every map of the old model
- Seen: belly and ribs look dented from above; `fixes/F27_before.jpg` (as the game reads the map) and `F27_after.jpg` (same map, green turned).      Severity: high
- Cause: `scripts/bake.py` lays the bitangent along +v, which runs DOWN the image; the game expects +y UP the image.
- Fix: `tx_bake.py` writes green up.
- Proof: the two pictures; muscles stand out with the light from above.
- Rule: bake a known bump and look at it in the game with light from above. Probably the other Astra models have the same fault: check each `bake.py` for the sign.
- Catch it earlier: STOP B of the first Astra model.

### F28. Jagged steps in the skin tone at shoulder and neck
- Seen: made in this round; `fixes/F28_before.jpg`.      Severity: high
- Cause: every painted set has its own grey; neck triangles belonged to no picture and were filled in flat facets.
- Fix: `tx_merge.py`, `join()`: gain per set solved on the overlaps; an extra set `neck`.
- Proof: `fixes/F28_after.jpg`; steps between 0.88 and 1.18 before the matching, none visible after.
- Rule: match tones between sets on their overlap before blending; print the share of texels no picture has seen (body 0.89, club 0.85, head 0.75 seen; the rest is hidden).
- Catch it earlier: first render after the merge, neck from behind.

### F29. Blood round the holes turns grey-green in tiers B and C
- Seen: made in this round; `fixes/F29_before.jpg`.      Severity: medium
- Cause: the recolour mask covered the stained cloth.
- Fix: `tx_maps.py`: stains are taken out of the region mask. Second step: a half-stained texel is dark red itself, never brown cloth mixed with red; otherwise the part outside the mask glows orange on the black tier (`stopB/render_c_legs.jpg` shows the repaired state).
- Proof: `fixes/F29_after.jpg`.
- Rule: blood, mud and metal on recoloured cloth stay out of the mask; look at every tier.
- Catch it earlier: tier B at the holes.

### F30. In the blow he looks past the player
- Seen: Attack, frames 18 to 30, front; `fixes/F30_before.jpg`.      Severity: medium
- Cause: `blow.py` let the head follow 30 % of the turn of the chest.
- Fix: 15 %.
- Proof: `fixes/F30_after.jpg`; face off to the side at the hit 9 to 4 degrees, largest afterwards 14 to 7.
- Rule: at most 8 degrees at the hit; print it (`lessons.py`).
- Catch it earlier: STOP A.

### F31. Hit: he bends far back over two nailed soles
- Seen: Hit, frames 6 to 14, side; `fixes/F31_before.jpg`.      Severity: medium
- Cause: the donor's feet were planted for the whole clip; his weight was 3 to 5 cm behind the heels. The sprite lifts the left foot (frames na, nd).
- Fix: `hitstep.py`: left foot 23.5 cm back between frames 3 and 8, home between 14 and 20, 5.5 cm lift; only the left leg is solved again.
- Proof: `fixes/F31_after.jpg`; weight now 20 cm inside the rear heel. Feet on the floor 0.0 cm, arms in trunk 0.0.
- Rule: print the centre of mass against heels and toes for every Hit; outside the feet means a step.
- Catch it earlier: STOP A.

### F32. Skin and trousers far too light in the game
- Seen: made in this round, by day; `fixes/F32_before.jpg`.      Severity: high
- Cause: I judged the colours in my own render and in the viewer, both lighter than the game.
- Fix: original sprite, installed model and candidate shot at the same place (`game.sh day_sprite day_before day`, same for the dungeon), areas compared with `gamelum.py`, targets in `tune.json`, gain per tier on the ramps in `tx_export.py`.
- Proof: `fixes/F32_after.jpg`, `stopB/game_day.jpg`, `stopB/game_luma.txt`. Luma by day, sprite / installed / before / now: chest 66 / 117 / 136 / 108, brown cloth 45 / 46 / 79 / 60, black cloth 12 / 24 / 56 / 43, grey cloth 117 / 84 / 109 / 116. Dungeon chest 27 / 31 / 35 / 26.
- Rule: set the grade in the game beside the sprite before any other colour work.
- Catch it earlier: first game picture.

### F33. Inside of hem, waistband and headband reads as a black hole
- Seen: Walk2 and Death at the left hem, headband from above.      Severity: low (made in this round)
- Cause: the lining was a dark flat brown, multiplied by the occlusion.
- Fix: `tx_maps.py`, `col[lin]`: 20 % lighter, matt (roughness 0.95), half of the occlusion only.
- Proof: `stopB/openings.jpg`, eight bent poses. No before picture kept.
- Rule: look into every opening in the most bent pose; lining is a cloth colour, not black.
- Catch it earlier: STOP B, `lessons.py`.

### F34. A render tool drew a wedge between the legs that is not in the model
- Seen: my own boards, never in the game.      Severity: low (tool)
- Cause: weights written with `put_along_axis`; a joint listed twice with weight 0 overwrote the real weight.
- Fix: `tx_look.py`: `np.add.at`.
- Rule: a joint index may be listed twice in a vertex; always add the weights. Before you repair a model, check the fault in a second viewer.
- Catch it earlier: compare the first board with the viewer.

### F35. A second eye socket in the cheek, a clean skull hole for a nose, a receding chin
- Seen: head, front; `fixes/F35_before.jpg` (points 1, R1-3, R1-7, R3-1).      Severity: high
- Cause: the old head was reduced and painted, never checked against the enlarged sprite. The hollow under his right cheekbone and the open nose came from a skull, the sprite has a rotten living face.
- Fix: `headform.py`: the detailed head as a signed distance field (0.9 mm grid). Both cheeks filled with soft chains of balls, right socket cut 44 x 29 mm and 46 deep with a torn lower rim, nose stub with two uneven openings, gums behind the teeth, small cheek wound with three back teeth. `common.jaw()`: mouth and jaw 14 % wider, 15 mm forward, ear lobes 10 mm lower.
- Proof: `fixes/F35_after.jpg`, `stopC1/head_six.jpg`.
- Rule: enlarge the sprite's head 40 times, list its marks, then model the head from the list. A hole that the sprite does not have reads as an eye.
- Catch it earlier: STOP A, head at equal size beside the sprite.

### F36. No bare skull above the headband, band in a gutter
- Seen: head from his right and above; `fixes/F36_before.jpg` (point 2).      Severity: medium
- Cause: the bright bone was only a little paint; the band followed a dent in the scalp.
- Fix: dent replaced by the mirrored left half of the head; bone patch 84 x 34 mm with a torn rim (`headform.patch`); band laid on the new skull by rays, 17 mm aslant (`solids.band`), edge drawn in 0.6 instead of 2.4 mm.
- Proof: `fixes/F36_after.jpg`.
- Rule: lay a band on the final head by rays; when the head changes, build the band again.
- Catch it earlier: head from above and behind at STOP A.

### F37. Stripped shin is an anatomy model
- Seen: right shin; `fixes/F37_before.jpg` (point 3).      Severity: high
- Cause: calf muscles and tendons modelled from anatomy. The sprite shows one lumpy red mass at the knee, thin bones, a clot above the ankle.
- Fix: `flesh.py`: fat inner lobe that hangs to 830 thousandths, four shorter rags, lumps on both bones, shreds across the front, clot from 880 to 950; `solids.shins` thinner with uneven thickness; hem 32 mm higher.
- Proof: `stopC1/shin_beside.jpg`, `stopC1/limbs.txt`. Knee flesh front -21 to -3 %, shin +7, ankle -4.
- Rule: crop the sprite and the model to the same height and copy the outline of the flesh, not the muscles under it.
- Catch it earlier: `stopc.py`, picture `shin_beside.jpg`.

### F38. Torn upper arm flat as a plank, stump too low and wider than the arm
- Seen: front and side; `fixes/F38_before.jpg` (point 4).      Severity: high
- Cause: one radial widening for both arms; the stump sat below the elbow.
- Fix: `common.right_arm` (front wider, side thinner), `common.arm_cut` ragged skin end at elbow height, stump and two thin bones rebuilt (`flesh.py`, `solids.stump_bones`); shoulder caps 17 mm narrower and 9 mm lower (`common.cap`).
- Proof: `stopC1/ribs_stump_club_beside.jpg`, `stopC1/outline_overlay.png`.
- Rule: read a limb's width from the front and from the side before widening; a round arm needs both.
- Catch it earlier: limb table with front and side.

### F39. Rib wound is a hole that eats the outline of the flank
- Seen: front and back; `fixes/F39_before.jpg` (point 5).      Severity: high
- Cause: ribs and flesh lay deep inside, so the flank was missing in the outline.
- Fix: `solids.flank`: the mirrored left flank is the outline; seven thin parallel ribs follow it with both ends in the flesh, a red sheet 11.5 mm under it.
- Proof: `fixes/F39_after.jpg`; trunk at 325 and 350 thousandths 166 and 167, sprite 169 and 164.
- Rule: a wound may take colour and relief from a body, never its outline. Take the outline from the healthy side.
- Catch it earlier: outline overlay from the front.

### F40. Hollow trousers
- Seen: through every tear, the ankle and the crotch; `fixes/F40_before.jpg` (point 6).      Severity: high
- Cause: painted patches stood behind the holes only from the front.
- Fix: `assemble.behind`: one closed leg per side inside the cloth (radius = uncut cloth less 5 mm at a tear, 13 elsewhere); the left one runs into the foot.
- Proof: `fixes/F40_after.jpg`, `stopC1/see_through.txt`, `stopC1/coverage.txt`.
- Rule: behind torn cloth stands a closed body, not a patch.
- Catch it earlier: look into each tear from above, below and in bent poses.

### F41. The club is his own left hand
- Seen: attack and corpse; `fixes/F41_before.jpg` (point 7).      Severity: medium
- Cause: the forearm was copied from the arm that holds it.
- Fix: `common.club_warp`: mirrored, 46 cm instead of 54, even thickness; torn end cut at a slant with two bones of unequal length off the middle.
- Proof: `fixes/F41_after.jpg`; 997 triangles (was 1,278).
- Rule: check left and right of every loose hand, foot and shoe.
- Catch it earlier: thumb side in the first grey picture.

### F42. Notch behind the shoulder cap when the arm is up
- Seen: Attack, frames 12 to 16; `fixes/F42_before.jpg` (point 8).      Severity: medium
- Cause: weights of cap, deltoid and upper arm change within one or two rows.
- Fix: `assemble.soft_shoulder`: 14 passes of averaging inside 95 to 165 mm of the joint.
- Proof: `fixes/F42_after.jpg`.
- Rule: weights at a shoulder change over at least four rows.
- Catch it earlier: close-up of the raised arm from four sides.

### F43. The blow is a pitcher's throw, not a zombie's
- Seen: Attack, frames 13 to 18 (points 9, 12).      Severity: high
- Cause: time warp of the donor put the whole stroke into three frames; hips went 19 cm back.
- Fix: `blow.py` C: top of the donor's swing on frame 10 instead of 12, slower after the hit; hips half as far back.
- Proof: `stopC1/energy.txt`, `fixes/F43_before.jpg`, `F43_after.jpg`; hand peak 9.7 m/s on frame 17, 7.7 at the hit; hips 10 cm back at most, 19 before.
- Rule: hand peak 7 to 10 m/s for a shambling creature. Move the start of the stroke, never the hit.
- Catch it earlier: `energy.sh`, hand speed as well as tip speed.

### F44. After the hit the club chops down to the knee and freezes
- Seen: Attack, frames 19 to 30 (points 10, 11); sprite `ae0`, `af0`.      Severity: high
- Cause: the donor's follow-through ends low; the last pose was held.
- Fix: `blow.by_hand`: after the hit the hand follows a drawn path solved with two bones: across the body at chest height, to the hip at frame 23, 5 cm past it and back; trunk rises from frame 22.
- Proof: `stopC1/attack_beside.jpg`, `stopC1/energy.txt`.
- Rule: draw the hand's path from the sprite's frames and solve the arm to it; no pose may stand still for more than two frames.
- Catch it earlier: attack beside the sprite's frames at equal size.

### F45. In the stand his shins are upright and both arms stand off
- Seen: Standing, side and front (point 13).      Severity: medium
- Cause: stand taken from the bind pose.
- Fix: `stance.py`: feet 7.5 cm back in every clip that starts in the stand, legs solved again, left arm 6.5 degrees and torn arm 5 degrees closer; faded in and out in Attack, Hit and Death. Walks and runs keep their feet.
- Proof: `stopC1/outline_overlay.png`; ankle 53 mm before the hip joint, now 22 behind it.
- Rule: overlay the outline of the stand from the side, not only from the front.
- Catch it earlier: STOP A.

### F46. The corpse lies flat like a board, calf 14 mm in the floor
- Seen: Dead (point 14).      Severity: medium
- Cause: a clean-up step turned the left leg flat after the donor's fall.
- Fix: `stance.py`, Death from frame 25: left knee stays up, sole flat on the floor; the body put on the floor (F54).
- Proof: `stopC1/corpse.jpg`, `stopC1/clear.txt`.
- Rule: compare the last frame with the sprite's corpse; print its lowest point.
- Catch it earlier: STOP A.

### F47. Rope ends run through the thighs and hang in the air on the corpse
- Seen: Jog, Sprint, Dead (points 14, 15).      Severity: low
- Cause: the rope's joints had no contact with the cloth.
- Fix: `stance.py`: the smallest turn of the first rope joint that keeps the end off the cloth, held by a running maximum and smoothed over the cycle; on the corpse each joint is laid down to 1.5 mm.
- Proof: least gap between rope end and cloth, before and after: Walk2 -31.0 and 5.1, Jog -32.0 and 7.4, Sprint -30.3 and 4.9 mm; `fixes/F47_after.jpg`.
- Rule: test every loose end against the cloth in every clip.
- Catch it earlier: rope gap per clip.

### F48. The club leaves an open hand without a cause and lands standing
- Seen: Death, frames 12 to 33 (point 15).      Severity: low
- Cause: the release speed was invented, the hand moved the other way.
- Fix: `stance.py`: the hand swings 19 cm forward and 10 up over the release, the club leaves with that motion, turns once, tips flat at once and lies beside his left leg.
- Proof: released on frame 12 at 1.16 m height, lands on frame 28, rests 3 cm above the floor (its middle), 57 cm to the side of his left foot; `fixes/F48_after.jpg`.
- Rule: a thrown thing leaves with the speed of the hand.
- Catch it earlier: film of the release.

### F49. Knees snap at the change of step
- Seen: Walk2 at 0.30 and 0.90 s (point 15).      Severity: low
- Cause: the leg is almost straight when the step changes; the last millimetres turn the knee fast.
- Fix: `stance.py`: hips 11 mm lower for a moment there, feet unchanged.
- Proof: fastest knee turn per 1/120 s 8.3 before, 4.8 degrees after.
- Rule: keep the leg under 99.5 % of its length.
- Catch it earlier: print the fastest knee turn.

### F50. Pinches and thorns in the reduced flesh
- Seen: shin, first grey picture of this pass; made in this round.      Severity: medium
- Cause: fine lumps were in the surface that was reduced to a few hundred triangles.
- Fix: `flesh.build` writes two surfaces from the same volume: the full one for the normal map, a calm one (broad lumps only) for the game mesh.
- Proof: `stopC1/shin_beside.jpg`.
- Rule: reduce from the calm form, bake from the rich one.
- Catch it earlier: grey game mesh at equal size.

### F51. Pale sheets between the legs
- Seen: first build of the closed inner legs; made in this round.      Severity: high
- Cause: the rays that measure the trousers came from outside and hit the other leg.
- Fix: rays start inside the leg and go outwards; radius ends 4 mm before the middle.
- Proof: `fixes/F40_after.jpg`.
- Rule: measure a tube from its own axis.
- Catch it earlier: first grey picture.

### F52. Upper lip like a beak; the first repair opened the cheeks
- Seen: head from the side; made in this round.      Severity: high
- Cause: the jaw shift moved the lip 12 mm in front of the nose. A flat cut through the volume then went through the thin lip and both cheeks.
- Fix: no cut: `headform.lip` moves the lip back 9.5 mm with a soft edge.
- Proof: `stopC1/head_six.jpg`; front line at the lip 134, now 125 mm.
- Rule: never cut thin sheets in a distance field, move them.
- Catch it earlier: profile of the face in numbers, every 6 mm.

### F53. The torn arm swings up to shoulder height behind him
- Seen: Attack, frames 23 to 34, side; the lead's sprite `af`, `ag`; found by me.      Severity: medium
- Cause: the donor balances with that arm.
- Fix: `stance.hang`: three quarters of the way back to the stand from frame 17 to 24.
- Proof: `stopC1/attack_beside.jpg`.
- Rule: look at the other arm too.
- Catch it earlier: side strip beside the sprite.

### F54. The corpse touches the floor with the stump only and floats 2 to 7 cm
- Seen: Dead, side at floor height; made in this round.      Severity: medium
- Cause: the whole body was lifted by its single lowest point. The lowest point was right in the gate, the rest hung in the air.
- Fix: `stance.py`, Death from frame 25: legs and seat are lifted until they touch, then trunk, head, right arm, left arm and left forearm each turn about their own joint until their lowest point is on the floor (-7, 20, 12, 7 and -12 degrees).
- Proof: trunk 66, head 34, left arm 36, seat 22 mm above the floor before; seat, trunk, headband and stump 1 mm, left arm 5, palm 8 after; `stopC1/corpse.jpg`.
- Rule: a body lies on many points. Print the lowest point of every part, not one number for the whole.
- Catch it earlier: camera at floor height, his right side.

### F55. The arm is thrown back in five frames before the swing
- Seen: Attack, frames 2 to 7; `motion_trace/scan.py` flag SPIN; made by F43.      Severity: medium
- Cause: moving the top of the swing earlier squeezed the donor's slow wind-up into nine frames, 0.36 s of clip into 0.3.
- Fix: two more points in the time warp (`OPT['C']['pre']`), the club's direction keys moved with it.
- Proof: upper arm turn within 0.1 s 40 degrees, flagged; now 27, no flag; hand peak 9.7 m/s.
- Rule: after a change of timing run the spin scan again: the time taken from one phase must come from somewhere.
- Catch it earlier: `scan.py` on every new version of the blow.

### F56. Dark slit between collar bone and arm in the blow
- Seen: Attack, frames 22 to 36, view 45; pocket at the armpit in frames 14 to 18 and in the corpse; the lead at STOP C1.      Severity: high
- Cause: the weights of the shoulder came from the A-pose. With the arm swung across the chest the skin between clavicle, chest and upper arm folded into itself.
- Fix: `shoulder.py`: the wanted skin is built in sampled frames of all clips (as rigid as possible, no point deeper between its neighbours than half of the bind pose), then the best four weights per point are solved for all frames at once. A sharp notch in front of the armpit is smoothed in the bind shape first (`skin.calm_places`).
- Proof: farthest point from the wanted skin, 95 % 28 to 23 mm; no slit in frames 22 to 36, `fixes/F56b_*`.
- Rule: smoothing weights by hand repairs one frame and breaks another: solve them against wanted shapes of all clips. A dent in the bind shape becomes a slit in the blow, take it out there.
- Catch it earlier: shoulder close-up, three views, at top, hit and end of every blow (`work/tmp/close.py`).

### F57. Step in the outline at the elbow of the raised arm
- Seen: Attack frames 10 to 14, Hit; the lead at STOP C1.      Severity: medium
- Cause: a ring round the elbow in Astra's body: the edge of a glove. Not a weight fault.
- Fix: the ring is smoothed away in the bind shape, thickness kept (two implicit smoothing steps, the first counted double); game points are set onto the calmed skin.
- Proof: `fixes/F57_*`; points moved at most 10 mm.
- Rule: look at the bind shape before touching weights.
- Catch it earlier: grey limb, light from the side, without any pose.

### F58. Hit: bends back like a limbo dancer
- Seen: Hit frames 8 to 12, side; the lead at STOP C1.      Severity: high
- Cause: the donor falls half over and was used at full weight.
- Fix: `stance.soften`: trunk turns times 0.60, head times 0.42, hips shift times 0.30.
- Proof: face at most 38.6 degrees up; hips over the feet; `fixes/F58_*`.
- Rule: measure the angle of the face and the place of the hips over the feet, not only joints.
- Catch it earlier: side strip of Hit in the first clip board.

### F59. Wind-up too low and too far back
- Seen: Attack frame 9 beside `ab0`, `ab2`; the lead at STOP C1.      Severity: medium
- Cause: the donor lifts the arm late.
- Fix: `stance.py`: hand 20 cm higher and 15 cm less far back round frame 9, pelvis 30 mm higher in frames 2 to 16 (straighter knees).
- Proof: hand at head height on frame 9; `fixes/F59_*`; no spin flag.
- Rule: compare three moments of the wind-up with the sprite, not only its top.
- Catch it earlier: strip beside the sprite.

### F60. Ribs like a ladder up to the armpit
- Seen: flank, Standing and Hit; the lead at STOP C1.      Severity: high
- Cause: Astra's opening reached the armpit, and I had kept its size and laid seven equal ribs into it.
- Fix: an oval wound in the lower half of the flank (`solids.oval`); five ribs of different thickness and distance, one broken, partly under flesh; the skin goes back above and round it (F66).
- Proof: `fixes/F60_*`, `stopC2/ribs_beside.jpg`.
- Rule: count and place wounds on the sprite in shares of the body height before modelling them.
- Catch it earlier: sprite and grey model side by side, flank only.

### F61. Flesh at the knee is one smooth bulb
- Seen: leg from the front and behind; the lead at STOP C1.      Severity: medium
- Cause: three large lobes and a strong smoothing in the reduction.
- Fix: `flesh.py`: smaller lobes, eight more lumps and hanging rags on the outline; 730 instead of 640 triangles, less smoothing.
- Proof: `fixes/F61_*`.
- Rule: the outline carries the material: rags must break it, relief inside it does not help at 10 m.
- Catch it earlier: black shape of the leg beside that of the sprite.

### F62. Light slivers inside the nose and the mouth
- Seen: head close; the lead at STOP C1.      Severity: medium
- Cause: the hollow behind nose and mouth was open to the inside of the head, and its walls had the skin material.
- Fix: a plug closes the hollow (`headform.py`); everything behind nostrils and teeth is the dark material (`skin.py`).
- Proof: `fixes/F62_*`.
- Rule: every opening ends in something dark.
- Catch it earlier: close-up of nose and mouth, three views.

### F63. Neck, left hem and thigh too narrow
- Seen: limb table; the lead at STOP C1.      Severity: medium
- Cause: the neck came from an earlier warp for the side view only.
- Fix: `common.py`: neck and trapezius factor 0.365 (0.44 made it 15 % too wide from behind), new width keys for hem, thigh and wrist.
- Proof: neck front -19 to -6 %, back +6; hem -13 to -4; thigh side -12 to -8. Wrist from behind -21 to -16, more would open the grip.
- Rule: check front, back and side of a limb after each change of one of them.
- Catch it earlier: `thickness.py` with `limbs.json`.

### F64. One can look through the torn arm
- Seen: Hit and Attack; 41 rays.      Severity: low
- Cause: skin, flesh and bones of the stump followed different bones, so a gap opened; and the edge of the skin stood up to 7 mm off the flesh.
- Fix: one weight rule along the arm for all three (`solids.stump_w`); `rimfix.py` lays the edge points onto the flesh.
- Proof: see `stopC2/see_through.txt`; `fixes/F64_*`.
- Rule: parts that lie in each other share one weight function of the place, not three painted ones.
- Catch it earlier: `see_through.py`, list per bone.

### F65. The corpse's hand stands on its edge
- Seen: Dead; the lead at STOP C1.      Severity: low
- Cause: the hand kept the turn of the blow.
- Fix: `stance.py`: the forearm rolls until the knuckles are level, then forearm and hand settle on the floor.
- Proof: `fixes/F65_*`.
- Rule: a hand on the floor lies on its back or on its palm.
- Catch it earlier: corpse from above and from the side.

### F66. Splinters and holes round the rib wound
- Seen: first build of F60; made in this round.      Severity: high
- Cause: the edge of Astra's opening folds over itself. Points pushed out to the surface keep that fold and lie over each other.
- Fix: the place is found in angle and height round the trunk, all its triangles go, and a new patch is triangulated on the filled radius and joined to the clean rim (`solids.flank_map`, `repatch`); the detailed skin gets the same patch in fine (`fine_patch`).
- Proof: `fixes/F60_after.jpg`; 399 new triangles for 615 old.
- Rule: moving points cannot repair a folded surface. Cut it out and lay a new one.
- Catch it earlier: colour the triangles by depth and by the direction they look (`work/tmp/flk1.py`).

### F67. A quarter of the body texture was invisible
- Seen: texel count per part; found by me.      Severity: medium
- Cause: the skin patches behind the holes reach far under the trousers (4222 cm2, as much as the trunk) and were even marked for more texture.
- Fix: `tx_lining.py` finds what no ray from outside reaches; `tx_uv.py` gives it 0.30 of the density.
- Proof: 677,000 to 48,000 texels; skin and cloth 1.01 to 1.13 pixels per mm.
- Rule: print area and texels per part after every unwrap.
- Catch it earlier: `work/tmp/dens.py`.

### F68. A corner in the crook of the left elbow, a knob at the side of the neck
- Seen: grey pictures at the start of the paint round, Attack frames 10 to 14 and Standing from the front.      Severity: medium
- Cause: the arm's ring at the elbow and the ledge where neck and trapezius were joined stayed in the bind shape after the freeze.
- Fix: `softplaces.py`: both places are smoothed along the surface normal only (elbow with a wider band of weights), the neck gets 4.5 % more width. At most 9.5 mm and 15.5 mm. The pictures are still projected on the shape they were painted on (`work/f2/body_paint.npz`).
- Proof: `fixes/F68_before.jpg`, `F68_after.jpg`.
- Rule: a repair after the unwrap keeps the painted shape as a second file; only the last step uses the new one.
- Catch it earlier: raised arm and neck from the front in grey, before the freeze.

### F69. The torn flesh looked like hair, then like a raspberry, then like wax
- Seen: paint pictures of shin, stump, rib wound and club end.      Severity: high
- Cause: words such as "fibres" give parallel hairs, "lumps like berries" gives a carpet of equal beads, "smooth slabs" gives melted wax. The painter follows the picture in the word.
- Fix: the text OLD WOUND in the brief is new; the shin was painted with the finished arm stump as a style picture beside it (`tx_codex.sh`). Three rejected sets are kept in `work/tmp/paint_26`, `paint_27` and `paint_27b`.
- Proof: `fixes/F69_before.jpg`, `F69_after.jpg`.
- Rule: once one wound is right, show it to the painter for all others instead of describing it.
- Catch it earlier: all views of a wound set on one sheet before the projection.

### F70. Slits and slashes along neck, shoulders and armpits, black patches above the belt
- Seen: textured close-ups, point 18 of the merged list.      Severity: high
- Cause: the painter draws an edge where a part ends in its picture; the detailed meshes overlap there, so normals and shade have a dark line too; the neck lies on two sheets. Above the belt the shade of the detailed trousers, which stand higher than the game's, lay on the skin.
- Fix: `tx_maps.heal`: 10 to 18 mm on both sides of these borders colour, shade and relief come from the skin next to it, one pool for both sheets, with fresh grain. Shade within 28 mm above the waistband is limited.
- Proof: `fixes/F70_before.jpg`, `F70_after.jpg`.
- Rule: the texels at the border of two paint sets are never trustworthy in any of the maps, not only in the colour.
- Catch it earlier: flat view of colour, shade and normals side by side at each border (`work/tmp/dbg1.py`).

### F71. One looks past the flesh into the hollow forearm; the waist cuts through the waistband
- Seen: club from the front, Standing; black notch in the waistband at his left.      Severity: high (club, seen in every blow), low (notch)
- Cause: the skin sleeve is an open tube and the flesh stands up to 28 mm away from its rim. At the belt three waist points stood 0.5 mm outside the cloth.
- Fix: `tx_collar.py`: 42 triangles join rim and flesh; `softplaces.py`: three points 3 mm inwards.
- Proof: `fixes/F71_before.jpg`, `F71_after.jpg`.
- Rule: look into every open end along its axis, not only from the side.
- Catch it earlier: `see_through.py` also on the attachment.

### F72. A grey film over blood and black cloth; black trousers that cannot be made darker
- Seen: game pictures; red to green 1.8 in the dungeon, black cloth luma 37 to 40 whatever the ramp said.      Severity: high
- Cause: the red channel of the ORM picture was meant as the strength of the gloss, but the materials did not say so (`openyamm_specular_mask`). The engine gave every texel full gloss: about 0.016 in linear light on top of everything. This was so in the version the reviewers saw.
- Fix: `tx_export.py` marks all materials; flesh 0.20, cloth 0.16, skin 0.55.
- Proof: `review/claude/stopC2/game_luma.txt` and `game_day.jpg`, `game_dungeon.jpg`: red to green of the shin's blood in the dungeon 5.7 (sprite 4.9), black cloth by day 24 (sprite 12).
- Rule: if a darker colour does not make the picture darker, something is added on top. Two gains and two readings give its size.
- Catch it earlier: read the marks of the material back from the GLB.

### F73. Marks on the trunk were holes with a rim; belly and face much darker than the chest
- Seen: points 16 and 20 of the merged list.      Severity: high
- Cause: the marks had the flesh material with its own relief and clot edge; the paint already holds broad light and dark and the game's light shades it a second time.
- Fix: `tx_maps.py`: marks are smears with the skin shining through; the broad light and dark of the painted skin is taken out over 32 mm (`flat`), face and belly get their own middle tone (`face`, `belly`), contrast 1.35 to 0.95.
- Proof: `fixes/F73_before.jpg`, `F73_after.jpg`; numbers in `stopC2/game_luma.txt`.
- Rule: judge brightness on skin pixels only. A box over the face also counts eye socket, nose and teeth.
- Catch it earlier: the same boxes on sprite and model from the first game picture on.

### F74. Four small things only a close look shows: red triangle at the ankle, grey rim of its skin, a look through the hip, a pale lens at the inside of each leg
- Seen: STOP C2 boards at full size (`shin_beside.jpg`, `corpse.jpg`). No number had shown them.      Severity: medium
- Cause: the hidden lower end of the shin bone came 1 mm through the skin of the ankle; the baked shade under bone and flesh lay on the skin's edge as grey; the skin behind the hole at the right hip ended too early on the inside, so from above one looked past it and through him; the shade of the trousers changed from white to dark at one edge of a triangle.
- Fix: `softplaces.py` (two points of the bone 9 mm inwards, three of the skin patch 26 to 42 mm round to the front, 12 mm and more behind the cloth), `tx_maps.py` (dark skin at that edge is clotted blood; shade on the inside of the legs runs over 30 mm).
- Proof: `fixes/F74_before.jpg`, `F74_after.jpg`; the gates are the same before and after (79 rays of 3.9 million see through him): they do not look from that side.
- Rule: a part that ends inside another ends at least 5 mm deep.
- Catch it earlier: close-ups of every place where two parts meet, before the freeze.

### F75. A pale spike in the blood of the right thigh, a thread of shade at both shoulders, a hard facet under the rib wound
- Seen: `tx_zoom.py`, close-ups of this round.      Severity: medium
- Cause: one sharp triangle (7726) folded over its neighbours in the texture; a crease of the detailed skin two texels wide, 25 mm beside the border; the detailed skin leans away from the game's round the wound.
- Fix: `unfold()` in `tx_export.py`; median filter over shade and normals there (4,641 texels), normals flattened within 75 mm of the wound, both `tx_maps.py`.
- Proof: `stopC2/ribs_stump_club_beside.jpg`, `render_b.jpg`.
- Rule: after the UV freeze list all triangles whose turning in the texture differs from that of their chart.
- Catch it earlier: that list, next to the coverage of the sheet.

F76 to F84: repairs after the second review (`review/final/merged_2.md`) and the far levels (STOP E). Before = the version of that review (`work/before_final2/`). Pictures: `review/claude/stopE/`, made by `stope.py` and `farlook.py`.

### F76. The flesh behind the trouser tears came out through the cloth at the bent knee
- Seen: Jog, Sprint, Death, Dead; thin slashes beside the tears, up to 13 mm of flesh in front of the cloth.      Severity: high
- Cause: the patches behind the tears carried the weights of the leg, the cloth in front of them those of the trousers. In a bent knee the two part.
- Why the gate missed it: `clear.py` compared corner points of the patches with the nearest cloth point only, at 30 Hz, and its limit was always reached. The column was also read in the wrong unit: the values were centimetres and were reported as millimetres (a "2.5" was 25 mm). `clear.py` prints millimetres now; its patch column still stops at 25 mm and says nothing, `clothgate.py` replaces it.
- Fix: `shape3.py` hangs the lining points of every tear behind their own cloth edge with that edge's weights; `patchfix.py` then pushes single points towards the bone in the pose where a ray still meets them.
- Proof: `clothgate.py`: rays from 26 directions in every pose of every clip at 120 Hz; `clothgate.txt`. `03_knee_white.jpg`, `04_knee_colour.jpg`.
- Rule: whatever lies behind a hole takes its weights from the edge of the hole.
- Catch it earlier: `clothgate.py` in the grey stage. A gate whose value never changes is not measuring.

### F77. The left ankle and the knee flesh pierced the trousers
- Seen: only after `clothgate.py` also counted skin; ankle end through the trouser front on the corpse, two triangles of the knee flesh up to 6 mm in the bent knee.      Severity: medium
- Cause: the ankle's upper end hung on the foot; the first version of the gate threw away skin more than 45 mm off the cloth, just the worst cases.
- Fix: `shape3.py`: 32 ankle points take the weights of the shin, 11 points of the knee flesh go back by up to 9 mm, 2 points of the hem lining by 5 mm.
- Proof: `clothgate.txt`, `08_corpse.jpg`.
- Rule: a filter that drops "too far" results drops the largest faults.
- Catch it earlier: list what a gate leaves out, with the largest value.

### F78. The bare shin was too wide from the front
- Seen: calf 18.9 sprite pixels against 16, bones 9.7 against 7.      Severity: medium
- Cause: flesh and bones had been spread sideways instead of lying one behind the other.
- Fix: `shape3.py`: narrow from the front, the calf flesh behind the bones, the loops of flesh across the bones cut so that their ends hang. Now 15.3 and 6.8 (`limb_widths.txt`).
- Proof: `01_legs.jpg`.
- Rule: measure a torn limb at several heights and from two sides, not at one line.
- Catch it earlier: `measure3.py` in the grey stage.

### F79. The corpse on the floor was only checked by its lowest point
- Seen: point 10 of the review: every part that lies must be 0 to 6 mm above the floor. The heights of the version before were not kept.      Severity: high
- Fix: `stance.py`: the last pose laid down part by part, Death runs into it.
- Proof: `corpse.py`: skull, back, seat, heel, sole, hand and stump between 1 and 5 mm above the floor, deepest point of the fall -0.7 mm, last key of Death = Dead. `08_corpse.jpg`.
- Rule: a corpse is accepted with a height for every part that should lie, not with one lowest point.
- Catch it earlier: `corpse.py` whenever Death changes.

### F80. Walk: the arm with the club rose too early
- Seen: beside sprite walk frames c to f.      Severity: low
- Fix: `stance.py` delays the arm (two tries). Still earlier than the sprite at c and d, see Known in `README.md`.
- Rule: compare a gesture with the sprite at the same time of the cycle.
- Catch it earlier: `07_hit_walk.jpg` layout in the motion stage.

### F81. Healed folds had lost the weave; pale steps on hand and wrist
- Seen: inner thigh, crotch seam, club hand.      Severity: low
- Fix: `tx_maps.py`: only the broad part of the fold is taken out of shade and normals, the weave stays; light steps on hand and wrist evened out.
- Proof: `01_legs.jpg`, last pair; `02_arms.jpg`.
- Rule: heal a fold with a wide filter and put the fine detail back.
- Catch it earlier: zoom on every healed place, old beside new.

### F82. My own gate loaded the whole PC
- Seen: by the coordinator: 8 processes with 32 threads each.      Severity: medium
- Fix: `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS` = 1 before numpy loads, in `clothgate.py` and in `patchfix.py`, which loads it (the only two scripts here that start processes).
- Rule: processes times threads stays below the number of cores.
- Catch it earlier: `ps -o nlwp` on the first run.

### F83. Far levels: a hole at the right thigh, a web between the legs, a dark dashed belt
- Seen: first versions of `far3.py`; LOD2 closed the gap below the crotch, LOD3 lost pixels of the thin belt.      Severity: medium
- Cause: open edges were lost while closing the tears; few triangles bridge the inner legs; a belt thinner than a pixel flickers.
- Fix: `far3.py`: all openings closed with lids until no open edge is left on the body; heavier weights in the reduction at inner thighs, crotch, stump, head and hands; belt as a three-sided tube, 1.3 times thicker at LOD2 and 1.9 times at LOD3.
- Proof: `far_LOD1.png` to `far_LOD3.png`, `far_levels.txt`, `see_through.txt`.
- Rule: a far level is a closed body with the wound painted on; thin things grow with distance.
- Catch it earlier: outline overlap per level (`farlook.py`) before the first game picture.

### F84. The dark flesh in the groin tear glowed orange
- Seen: colour boards after F76.      Severity: low
- Cause: the new patches took their picture from a bright place of the flesh sheet.
- Fix: `shape3.py` takes a dark place (limit on brightness).
- Proof: `01_legs.jpg`, tears.
- Rule: after new triangles look at the colours too, not only at the white view.
- Catch it earlier: same board in white and in colour.

### F85. Normals of length 0 and doubled faces in the package
- Seen: by the lead with `opus_wave/check_glb.py`, 8 FAIL; the gate was missing from my chain.      Severity: medium
- Cause: the normals of length 0 lie at the edges of trousers and seat, where faces of opposite direction share a point and cancel. The doubled faces of the body lie at the head (one is in the near model already, there it stays), that of the forearm in the club; where they come from was not traced.
- Fix: `tx_export.py`: `whole()` gives such a point the normal of its own faces, or of the largest one where they cancel; `single()` takes the second copy of a doubled face out of the far levels, the shadows and the forearm's far levels. Points, weights, UVs, clips and pictures are the same, all other normals too.
- Proof: `check_glb.py`: no FAIL on both files; `see_through.txt`.
- Rule: `check_glb.py` on every GLB before it goes to `ready/`.
- Catch it earlier: as the last line of the export.

## Still open

See "Known" in `README.md`, section STOP E. The list below is that of STOP C2.

## Still open (STOP C2)

- Skin and brown cloth are darker than the sprite in the dungeon (chest 18 against 28). Day and dungeon cannot both be met with one colour: the sprite is not shaded by the room, the model is. The day target won.
- The wet blood at the back of the shin is bright in full sun.
- Neck 12 % and crook of the left elbow 13 % narrower than the sprite from the front. More breadth brings the knob at the neck (F68) back.
- Blood of the club in the dungeon has red to green 2.85 in the measuring box, the stump 3.1 (asked 3.5; the box holds bone and grey skin too).
- A faint pale edge at the inner rim of the long hole in the right thigh, and slightly mottled skin at the healed neck, both only from nearer than half a metre.
- No green in the shade of the brown trousers as on the sprite (kept as the lead accepted it).
- No far levels and no shadow meshes: not to be installed yet.

## Kept (Astra's good work)

- The face: skull, one eye, nose hole, teeth. The shape is his; the new reduction lies at most 1.7 mm from it (99 % within 1.2 mm). The paint is new.
- The outline of the club's end: a knob wider than the arm.
- Skeleton, weights of trunk and arms, sockets, the grip of the hand on the forearm.
- Walk2: bent forward, then thrown back, once per stride pair. Looks like the sprite's walk; its values are over the general limits on purpose.
- Hit: the deep bend backwards (only the left leg is new, F31). Shoulders to belt are foreshortened to 0.43 in the model and 0.42 in the sprite.
- Death: a real fall onto the back, the arm is let go and lands beside him. Fidget (cough), Standing, Jog, Sprint.
