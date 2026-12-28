# mm7_m302 · STOP D · 26 December 2026

**STOP D is ready for lead E.** The lead accepted STOP C on 26 December. The only changes in the package are the beard fit and detail, the cap and shirt finish and the resulting checksum. Nothing installed, staged or committed. The records live under

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b

## Review 5 · STOP D

1. **Beard on the chest.** I rounded the back around the lapels and blended the existing lock chains with the chest and waist in the beard weights. The front follows the hand during the stroke. The bottom tapers to two unequal points above the buckle. I deepened the hollows between locks, broke up the highlights and carried finer strands into the tip. At rest the nearest coat surface is 7.65–14.19 mm from the back at the eight sampled sections. At 730 mm above the floor the side-view gap fell from 25.83 to 10.28 mm. See drape.txt and spaceD.txt.
2. **Cap and shirt.** The same knit runs up from the turned rim and around the tail. Three soft folds cross the ribs. The sleeve folds cast deeper shadows. I used the darkest sampled native yarn colour at the foot of each cloth ramp and kept the hair ramps. In the game the ribs remain visible on 328 cream and 329 white at LOD0 and LOD1. The dark blue on 323 and dark grey on 330 still separate across the folds. The finest sleeve ribs soften at LOD2.

In profile the beard is about a third as thick as it is wide at 880 and 680 mm. It is fuller at the bend over the trim (90 by 195 mm at 820 mm). The turn is still angular in a strict side view. A narrow strip of light remains between beard and vest. It widens under the chin. The projected gap and the nearest surface distance measure different things. At the most extreme looks the strands still fold sharply and can overlap one another under the mouth, especially on the reduced heads. I saw no cloth emerge through the beard.

I checked the new pictures at full size against the enlarged bitmaps. The current game comparisons reuse the installed captures at the same camera positions. I repeated the candidate line at all four levels, the back views and the comparison with the guard. The accepted combat sequences remain the STOP C record. The closed clips, face, hands, body outside the beard, club and rows match the accepted data. See compare_d.txt and seal.txt. Both five-entry manifests verify. The rollback copy is independent of ready/.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/work/ready_stop_c

### STOP D pictures

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/head_brown.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/head_white.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/head_black.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/side.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/beard_motion.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/beard_follow.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/game_L0.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/game_L1.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/game_rows.jpg

Earlier reviews below record their own results. The measurements, package and picture index at the end refer to the current export unless marked historical.

## Review 4 · STOP C history

1. **Row colours.** I assigned the ramps by following each descriptor's standing sprite to its frame palette. The skin names stay on their original rows. MM7 322 is purple with a black beard, 323 dark blue with yellow blond, 324 pale blue with orange and 325 green with brown. The same correction reaches 14173–14176 in Rise of Baa. The other five looks stay put. The nine-row picture shows the native bitmap recoloured from each row's ACT beside the installed and proposed models on Emerald Island.
2. **Live melee.** In the private table I changed only MM7 322's AI from Wimp to Normal. The infected peasant already has Normal AI. I mounted `standard:rise_of_baa` for the second run. Each hostile actor chose pursuit and melee on its own. Attack started over Jog and took over the whole body before impact. I used an unarmoured level-one knight with 45 HP and AC 1, with immortality off. Both attacks passed the armour roll and applied physical damage. I left attack stats, range, the club and the clip alone.
3. **Package.** I updated the ramp file, export, ready GLB, checksums and reports. Both regenerated row proposals, the patch and the club retain their previous hashes. I checked the following on the STOP C files. The unchanged motion, surface and geometry results below are from B2.

| Check | Result | Record in review/stop_b |
|---|---|---|
| Native assignments | 9 ACT source hashes, 18/18 row bindings, 72/72 matching ramp pairs across head and body at LOD0–3 | palettes.txt, rows.txt, seal.txt |
| Scope | 32/72 pairs moved. All 14,791,040 binary bytes identical. Reversing the ramp assignments in a test copy reproduced the complete B2 SHA-256. All 23 settled comparisons passed. | remap.txt, settled.txt |
| MM7 322 | Pursuit at 0.008 s, melee at 1.773, impact at 2.445, elapsed 0.672 s. Shot 07 → 08, HP 45 → 41. | strike.txt, work/film/ai/ |
| Rise of Baa 14173 | Pursuit at 0.008 s, melee at 1.938, impact at 2.609, elapsed 0.671 s. Shot 07 → 08, HP 45 → 44. | strike.txt, work/film/baa/ |
| Stationary party, separate trials | 322 missed once then hit for 3 and 4. 14173 hit for 2 then missed. | stationary.txt |
| Package | check_glb found no failures in either GLB. Export, ready and private cook input identical. Patch dry run passed and 5/5 manifest entries verified. | check.txt, seal.txt, ready/sha256.txt |

The engine reports the animation time entering the impact step as 0.664 s. The next 1/128 s tick crosses the 0.667 s event at key 20. Both HP drops first appear with the impact in the same console sample. The overhead club comes toward the viewer in 07 and passes down the centre in 08. The layer adds the green skin and blood visible in the lower strip.

The game permits a melee hit beyond the physical length of the club. For the close views the dwarf started 840 units away. After he chose melee, the party stepped forward 162 units during the wind-up. The pictures show the swing and damage timing. They do not establish mesh contact at maximum AI reach. The stationary trials also recorded damage without that step. I reviewed the 43 final game captures and 11 new or refreshed plates at full size. The candidate's purple is brighter than the installed purple. The existing far cuff crease and isolated LOD3 ray remain as accepted.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/game_rows.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/game_strike.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/strike.txt

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/stationary.txt

## Review 3 · STOP B2 history

I retained the STOP B tracks and timings, skeleton, elbow solution, nine ramps, face skin recipe, sleeves, trousers, belt, boots, club, rows and ±30°/15° limits. I refroze only the head. The existing far and shadow layouts use the revised bind positions and weights. See settled.txt for the comparison with the STOP B hashes. Repacking the head resamples the facial skin.

1. **Club grip.** I curled the thumb at both joints and seated its pad against the index side of the grip. I curled all four fingertips around the tapered section. The furthest thumb vertex lies 2.10 mm inside the finger outline across the shaft. I tightened the bend again after seeing the first private melee frames. The web moved by less than half a millimetre. The grip plate looks along four directions at rest, loaded at k13, striking at k20 and following through at k25. See the player's view in game_melee.
2. **Jaw.** A thin strip runs up under the cap in front of each ear. Both sides widen below the cheek, under the jaw and into the chin. I checked the outward face order on each side. The back of the beard is deeper, with some weight on the chest to keep it clear in the fall. The open space is measured along the forward axis in the Standing profile. At 730 mm above the floor, it shrank by 61.70 mm, from 87.53 mm to 25.83 mm. At 860 mm the silhouettes now overlap by 3.32 mm. See spaceB.txt and spaceB2.txt.
3. **Hair.** I used the direction of growth on each part to carry the soft grooves, shorter highlights and fine strands around the sides and back. The brow hairs slant outwards and the ends taper. The lower edge of the nape is uneven. The three five-view plates put the sprite above each 700 px view.
4. **Fleece.** I used overlapping open curls with cream highlights, warm hollows and reduced cavity contrast. The collar and both boot cuffs undulate. The same fleece covers the armholes and waist.
5. **Cap.** I tucked the construction cord under the fabric and suppressed bright flecks in the knit. A soft dark seam remains.
6. **Neck band.** The wool now rolls around the neck from one lapel to the other, with a rounder turn at the jaw.
7. **Iris and studs.** The painted iris rim, pupil and catchlight use radial falloff. I shaded the studs as domes and faded the outside edge into the leather.
8. **LOD3.** The exposed scalp takes hair colour from the same ramp. The exposed strip beneath the bracer takes leather colour. This uses the existing textures, with no added triangles, materials or draws.

At B2 I checked all 70 plates at full size against the enlarged native sheets. I also reviewed the 66 private game frames, the nine refreshed clay and sculpt plates and 34 texture and material maps. The corrected game comparison shows 322 in purple with a black beard on both figures. The installed figure has a younger face. The candidate's face has less fine contrast than the guard's.

### Observations at B2

- In the player's view the thumb tip now finishes against the bent index. From high above at the start of follow-through the middle of the thumb still projects almost straight for a frame. In the last hand close-up a sliver of air shows under the arch of the thumb. There are facets on the little finger.
- The beard is fuller and more combed than the sprite. Its lower edge looks blunt from below in Hit. The cheek line is sharpest on white and blond. A small strip of skin below the ear is visible in profile. The strands take a sharp bend just below the mouth when he looks down at the full turn. The lower row in look.png shows the rejected stock angles. The proposed angles are in the top row and in corners.jpg.
- Some studs still show the polygonal leather boundary when enlarged. The crown no longer carries a bright stripe. There is a faint short glint above the brim in a few game frames.
- LOD3 no longer has the bright patch on the back of the head. I can still see a dark V at the cuff when I force the far mesh up close, also on LOD2. Further changes to the underlying folds would disturb the settled reductions. I could reproduce the single LOD3 ray but could not pick out a hole at the switch or in the wind-up. The Levels and Rows sections describe the other distant simplifications and the limits of the camera test.

### Requested details

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/head_brown.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/head_white.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/head_blond.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/grip.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/fleece.jpg

## Review 2 · historical STOP B work before Review 3

I made the nine changes on the bind mesh, sculpt and clips, reran the affected tests before unwrapping, then measured the painted export again. In the first two plates the left member of each pair is A2. The right member is the revision. The three pairs under point 8 are the displaced meshes in the same light. The clay views under review/stop_a were reused for the Review 3 repairs.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/revision1.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/revision2.jpg

1. **Elbow and wrist.** I distributed the turn over nine additional sleeve joints per arm. The attack retains the step, timing and wind-up. I shifted the torso laterally 11 mm at contact to open the elbow a little. At keys 18–22 the right sleeve keeps 93.621, 92.126, 91.540, 92.584 and 94.389% of rest width. Across 349 keys on each side the minimum is 91.54% at k20. Left minima are 98.930% in Hit and 98.573% in Fidget. The whole hand angle relative to the distal forearm is 38.623° at impact. Measuring from the proximal forearm also counts forearm roll and gives 49.538°. Neither measure exceeds 45° during sustained carries.
2. **Beard.** A continuous, deeper fluted shell runs from below the nose to the point. The moustache no longer caps separate locks. The open space behind the taper remains. Two chains lift it in Hit and Death. At the downward look limits the strands bend sharply below the mouth.
3. **Cap.** One narrowing loft turns over the crown and into the centred return. The raised cord crossing the crown caught a thin highlight at B. The three tail joints still follow the motion.
4. **Fleece.** The lower armhole turns back into a closed ring on the vest. The back neck band is thicker. I kept the depression beneath the jaw for downward looks and checked all four limits with the arms up.
5. **Free hand.** The left thumb draws in and the fingers curl halfway in Standing, Walking and Jog. They open into the stroke and reaction. The fitted right grip was revised again at B2. See hands.jpg and the wrist films.
6. **Death.** Shorter thigh roots meet a tan seat which closes the space under the belt. I inspected all 37 waist views, including k25–26 around .857 s. At k24–25 the row of X stitches rotates into sight on his right leg. The vest stays behind the trousers. A crease remains at the raised thigh.
7. **Hit.** The ankle peaks at 396.9 mm. At k17 (.559 s) it is still 93.2 mm high and the chest is at 0.3°. At k18 (.592 s) those values are 79.6 mm and 2.0°. Both settle at 76.0 mm and 2.4° at .625 s.
8. **Sculpt.** I replaced the repeating grids with tapering crotch and knee folds, worn hide grain with a few pinches at the waist, and three interrupted brow furrows. The high mesh is the source of the normal and cavity detail.
9. **Pupils and studs.** I increased the radial subdivisions, softened the eye transition and painted the catchlight and the domed stud highlights. The pupil reads rounder. The iris perimeter and stud outline still show facets at the magnification in revision2.jpg.

## Measurements from the candidate

All angles are in degrees. Kinematic checks use the exported track times. Motion trace samples at 30 Hz, hence its .60 s last Hit sample. The clip itself lasts .625 s. All overlap counts below refer to the configured part pairs.

| Check | Result | Record |
|---|---|---|
| Structure | check_glb reports no FAIL for both files. 85 joints of 110, ≤4 weights, 8 clips, 32 embedded images. Two primitives per body level and one per shadow and club level. | check.txt, detail.txt, measure.txt, wax.txt |
| Proportions | Height 1.282194 m. Head 22.540%, shoulders 41.376%, belt 45.793%, knees R/L 23.374/25.186%, ankle separation across/depth 16.378/24.801%. The hidden cap cord accounts for the change in overall height. | measure.txt, turn.jpg |
| Hands | 427 vertices, 850 triangles, one closed component, Euler 2 per side after joining the UV splits by source index. 0 grip self-crossings in the build. | round2.txt, refit.txt |
| Sleeve | Twelve cross-sections and eleven halfway samples per side per key using the smaller in-plane singular value. 16,054 samples. Original rings 100.0% minimum, interpolated 91.54% minimum, threshold 80%. | sections.txt |
| Whole wrist angle | Right distal / proximal maxima in Standing 24.143/35.740, Walking 23.014/24.373, Jog 25.013/26.266, Attack 38.623/49.607. Left Fidget briefly reaches 63.246/68.185 at k56 as the hand leaves the beard. | angles.txt, metrics.txt, arm_Attack.txt k20 reports 39° bend |
| Gait | Walking and Jog strides 1.220 and 1.730 by both measures, both trusted. Rows 1.22 and 1.7295. Standard and MAW speeds 1.56/3.13, playback 1.28×/1.27×. Floor 9/9. PASSED. | gait.txt |
| Sway | Walking up 3.3%, side 3.0%, pelvis 2.4%, nod 3.2°, tilt 0.0°, lean 6.8°, quick 0.2%, stance 22%. Jog 5.5%, 0.7%, 1.2%, 3.2°, 0.1°, 2.2°, 0.7%, 23%. Both OK. | sway.txt |
| Attack order | Peak °/s at key. Pelvis 293.33 at 14, chest 466.03 at 16, upper arm 668.58 at 17, forearm 996.82 at 18, weapon 1283.93 at 20. Left step 134 mm forward, 19 mm out, 52.72 mm up. | measure.txt, energy_attack.txt |
| Strike | 15.9360 m/s peak at .667 s, tip 6.151 mm toward his left, 1.086987 m high, 1.079057 m forward. Pitch 0.4°, yaw −7.1°, elbow 49.4°. Still 12.28 m/s at .700 s. Head clearance minimum 11.3 cm, free elbow at least 9.149 cm below the shoulder. | round2.txt, energy_attack.txt, measure.txt, detail.txt |
| Body effort | Right hand 5.5 standing head-joint heights/s, pelvis travel 20%, drop 10%, pelvis and chest turn 51° and 96°, chest lean 34°, step 13% in trace units. | energy.txt |
| Arm in torso | 0 of 349 keys flagged beyond the 9 cm shoulder exclusion. 0.0 cm maximum. | arm_Attack.txt and the seven other arm clip logs |
| Arm spin | Right upper arm 9.9°, forearm 30.6°, hand 33.6° peak axial change per attack frame, hinge turn 32.2° absolute. Elbow flex 26.3°–102.4°. | arm_spin.txt |
| Scan | 8 clips, 0 warnings. Maximum upper arm spin 28° and forearm spin 78° over 0.1 s on Attack right. Peak hand speed 7.2 heights/s on Hit left. | scan.txt |
| Cloth | 289 vertices driven mainly by the lock joints and 127 by the cap joints on the split skin. Peak steps 38.3 and 72.4 mm per 1/30 s in Hit at .200 and .167 s respectively. Only the cap shows a reversal above 25% at .267 s (76%). No consecutive high reversals. No skirt, so robe_wobble does not apply. | cloth_motion.txt |
| Grip and stroke | Distal thumb to index surface 0.243 mm. Finger gaps to shaft by surface group 0.27, 0.10, 0.32 and 0.57 mm, thumb 0.79 mm and palm 1.12 mm. Distal pads alone measure 0.27, 0.10, 0.32 and 0.64 mm to wood. The thumb tip lies on the index. Grip drift under 0.01 mm. Left hand to beard 1.54–5.69 mm at k15–55. | contact.txt, round2.txt |
| Feet | 0 keys below floor to .01 mm. Right planted step 0.0 mm in Attack and Hit, left planted maximum .8297 mm in Attack. Maximum knee pole offsets in Attack 5.2° left, 11.9° right. Jog has 33.1 mm of flight. All endpoint checks passed. | measure.txt, metrics.txt, Attack.csv |
| Fall | At rest club .70 mm, lowest fingers L/R .90/11.62 mm, edging .35 mm, hook .75 mm and soles .00 mm above floor. Dead holds the final pose. | Death.csv, Dead.csv, waist.jpg |
| Mesh contact | 349 keyed poses. 0 reported hand, bracer or club crossings. Construction overlaps remain between sleeves and torso, upper leg roots, face/nape and collar. Signed nearest distances at concave seams do not measure through-depth. | contact.txt |
| Beard and coat | 0 crossings on each of LOD0–3 in 349 keyed poses and 1,124 turn combinations per level. Nearest clearance at Standing key 0 across eight LOD0 sections 7.65–14.19 mm. | distance_contacts.txt, drape.txt, spaceD.txt |
| Head corners | 281 living keys × 4 corners = 1,124 at ±30°/15°. 0 hook, sideburn, beard, hand or weapon collisions in the checked pairs. look_check shows neutral values without engine ramps. | contact.txt, look.txt, look.png, corners.jpg |
| Stock limits comparison | **Fails** at ±45°/25°. 181 cap/coat, 10 sideburn/coat and 58 beard/coat overlaps across 1,124 corners. Counts can coincide. All proposed rows use ±30°/15°. | live.txt |
| See-through | 14 directions on all 349 keys at each level. L0 0/21,899,563, L1 0/21,794,685, L2 0/21,578,249, L3 **1/21,436,096**. Repeat of L3 Attack alone 1/2,900,338. k9, .300 s, azimuth 300°, elevation −25°, right forearm. One isolated ray, no cluster. | see.txt, ray.txt, forearm.jpg, far80.jpg |
| Bind and sculpt | The rebuilt grip clears the club. The new beard, hair and collar pass the contact sweep before baking. The detailed mesh has 1,771,328 triangles in 42 bake groups. Frozen UV coordinates and the vertex data outside the beard match STOP C. | refit.txt, refit_contact.txt, high.txt, compare_d.txt |
| Rows | 9 MM7 + 9 Rise of Baa, 18/18 clip sets and nodes resolved. 9 distinct ramps per primitive, same base and mask indices for each set at each level. Patch passes git apply --check. Five SHA-256 entries verified. | rows.txt, scripts/rows.py, scripts/seal.py, ready/sha256.txt |

## Colour and surface

The raw bitmaps decide the centred hook, uncovered ears, fitted thigh and leg crosses. The descriptor and frame tables decide palette order. The masters displace the cap curl, broaden the breeches and omit stitches. I retained the approved knotty club. Its paint and attachments are shared elsewhere.

| Variant | MM7 | Native ACT | Knit | Hair |
|---|---:|---:|---|---|
| m302_a1 | 322 | 303 | purple | black |
| m302_a2 | 323 | 304 | dark blue | yellow blond |
| m302_a3 | 324 | 305 | pale blue | orange |
| m302_b1 | 325 | 58 | green | brown |
| m302_b2 | 326 | 307 | red | white |
| m302_b3 | 327 | 308 | rust brown | grey |
| m302_c1 | 328 | 309 | cream | dark grey |
| m302_c2 | 329 | 310 | white | dark blond |
| m302_c3 | 330 | 311 | dark grey | yellow blond |

The nine ACT inputs pass their recorded source hashes. Each look has two linear 16-stop ramps. R is shirt and cap, G is beard, brows, sideburns and nape. The remaining paint is common. I lifted the white beard and shirt after inspecting the first bake and suppressed green showing through the bracers. The white sleeves keep their ribs and the dark beard retains strand separation. The two bright blonds have an olive cast consistent with the bitmaps.

| Texture gate | Body | Head | Record |
|---|---|---|---|
| Bind atlas | 7,748 tris, 120 islands, 72.9% coverage, equivalent 874 px | 4,188 tris, 62 islands, 77.0%, 899 px | uv.json, quality.txt |
| Density p10/50/90 and spread | 456/526/587, 1.29 | 566/638/705, 1.25 | quality.json |
| Stretch p90 and fragment area | 1.23 and 0.0% | 1.32 and 0.0% | quality.txt |
| PartUV + Sparrow | 4 runs, best k .9701 | 4 runs, best k 1.1188 | unwrap.txt, work/frozen/*.json |
| Wax heuristic, selected pixels | 608,785, mean 130, SD 49.7, p5–95 65–212, fine 7.85 | 301,359, mean 136, SD 21.0, p5–95 99–171, fine 5.08 | wax.txt |
| mm7_m406 comparator | 504,579, mean 123, SD 23.9, fine 5.43 | 89,065, mean 119, SD 21.9, fine 6.63 | wax.txt |
| Normal deviation and ORM means | 12.6 and 193/219/0 | 8.5 and 197/224/0 | wax.txt |

Blender warned during trial unwraps. Failed chart candidates were discarded. Both frozen sets used PartUV and Sparrow without fallback and passed the nondegenerate UV and corner correspondence assertions. Maximal chart fit was checked at 2,048 and the textures are 1,024. The red in weak.jpg marks low weight from view projection, including hidden faces. Those areas receive the same surface-space materials and baked occlusion. wax_probe selects by colour and also picks up warm leather and the light wool. Its readings are comparative. The head has less fine contrast than mm7_m406. The nose and cheeks retain warm and cool mottling.

Five material studies came from the built-in image generator with guides rendered from the model. The projection uses their local detail with broad light removed. Directional knit, hair, grain, edge wear, warm/cool skin and pores continue across the islands. The 20-ray, 26 mm sculpt bake supplies the local hollows, combined with 10 longer 84 mm rays. Hardware highlights are painted. Meshy cost 0 credits. The guide and output pairs are beside the prompts.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/references_repaint/prompts.json

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/textures/m302_ramps.json

## Levels

Body switches compare adjacent levels at 500, 200 and 80 px projected diameter. Shadow switches use 256, 192 and 64 px. The source GLB has 16,010,464 bytes and the separate club has 343,984. The existing body source is 12,150,264 bytes. The coloured levels have two material sets each. Reduced atlases are independent rebakes from LOD0. The STOP C package supplies the unchanged covered texels outside the knit and beard. At LOD1 I narrowed the second-last section and brought the tip forward 10 mm to keep it clear of the back. At LOD2 and LOD3 the lapels bridge the curve below the chest. I shaped the back of the beard around the simplified lapels and moved the taper forward 14 mm. All nine looks survive on each. Shadow meshes have position, joints and weights only.

| Level | Previous body → candidate | Previous shadow → candidate | Club retained | Head and body, each | Body / head coverage |
|---|---:|---:|---:|---|---|
| 0 | 8,755 → 11,936 | 8,755 → 1,174 | 1,104 | 1,024 | 72.9 / 77.0% |
| 1 | 4,376 → 3,736 | 4,376 → 976 | 552 | 1,024 | 56.2 / 64.9% |
| 2 | 2,187 → 1,558 | 2,187 → 590 | 192 | 512 | 50.9 / 59.7% |
| 3 | 871 → 894 | 871 → 344 | 96 | 256 | 42.2 / 51.5% |

LOD0 spends its extra triangles on the hands, face, beard, sleeve sections and actual crosses. LOD1 keeps finger groups and the boot outline. On the first distant reductions, the waist opened, the green shirt poked through the vest and the shadows broke at the boots. I rebuilt the leg rings, shortened the hidden shirt, used continuous vest shells, gave the boot sole its own dark band and joined the shadow trunk. At the two smallest levels I prioritised the curl and beard silhouettes. At high magnification one can see coarser fingers, a pointed LOD3 thumb at Attack k19, angular elbows, a crease by the bracer, a fold across the fleece, weak leg stitches and square toes on the shadows. The far atlases are more fragmented than LOD0. See quality.txt. At their actual switch sizes I could see no open seam.

## Rows and private game

All 18 rows use standing, cast and unused ranged = Standing, walking = Walking, run = Jog, attack_melee = Attack, hit = Hit, fidget = Fidget, dying = Death and dead = Dead. No caster among 322–330. The new melee lasts 1.500 s with impact .667 s. Native attack aliases reuse the 1.000 s walking action. MM7 previously called Standing and the layer Jog. Both keep scale 89.57, yaw −1.570796327, upper root B_Spine, B_Neck and B_Head for look, Sword for the club. Xeen uses stock 322 and 325. I checked Xeen by binding only. The accepted STOP C melee tests cover both MM7 and Rise of Baa.

I used a private copy on Emerald Island with HUD off and VSync on. I mounted the cooked candidate and row overrides above read-only hard links. In game_pair.jpg, current is left, candidate right. The party is 322, mm7_m406 (404), 326. The second row is the near view. Both 322s use the purple and black look. The static line uses forced LODs near the bridge, so the outside actors can appear over the bank. The earlier game_fight and game_melee films show the staged B2 test from the player's eyes, using the ACT 58 look now on 325. A hostile peasant ran away, so I triggered Walking, Attack and Hit via PlayActorClip on an immobile actor. The close swing goes below the camera on the follow-through. The fall and corpse use real damage, with combat text off and corpse retention on. See game_strike for natural AI selection and damage timing. The GLB film and attack table show the exact hit key.

I also forced LOD3 close to the camera during the wind-up. The ground prevents the −25° view in the game. I checked that angle directly on the skinned GLB at k9 and the surrounding keys in forearm.jpg. I saw a dark crease at the edge of the bracer and an angular elbow. I could not see a gap in either view. The isolated ray is still reproducible. The private game copy has been removed.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/work/film/sleeve/sleeve_03.png

## STOP D package

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/ready/mm7_m302.glb

SHA-256 `c6da32bea9ed58f55aef1344a7138283233fba0f2b3c6396677aa0f4c30b6936`

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/ready/mm7_m302_club.glb

SHA-256 `28d6855242e19ddea033e39eb0be7d45f8e47e7a694d597cbc9f0610f1b895b1`

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/ready/mm7.rows.yml

SHA-256 `8f67baec3d9079b52bb4f611d8eb3590ee7ed486b9eb1dc5931468f27dce37cd`

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/ready/rise_of_baa.rows.yml

SHA-256 `c407e1cb155d2f9ae4f491cd5500ae795fb795e6627d9a52a9d19cc836a9def1`

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/ready/actors_rows.patch

SHA-256 `ebf4223c56658491045272c63267909d08a2f1a91ed443d074693bff97589693`

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/ready/sha256.txt

## Picture index

For STOP D use the Review 5 pictures above, faces, looks, corners, look, all levels and shadows, game_L0–3, game_backs, game_pair and the separate AO and weak projection maps. Other pictures in this index are earlier records, including the wrist and motion films, game_strike from C, the grip, fleece, density and stretch sheets. Use quality.txt for current density and stretch. The close-ups isolate the hands, which leaves the top caps of the bracers exposed. The grey look check shows candidate angles in its top row and the deliberately failing old angles below. The colour renders and private game use the palette ramps.

### Shape, looks and light

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/contact.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/corners.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/faces.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/forearm.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/hands.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/head.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/look.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/looks.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/materials.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/painted.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/shoulder.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/turn.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/waist.jpg

### Motion and trajectory

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/Attack.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/Dead.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/Death.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/Fidget.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/Hit.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/Jog.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/Standing.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/Walking.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/arc_0.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/arc_2.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/paths.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/release.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/victim.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/wrists_Attack.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/wrists_Attack_release.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/wrists_Dead.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/wrists_Death.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/wrists_Fidget.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/wrists_Hit.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/wrists_Jog.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/wrists_Standing.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/wrists_Walking.jpg

### Levels and shadows

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/far.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/far200.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/far500.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/far80.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/far_heads.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/far_tiers.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/shadow.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/shadow192.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/shadow256.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/shadow64.jpg

### MM7 captures

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/game_L0.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/game_L1.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/game_L2.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/game_L3.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/game_backs.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/game_fight.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/game_melee.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/game_pair.jpg

### Atlas checks

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/body_ao.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/body_density.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/body_stretch.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/body_weak.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/density.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/head_ao.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/head_density.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/head_stretch.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/head_weak.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_b/weak.jpg
