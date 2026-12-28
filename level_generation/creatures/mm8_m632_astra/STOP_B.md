# MM8 Dark Dwarf with crossbow · STOP C

Review 4, lead E. This is a private candidate for IDs 175, 176 and 177.
Nothing installed, no engine or test edits, no commits. Meshy spend 0 credits.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/ready/mm8_m632.glb

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/ready/mm8_m632_crossbow_astra.glb

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/ready/actors_rows.patch

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/ready/sha256.txt

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/rows.yml

## Review 4

I kept the accepted B2 pair, patch and checksums here. The bow and actor patch still match byte for byte.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/work/ready_stop_b2/

1. I darkened the iron helmet, hide plates and fur boots. The iron is warm in the hollows, with a bright edge on the comb
   and thin scratches across the hammered face. See the daylight measurements and three lighting comparisons below.
2. I replaced the long grain in both the sculpt and colour. Short broken ridges carry dry pale tips.
   I left the three overlapping courses and their eight thorns in place.
3. I reduced the bracer highlights, deepened the dyes and added rubbed edges, dark spots and short cuts.
   A uses aged off-white trim on both cuffs and skirt. B and C retain their gold-family palettes.
   The violet cloth behind the skirt has folds of unequal widths, slopes and depths.
4. I turned the palm into the beard, laid the thumb across it and curled the fingers around the side.
   The wrist follows the taper down 145 mm in the source rig. I allowed 4 mm of extra space
   at the top of the stroke for the jaw to turn, then eased the fingers closer.
   The beard yields 1.65° under the hand, then returns. I brought the rear of the lower beard towards
   the chest and left room under the yoke for this movement.

| STOP C check | Measurement | File in review/b |
|---|---|---|
| B2 comparison | Nine clips identical, all clocks identical. Only the left arm, fingers and Lock1 change in Fidget. The 14 moved vertices belong to the beard core. Maximum change in depth 13.25 mm inward, 5.13 mm outward. Same rig, weights, near UVs and triangle order. | scope.log |
| Skin and motion | Both palms, both thumbs and all fingers clear of self-intersections on 151/151 keys. Left wrist 3.80–30.08°. Feet drift 0.00 mm. Left arm spin / swing 10° / 20°, forearm spin 15°. Peak lock wobble 0.4 mm, reversing 0%. | finger_c.log, metrics.log, scan.log, cloth_c.log, wobble_c.log |
| Beard stroke | All 151 keys, neutral and four look limits, no crossings. During 0.80–1.78 s in neutral the nearest thumb vertex stays 1.24–7.23 mm from the beard and the nearest of the four fingers 1.29–8.70 mm. No forearm or hand triangles cross the torso. Nearest forearm or hand vertex 51.92 mm away. | contact.log |
| Rest | Clearance from centre of underside to chest from high to low 19.38 / 10.62 / 14.85 mm. The sides recede, reaching 32.43 mm at the widest sample. | contact.log |
| Leather | Left and right bracers 11,453 and 11,449 samples. Roughness 0.5529–0.6902, medians 0.6235 and 0.6196. Zero metallic. | finish.log |
| Atlas on exported body | 76.8% coverage, density 387 / 447 / 515, spread 1.33, stretch p90 1.54. Head 74.8%, 467 / 525 / 576, 1.23 and 1.31. Reduced levels use one tile per triangle and cover 74.4 / 83.4 / 73.9%. | quality.log, quality_b2.log |

The extra left arm probe at 30 Hz flagged 39 of 76 samples in arm_c.log. In 15, the deepest
point was the intentional sleeve join under the shoulder. In 24, a palm or stud lay behind
the plane of a yoke triangle beyond its edge. I checked the actual triangles from the elbow
through the hand against the torso on all 151 keys. There were no crossings.

The near atlas figures match B2. The exported body spread and stretch exceed the original
layout targets of 1.30 and 1.50. The freeze measurements below predate the accepted B2 shape
changes. I kept the UVs as directed. The area sort of the reduced tiles changed the first
reduction from 75.4% to 74.4% coverage.

### STOP C pictures

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/gameFirst.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/gameShade.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/gameDungeon.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/gameGroup.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/head.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/shoulders.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/Fidget.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/FidgetExtra.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/stroke.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/tierA.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/tierB.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/tierC.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/ingame/fidget/

## Review 3 history

The following notes describe the accepted B2 pass. The files named here for lighting, materials,
standing, the attack and Fidget now show C. The B2 action tours and other clip sheets stay for reference.


**My B2 assessment.** I preferred B2 at first glance. The eyes, taper of the beard, bare thighs and dropped bow
read together, even in the shade. Sun moves across the hammered cap and catches individual
scales. I still prefer the installed shoulder highlights in torchlight. There I judge B2
by the clearer eyes, separate scales and pointed hem, which stay visible at both levels.
The installed black plate, cheek guards and raised bow change the native silhouette.
I used the native pose and the material response of m406 as the references.

Each strip shows ID 176. From left to right it shows the installed dwarf, C at the same
camera, the enlarged native bitmap and C forced to LOD1. The game shots retain their original pixel values before JPEG encoding.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/gameFirst.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/gameShade.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/gameDungeon.jpg

1. **Metal.** I studied how m406 separates steel polish and scratches, broad glove wear and
   cloth folds in paint.py, finish4.py, finish4b.py and export4.py. Both factors are 1.
   The packed image uses red for the OpenYAMM specular mask, green for roughness and blue
   for metallic. Skin, hair, cloth, leather, wood and horn have zero metallic. I checked the
   embedded maps and took the same three lighting views at the first reduction.
2. **Mail.** Each scale has a dark hollow, a worn lip and an iron or bronze face. I increased
   the fraction of bronze towards the belly and lower edge. The beard, plates and belt
   darken the underlying courses. The same scale treatment runs around the boot cuffs.
3. **Surfaces.** I removed the common hatch in the relief and colour. The iron is peened
   with warm hollows and a handful of scratches. Ridges follow the hide out to the shoulder.
   The sleeve has wide folds. Short clumps follow the bent boot shaft and the lower toe.
4. **Horn.** I kept the curves of the helmet horns. The roots have faint growth marks,
   the light side warms to pale gold and the tips go black. All eight shoulder thorns are
   straight, at 54% of the former root radius, tapering to 1 mm in the modelling coordinates.
5. **Hair.** I closed the slots, tapered the uneven locks and smoothed their shading together.
   Fine warm white strands run over grey-violet recesses. The underside curves closer to the
   mail. It retains a small gap for movement. I kept the braid, face and head pivots intact.
6. **Skirt.** The front rises from 350 mm in the middle to 554 mm over the hips in bind
   coordinates. Only the pointed tongue remains between the legs. Its light lining follows
   the cut. The back stays long and closed. I reshaped the three existing layers, fitted
   their weights and motion and kept the frozen UV indices. The standing hem spans 541 mm.
   After a side-view check I made the point swing across between the legs. I verified the
   change touched only the front panels in the four gaits and added a check against the ring.
7. **Belt.** I widened the strap from 92 to 138 mm at the front, leaving room
   for the lined opening above each thigh. Two rows of inset studs
   flank a raised row. The bronze ring measures 172 × 158 mm in bind coordinates. I reused
   the old prong island for a leather keeper and recessed the strap under the braid.
8. **Bracers.** The lacquer has a broad light face and a dark side with brown rivets.
   The leather narrows from 66 to 39 mm radius. Alternating the rim loops by 22.5° rounded
   the silhouette and kept the leather from poking through the trim. The trim follows the
   native palette on each row.
9. **Skin.** The arm and thigh are quieter red-brown with darker undersides. The veins
   are soft relief. I left the approved facial features and expression alone.

I rebuilt the detail mesh, maps, all levels and shadow meshes. The shot, hands, body motion,
durations, strides and rows retain their agreed settings. The changes to animation are confined
to cloth and the beard's follow-through on landing. The two comparison sheets below are
historical evidence for Review 2, before this repaint.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/fix1.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/fix2.jpg

## Materials

The sprites set the stance, bark-like shoulder pieces, single plait and pointed cloth below the mail.
I omitted the metal cheek flaps, regular steel pauldrons and hard front plate in the masters.
There are three sets of 1024² maps shared across the tiers, one for each of the body, head and bow.
The density and stretch values describe the original frozen layout in layout.log. The occupancy and sculpt counts come from the new bake.log.
All three charts use the project UV pipeline. The sculpt contains 1,075,846 vertices
and 2,151,040 triangles across 165 objects. I used 48 visibility directions per surface for AO.

| Atlas | Triangles | Occupied pixels | Fill | Density p10 / p50 / p90 | Spread | Stretch p90 | Islands | Fragment area |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| Body | 6,714 | 805,171 | 76.8% | 397 / 448 / 491 | 1.24 | 1.32 | 168 | 0.5% |
| Head | 5,226 | 784,281 | 74.8% | 475 / 528 / 579 | 1.22 | 1.28 | 138 | 0.5% |
| Bow | 1,072 | 816,041 | 77.8% | 1,314 / 1,427 / 1,564 | 1.19 | 1.22 | 21 | 0.3% |

Colour and normal detail follow the contours of individual pieces across UV boundaries.
Iron and worn bronze share the courses of mail. The dark recesses in the hair run along the locks.
The tips of the horns darken and the iron cap carries peen marks and scratches.
The bracers, apron with light edges and sleeve with back lining use three RGB mask channels.
The four visible mesh levels all carry the three variants. Each variant has 16 stops per region
from the native ACT tables 633, 634 and 635 with a lighting adjustment. The face is common to all three.
The source indices and linear RGB values are recorded here.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/textures/mm8_m632_ramps.json

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/work/uv/FROZEN

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/work/m632_detail.blend

## Actor rows and regression

I traced the descriptors in engine/data_tables/monster_descriptors.txt to palette_id in
engine/rendering/sprite_frames/monsters/m633.yml, m634.yml and m635.yml. The skin keys
stay on the same rows as in the installed actors.yml.

| ID | Standing sprite | Palette | Skin | Bracer / edge / sleeve |
|---|---|---:|---|---|
| 175 | m633s | 633 | m632_a | green / white / violet |
| 176 | m634s | 634 | m632_b | blue / gold / maroon |
| 177 | m635s | 635 | m632_c | red / pale yellow / burgundy |

The three rows in rows.yml keep scale 118.5185788543 and yaw offset −1.570796327.
Each attaches the new mm8_m632_crossbow_astra.glb at Crossbow. The movable parts of the shot are in the body.
All three rows use Walk2, Running and Sprint with strides **1.375, 2.565 and 2.740 m**.
Both attacks play Attack with impact at 1.05 clip seconds, fitted to 1.25 game seconds.
The projectile effect is a snapping string and a vanishing bolt. Damage remains physical.

The lead's regression case is mm8_dark_dwarf_actor_models_keep_tiers_crossbow_and_native_roles.
At installation, update Attack from 1.55 to 1.90 and Fidget from 1.25 to 2.50 seconds.
Verify the following expectations in the private candidate or the eventual install.

- IDs 175–177 resolve to the one mm8_m632.glb with variants m632_a/b/c in order, DarkDwarf, three far levels,
  matching Crossbow node, B_Spine root, B_Neck and B_Head look pivots. Standing height 166 ± 3 game units.
- The eight timed states are Standing 2.00, Walking 0.80, Running 44/60, Attack 1.90,
  Hit 0.60, Fidget 2.50, Death 1.50 and Dead 1.00 s. The additional clips are Sprint 0.53 and Walk2 0.76 s.
- Allow 0.01 s for duration and 0.001 s for impact. At tick 16 check model, bounds, tick, HP, ID and XY.
  The source test is unchanged and was not run. The game review uses the existing executable.

## Verification on the textured exports

I reran the material, wax, texture quality, contact, Fidget, visibility and level checks for C.
Unchanged timing, gait, attack and right grip measurements carry over from B2. File names refer to this directory.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/

| Gate | Measurement | Evidence |
|---|---|---|
| Material maps | 17 visible materials across the pair. Metallic / roughness bytes on chest and lower mail 140–184 / 89–153, helmet shell 138–179 / 89–146, bronze ring 150–176 / 89–150, belt studs 155–176 / 89–136. Body LOD1–3 metallic min / max 0 / 184 on all variants. | finish.log |
| Binding and seams | 6,276 body and 556 bow positions before UV splits. 103 joints, maximum 3 nonzero weights on the cage. 10 clips. All loop, rest-entry and Death → Dead deltas 0.0000 mm. | check.log, metrics.log |
| Gait window | Walk2, Running, Sprint measured / feet in m are 1.360 / 1.405, 2.565 / 2.548 and 2.737 / 2.771. All trusted. Standard factors 0.91–1.31, MAW 1.01–1.44. All 3 floors pass. | gait.log, stride.log |
| Other walk | Walking 1.349 / 1.350 m. With the two runs, factors 0.91–1.44. All 3 floors pass. | legacy.log |
| Sway, Walking and Walk2 | Vertical / horizontal 1.8 / 3.6%, pelvis 2.3%, nod 0.6°, tilt 0°, lean 3.2°, quick 0%, stance 32. Both OK. | sway.log |
| Sway, Running and Sprint | Vertical / horizontal 2.8 / 4.1%, pelvis 1.9%, nod 1.1°, tilt 0°, lean 2.5°, quick 0%, stance 29. Both OK. | sway.log |
| Ground contact | Maximum lowest point above floor in mm, Walking 0.44, Walk2 0.07, Running 16.03, Sprint 16.51. All other clips 0.00. Minimum −0.00. | contact.log |
| Feet | No drift standing, hit, fidget or on supporting foot in Attack. Other foot goes back 185.73 mm and up 45.15 mm. Drift in brace 0.0001 mm. | metrics.log |
| Knees over feet | Greatest difference in heading in Standing, Attack, Hit, Fidget is 3.13°, 3.86°, 5.05°, 3.26° respectively. Largest step 0.30°. | summary.log |
| Raise | Peak velocities in °/s in order, pelvis 59.9 at 0.233 s, chest 117.2 at 0.300, R upper arm 184.7 at 0.367, wood 154.2 at 0.583. | metrics.log |
| Release | 19 keys at 0° from 0.750 to 1.050 s, muzzle 1,074.3504 mm high. Muzzle 5.6869 m/s and stock 521.3°/s at 1.0667 s. Recoil apex 44.6464° at 1.1833 s. | line.csv, victim.jpg |
| Attack review at 30 Hz | Samples 31 → 32, elevation 0° → 8°, lateral 0° → −2°, speed 0.0 → 2.8 m/s, clearance 9.1 → 13.1 cm. | attack.log |
| Motion trace energy | Pelvis travel 11%, drop 3%, pelvis / chest turn 16° / 37°, lean 10°. L hand 3.8 heads/s at 1.18, R 2.1 at 1.07. | energy.log |
| Elbow and wrist | Free elbow at least 7.2805 mm below shoulder during shot. Worst carry knuckle angle 40.43°. Transient R hand axis peaks 82.43° at 1.183 s in Attack, 77.67° at 0.167 in Hit. Biggest two-key lateral change 33.8° in Hit. | metrics.log, line.csv |
| Right arm in torso | Maximum 0.0 cm in all 380 shared samples across 10 clips. | arm.log, summary.log |
| Shoulder and arm rotation | Left upper arm spin / swing 36° / 55°, right 8° / 18° in Attack. Forearm peaks L 42°, R 53°. Right upper arm maximum single step 1.5°. | scan.log, spin.log |
| Cloth motion | Peak mm per 30 Hz frame for rear skirt, front, braid, beard are 19.1, 40.8, 13.1, 61.2. Peak reversing fractions 0%, 36%, 0%, 25%. | cloth.log, summary.log |
| Wobble | Highest p95 / max in mm, rear 2.9 / 7.1, front 7.1 / 16.1, locks 9.0 / 13.7. | wobble.log, summary.log |
| Look and contact | 750 neutral keys and 598 living keys × 4 corners. No unintended overlap in the groups tested. Minimum arm or hand to head distance in Attack 90.55 mm R, 111.67 mm L. Spike roots 8/8 seated. | contact.log, look.log, look.png, turn1.jpg, turn2.jpg |
| Grip | R touches on 750 keys, L 19 keys at 0.750–1.050 s. Deliberate maximum vertex depth R 1.62 mm at 1.8333, L 0.99 at 0.75. At release R 1.00, L 0.99 mm. | contact.log, grip.log |
| Shoulder and cheek | Butt to plate 21.78 mm during hold. Wood to hair 7.11 mm neutral, 1.74–21.46 mm at the limits. Left fingers to beard in stroke 1.29–8.70 mm. | contact.log |
| Self-intersection | Each palm with all digits has 342 positions and 680 triangles. Zero crossings in either hand or each of Scales, Apron, Mantle on all 750 poses. | finger.log, finger_c.log |
| Corpse | Height 511.3 mm. Above ground in mm, plait and boots 0.0, horn 0.3, comb 4.3, hide 3.1, right palm 1.1, stock 8.2. | contact.log |
| Wax probe | Body / head skin-colour samples 118,750 / 128,129, luma mean 98 / 96, σ 35.8 / 27.5, p5–95 60–171 / 65–159. Fine detail 12.56 / 6.52, normal XY deviation 10.3 / 2.7, mean roughness 182 / 185. | wax.log |

The arm and cloth tools sample at 30 Hz. The scan lists the last sampled time, so use check.log for clip durations.
The contact test checks the separate wood with the body. It treats palm contact with the grip as intentional.
The look render moves its camera around the face. The turn sheets show the head relative to the body.
The wax probe selects pixels by colour and can include warm materials other than skin.

## Reduction and visibility

Counts in triangles, from check.log on ready/ and the index counts in the previous private game copy.
The old attachment had no separate shadow chain. The body carries the moving string and bolt.
The rigid bow fractions of its near level are 48.88%, 22.76% and 11.94%.

| Mesh | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---:|---:|---:|---:|
| Previous body | 8,977 | 4,606 | 2,374 | 1,221 |
| Candidate body | 11,940 | 3,992 | 1,590 | 900 |
| Previous body shadow | 8,183 | 4,089 | 2,018 | 993 |
| Candidate body shadow | 1,108 | 990 | 594 | 350 |
| Previous bow | 556 | 278 | 138 | 67 |
| Candidate bow | 1,072 | 524 | 244 | 128 |
| Candidate bow shadow | 220 | 166 | 104 | 72 |

The near level uses its extra triangles on closed fingers, cheek and beard, and the folding garment.
All reductions retain the high openings over the thighs and the pointed centre. I joined the visible lining to the scales
so it no longer flashes through them when running. The first reduction keeps individual fingers,
the outline of the braid, the ring and separate eyes. At the second I kept the horns rooted,
the collar closed behind the beard and the ring visible. The last uses painted eyes and buckle.
The reduction retains the endpoints of the wooden stock and the arc of both limbs.
The colour maps at LOD1–3 are 1024², 1024², 512² for body and 512², 256², 256² for the bow.
Body colour and mask are shared across tiers at each level. The shadows use no textures.

| Gate | Measurement | Evidence |
|---|---|---|
| GLB | Both files passed. Two body primitives near, one per reduced mesh and shadow. One bow primitive per level. | check.log, pack.log |
| Shared see-through | 0 holes on 4,774,030 / 4,756,059 / 4,738,432 / 3,882,366 rays on body LOD0–3 respectively. Total 18,150,887. | holes.log |
| All keys, colour | 0 leaks in 28,371,597 / 27,732,708 / 27,213,992 / 28,268,381 samples. | seals.log |
| All keys, shadows | 0 leaks in 28,480,843 / 28,324,521 / 27,026,504 / 25,285,751 samples. | seals.log |
| Rigid bow | 0 leaks on 13,031 / 12,836 / 12,812 / 12,484 colour samples and 12,737 / 12,456 / 10,464 / 10,787 shadow samples. | seals.log |
| Skirt | Belt to hem minima in front centre / rear / all panels are 79.08 / 50.06 / 50.06° in both walks, 78.61 / 46.26 / 46.26° in Running, 78.61 / 46.28 / 46.28° in Sprint. | metrics.log, profile.log |
| Colour silhouette | Largest area difference against preceding level over five poses, body 3.65 / 5.87 / 7.99%, bow 5.12 / 14.64 / 14.85%. | profile.log |
| Shadow silhouette | Same measure, body 12.16 / 3.12 / 8.89 / 11.72%, bow 18.17 / 8.53 / 27.90 / 13.38%. | profile.log |
| Private cook and game | Cooked both desktop GLBs under the project. 88 full 1600 × 900 images from 20 tours including old, candidate and m406. No model load errors. | review/ingame, each tour.yml, render.log and game.log |
| Integrity | Both GLBs and the three-row patch passed sha256sum --check. All 3 frozen atlas files passed too. git apply --check succeeded on the patch. | ready/sha256.txt, work/uv/FROZEN |

The extra visibility test compares edge pairs after welding by position and skin weights and checks
14 directions at a 96-pixel grid on all 750 body keys, including the four shadow levels.
It found no backface leaks in 220,704,297 body samples across those eight meshes.
It compares the nearest surface and nearest front face, repeating suspect pixels in double precision
before counting a gap over 25 mm. The bow is rigid, so its independent visibility check uses one
orientation across 14 directions per level. The pose and grip checks use the attached bow throughout.

The comparison sheets use nominal bounds diameters per engine/render/ModelLod.h.
Live colour transitions are 500 / 200 / 80 screen pixels. Shadow transitions are 256 / 192 / 64
shadow texels, with both sets subject to 10% hysteresis. S0 has no finer shadow, so I show it
against the full geometry at 384. Each frame uses the near posed mesh's bounding diagonal as a
scale reference. The isolated bow uses its own diagonal. The right pair shows the nominal size.
The other pair enlarges it. These are controlled comparisons. Actual camera distance also depends
on focal length, animated bounds and the previous level. Differences use absolute coverage change
divided by union area at each size, including antialiasing. On thin shapes a one-pixel change matters.

## Private game review

I used the existing minimized executable with VSync on. I turned off HUD, enemy bars and damage
numbers. The C pass supplies the 15 captures in group, shade, dungeon, far1–3, shade1, dungeon1
and fidget. I repeated the five Fidget shots after checking the final finger clearance.
The action tours below are from B2. The two sets of screenshots use the same camera and summons. I played Walk2 in place,
then controlled the green dwarf's Attack and Hit to see both sides of release and the full flinch.
Lethal damage drives the collapse. A second hostile dwarf closes the distance and attacks under AI.
The bag that appears where the green one falls is the game's loot transition. The two runs are
paired by action, without claiming matching subframe times. I removed the private game and cook.

At eye height the stock settles, the string snaps 138 mm forward, the bolt disappears and the
muzzle kicks up as the support hand opens. The bolt returns on lowering. Even without a missile
the pause and kick read as a shot. The game camera is higher, looking down. Its captures bracket
the event. See victim.jpg and line.csv for the precise release.

### Tone against sa0

I prefer C at first glance. The darker shoulders and crown frame the eyes, and the comb
and thin cuts still pick up the light. The plate median is within 1.2 of the bitmap.
The crown is still lighter than sa0. Going darker would cost separation in the dungeon.

| ID 176, median luma | Native sa0, palette 634 | B2 in sun | C in sun | Decrease from B2 |
|---|---:|---:|---:|---:|
| Crown | 33.3 | 72.1 | 44.0 | 39.07% |
| Lit patch on crown | 50.2 | 107.4 | 63.7 | 40.74% |
| Both shoulder plates | 41.6 | 64.1 | 40.4 | 36.97% |
| Boot | 20.9 | 36.4 | 25.0 | 31.54% |

tone.log gives the rectangles on the native bitmap and the unscaled game captures.
tone_b2.json preserves the B2 measurements. Percentages use unrounded values.

### Light on the metal

I compared the middle dwarf (ID 176) in daylight on the shore, in the shade of the tavern
in Ravenshore and between the torches in 7d29.blv. These are median / 95th percentile luma
from 8-bit RGB in fixed rectangles of the original screenshots. Each pair of rows uses the same
camera. The precise rectangles and min/max are in light.log, regenerated by pairs.py.

| Light | Level | Helmet | Scales beside beard | Front tongue |
|---|---:|---:|---:|---:|
| Day | 0 | 63.7 / 132.4 | 35.0 / 71.1 | 53.0 / 95.9 |
| Day | 1 | 58.8 / 132.5 | 30.2 / 54.7 | 54.2 / 89.3 |
| Shade | 0 | 30.0 / 41.5 | 26.1 / 55.4 | 33.9 / 66.6 |
| Shade | 1 | 30.0 / 39.9 | 23.5 / 43.9 | 34.7 / 59.7 |
| Dungeon | 0 | 9.3 / 18.9 | 11.5 / 34.2 | 12.0 / 32.2 |
| Dungeon | 1 | 9.5 / 18.4 | 9.7 / 25.8 | 12.1 / 27.9 |

The helmet column uses the small lit patch from the table above.
The helmet catches direct sun more strongly than the mail. In shade the scales and their
bronze lips are still distinct. The dungeon is dark enough to lose most of the fur and belt
detail, but the glints, rim and rings remain visible at both levels.

## What still shows

- The installed shoulders glint more. C keeps the native dark hide. The three overlapping
  courses are still visible. The rim of a bracer and the moustache look angular close up.
  A narrow gap under the beard is visible in profile. The tip bends more sharply in Hit, especially with the head turned down.
- The four curled fingers skim 1.29–8.70 mm clear during the stroke. The butt stays 21.78 mm
  from the lowered plate at aim. I kept the accepted hand contact and shot.
- The mail gathers under the belt over the lifted thigh. All 32 panels stay steeper than
  45° from belt to hem over 174 sampled keys in the four gaits. The small inside edge shows during the fall.
- The braid and expression simplify at LOD1. At LOD2 the light edge steps around the wrist.
  Forcing LOD3 up close shows angular legs and a blurred ring. The final shadow simplifies the hands
  and has a tiny gap between layers at the hip during the fall. The bow shadow thins most at S1 to S2
  in the fall. I checked the actual shadow geometry in the silhouette sheets. I could not
  distinguish a clear cast shadow on the shore in the game capture with shadows enabled.
- All requested model gates ran. I did not change or run the installation regression, build
  the engine, install models or modify the live rows. No Meshy calls. STOP C awaits review.

## SHA-256

```
dd708b5ead639d6e738a54e48e14f1b7982e1146bf0b452fcfcafe474345f526  mm8_m632.glb
ecd1e7042a849c3bb028c014be23bbf07b1f745a47c59d225b5fabc1d59a0dc2  mm8_m632_crossbow_astra.glb
c8bb9de14e4f25d4a17c2f1ea8cb333920722311417857b152197cd6f602eeb0  actors_rows.patch
```

## Picture index

The first glance comparisons are at the top. The files named fix1 and fix2 are the earlier A2 to B comparisons.

### Game comparisons

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/gameFall.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/gameFight.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/gameGroup.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/gameRange.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/gameShot.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/gameWalk.jpg

### Full figures and faces beside the native sprites

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/faceA.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/faceB.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/faceC.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/tierA.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/tierB.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/tierC.jpg

### Materials and hands

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/boots.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/bow.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/handL.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/handR.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/head.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/mail.jpg

### Shot and hand paths

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/Attack.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/Attack2.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/paths1.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/paths2.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/shoulders.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/stroke.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/trajectory.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/victim.jpg

### Look limits and cloth

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/look.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/skirtStanding.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/skirtAttack.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/skirtRunning.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/skirtSprint.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/skirtWalk2.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/skirtWalking.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/turn1.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/turn2.jpg

### Other clips

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/Dead.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/DeadExtra.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/Death.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/DeathExtra.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/Fidget.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/FidgetExtra.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/Hit.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/HitExtra.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/Running.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/RunningExtra.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/Sprint.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/SprintExtra.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/Standing.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/StandingExtra.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/Walk2.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/Walk2Extra.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/Walking.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/WalkingExtra.jpg

### Body and bow at colour transitions

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/BodyLOD1.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/BodyLOD1Extra.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/BodyLOD2.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/BodyLOD3.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/BowLOD1.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/BowLOD1Extra.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/BowLOD2.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/BowLOD3.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/approach.jpg

### Shadow transitions

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/BodyShadow0.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/BodyShadow0Extra.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/BodyShadow1.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/BodyShadow2.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/BodyShadow3.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/BowShadow0.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/BowShadow0Extra.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/BowShadow1.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/BowShadow2.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/BowShadow3.jpg

### UV and wax checks

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/Body_density.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/Body_stretch.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/Bow_density.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/Bow_stretch.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/Head_density.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/Head_stretch.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/b/m632_mm8_m632_head_basecolor.png

### Original game captures

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/ingame/shadow/01-close.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/ingame/bar/

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/ingame/far2/

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/ingame/far3/

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/ingame/fight/

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/ingame/group/

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/ingame/old/

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/ingame/old2/

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/ingame/old3/

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/ingame/oldfight/

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/ingame/oldwalk/

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/ingame/walk/

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/ingame/far1/

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/ingame/oldshade/

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/ingame/shade/

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/ingame/shade1/

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/ingame/olddungeon/

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/ingame/dungeon/

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/ingame/dungeon1/

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/ingame/shadow/
