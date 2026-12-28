# mm7_m302 · STOP A · 26 December 2026

Historical figures only. The shared export, logs and picture paths now show [STOP A2](STOP_A2.md).

**Astra, round 1.** Review the new body with the approved separate club attached on Sword. The export contains eight motions and 13 untextured preview materials. The two nine-row proposals answer all clip names. The existing game has not changed. The body SHA-256 is `59d665316bc25182c623a71ca091ef163a24e9d7cbf2b5852435defdf73ca1d1`.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/export/mm7_m302.glb

/home/pjasicek/github/OpenYAMM/assets_source/worlds/mm7/models/mm7_m302_club.glb

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/ready/actors_rows.patch

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/ready/mm7.rows.yml

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/ready/rise_of_baa.rows.yml

## What to look at first

Compare the second and third rows of the five-view sheet. The pointed nose sits ahead of the brow, the ear clears the cap and the curl has daylight underneath. The beard hangs clear of the vest in a single tapered shell. The boot cuffs land below the knees and the outer seams have raised crosses. I followed the original bitmaps for the cap centreline, head width, fitted trousers, beard flight and fall. I kept the original separate club even where the master gives it a different surface.

| Landmark as a share of height | Bitmap estimate | Export |
|---|---:|---:|
| Crown to chin | about 20–22% | 21.90% |
| Upper sleeves at shoulder height | about 40–42% | 41.79% |
| Belt centre above soles | about 47% | 46.16% |
| Knee above soles | about 26% | 23.57% right, 25.39% left |
| Ankle centres apart, front | about 16–17% | 16.51% |
| Ankle centres apart, side | about 28% | 25.01% |

Read the front and profile at 365 px in compare.jpg. The beard hides the jaw and the cuff partly hides the knee, so the bitmap estimates use the collar and cuff top. The model measures 1.271737 m high. Its knee and ankle figures use joint centres. See measure.txt.

## Rig and clips

The 11,950 body triangles divide into face, ears, brows and throat 2,422, hair and beard 1,856, cap 716, hands 1,192, shirt and fleece-trimmed vest 2,412, belt and buckle 608, bracers 584, trousers and laces 1,008, and boots and cuffs 1,152. The separate club adds 1,104. See detail.txt for each component. The 65 joints include 30 finger joints, two chains of four beard joints and three for the cap.

| Motion | Keys | Seconds | Source and decision |
|---|---:|---:|---|
| Standing | 55 | 1.800 | The approved MM9-derived shoulders retain his stance. Added breath, head movement and a new grip. |
| Walking | 49 | 1.000 | Second approved gait, re-solved to fit the legs and reduce bounce. Compare the paired strips at identical phases. |
| Jog | 35 | 0.700 | Same source, fitted knees and toe roll. His club swings above level on the faster stride. |
| Attack | 46 | 1.500 | MM9 dwarf A supplies the descending swing. LoMM B rises across the waist and misses the forward line. Rebuilt the wrist, trunk, supporting arm, step, impact and recovery. |
| Fidget | 35 | 1.125 | Previous turn with a fitted reach. The fingers trace the beard and release at the belt. |
| Hit | 20 | 0.625 | Native pose, keyed on one planted right boot. The free arm, left foot and beard rise. |
| Death | 23 | 0.750 | Native pose, keyed backwards with raised legs, wide arms and the club beside him. |
| Dead | 31 | 1.000 | Hold the last fall pose, one knee high and beard against chest. |

MM7 monster_data.txt has no spells on 322–330. All nine native melee descriptors reuse the eight walking frames at 125 ms each, one second total, as recorded by monster_descriptors.txt and the original frame manifest. The new 1.500 s attack spends another half second on the swing and recovery. Its impact is at key 20, 0.667 s. The MM7 rows used Standing and the Rise of Baa rows used Jog at 0.29 s. Xeen uses stock 322 and 325. Cast and ranged aliases still resolve to Standing.

## Checks on the exported mesh

The table uses filenames below this directory.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a

| Check | Result | Record |
|---|---|---|
| Export | 11,950 of 12,000 triangles, 65 of 110 joints, 4 of 4 influences. 8 clips, 0 UV sets and 0 images. | check.txt, detail.txt, measure.txt |
| Gait | Walking up 3.3%, side 4.3%, pelvis 0.9%, nod 3.2°, tilt 0.0°, lean 4.3°, quick 0.2%, stance 22%. Jog 5.5%, 0.7%, 1.2%, 3.2°, 0.1°, 2.2°, 0.7%, 23%. Distances are percentages of mean head joint height. | sway.txt |
| Candidate stride | Measured 1.220 and 1.730. Feet 1.220 and 1.730. Both trusted, 9 of 9 floor checks passed. Bindings 1.22 and 1.7295. Playback 1.28× and 1.27× on Standard and MAW. | gait.txt |
| Attack timing | Pelvis 234.13°/s at 0.467 s, chest 312.32 at 0.567, upper arm 581.09 at 0.633, club 1012.47 at 0.667. Left foot travels 134 mm forward and 19 mm out, lifts 52.72 mm. | measure.txt, Attack.csv |
| Attack reach | Tip peaks at 13.2584 m/s at impact. 3.68 mm left of centre, 1.126734 m forward, 0.849745 m high. At 0.700 s still moving at 9.5 m/s. Closest forearm or hand to head 13.9 cm, free elbow at least 9.15 cm below shoulder. | energy_attack.txt, measure.txt, detail.txt |
| Body effort | Right hand 5.0 standing head-joint heights/s, pelvis travel 15%, drop 9%, pelvis and chest turn 44° and 78°, lean 27°, step 13% on the trace tool's scale. | energy.txt |
| Arm in torso | 0 of 294 keys flagged beyond 9 cm from the right shoulder, 0.0 cm maximum reported depth. The right elbow stays at least 5 cm outside the shoulder in the chest frame during Attack. | arm_Attack.txt and the seven other arm files |
| Arm spin | Right upper arm 3.1°, forearm 7.9°, hand 8.9° peak axial change per attack frame, hinge turn 23.4°, elbow bend 14.7°–34.9°. Wrist relative to cuff peaks at 37.0° about X on the club side. Fidget peaks at 24.4° about X and 48° about Z on the left. | arm_spin.txt, detail.txt |
| Scan | 8 clips, 0 warnings. Largest upper-arm spin over 0.1 s is 29° on Fidget left, forearm 36° on Attack left. Highest hand speed 7.6 head heights/s in Hit. | scan.txt |
| Cloth | 550 beard and 98 hook vertices. Maximum relative step 115.5 mm and 52.7 mm per 1/30 s in Death. Beard reversals in Hit at 0.267 and 0.500 s (77%, 68%), Death at 0.367 s (77%). Hook reversals in Death at 0.300 and 0.533 s (1%, 46%). No successive reversing frames. | cloth_motion.txt |
| Grip and stroke | Five gripping digits at 2.37, 2.54, 2.76, 3.45 and 0.94 mm sampled surface clearance, palm 0.23 mm. Fidget keys 8–25 at 1.32–2.40 mm. | contact.txt |
| Floor and joins | 0 keys below floor to 0.01 mm. Stationary right foot movement ≤0.0001 mm in Attack and Hit. Left foot movement between samples within 1 mm of the floor ≤0.8297 mm in Attack. Maximum knee pole offsets relative to the foot during Attack 1.9° left and 9.1° right. Jog has 33.1 mm of flight. All endpoint checks passed. | measure.txt, metrics.txt, Attack.csv |
| Fall | At rest the lowest club point is 0.72 mm above the floor, fingers 0.90 mm both sides, vest edging 0.35 mm, hook 0.75 mm and soles 0.00 mm. Closest beard and front fleece vertices 3.56 mm apart. | Death.csv, Dead.csv, detail.txt |
| Mesh intersections | 294 neutral keys, including the grip, plus 240 living keys × four proposed corners. Zero hand, cuff, club, beard or hook collisions in the checked pairs. Grip drift below 0.01 mm. | contact.txt |
| Head turns | Proposed ±22°/10° checked on all six living motions. The collar overlaps the lower face and nape by design. During the attack an ear and sideburn can touch that seam at the downturned extreme. | contact.txt, look.txt |
| Live limits | **Fail** on the new body at ±45°/25°. In 960 corner samples there were 454 beard-to-coat overlaps, 91 hook-to-coat and 142 sleeve-to-moustache. These counts can coincide. | live.txt |
| See-through | 0 holes from 2,628,179 rays, 14 directions and 41 sampled poses across 8 clips, LOD0 body. | see.txt |
| Rows | 9 MM7 and 9 Rise of Baa entries. All 18 resolve the nodes and 8 clips, set impact 0.667 s and preserve the skin names. Combined patch passes git apply --check. No rows applied. | rows.txt, ready/actors_rows.patch |
| Deferred | wax_probe requires painted skin. No skirt for robe_wobble. No UV freeze, paint, LODs, shadows, nine-look review or private game at this stop. No Meshy credits used. | STOP B |

The intersection log also lists the joined upper thighs, collar and sleeve caps. The closed garments seat into one another there. The signed distances use the nearest triangle normal, which can point sideways on these seams. The wrist check compares each right-hand vertex in the club frame. The tests cover the exported keys. They do not model every possible in-game blend.

The victim view looks straight down the forward line from 1.304 m eye height. The blow comes from above. Read the changing height alongside the shaft angle. The red line follows the club tip, blue the right hand, green the left hand and gold marks contact.

| Key | Seconds | Off forward | Side | Elevation | Tip speed m/s |
|---|---:|---:|---:|---:|---:|
| 16 | 0.533 | 93° | 109° | 80° | 3.2 |
| 17 | 0.567 | 98° | 126° | 77° | 3.5 |
| 18 | 0.600 | 88° | 70° | 84° | 6.3 |
| 19 | 0.633 | 59° | 11° | 58° | 11.8 |
| 20 | 0.667 | 27° | 9° | 25° | 13.3 |
| 21 | 0.700 | 7° | 7° | 2° | 9.5 |
| 22 | 0.733 | 14° | 7° | −13° | 6.9 |
| 23 | 0.767 | 21° | 7° | −19° | 3.8 |
| 24 | 0.800 | 24° | 8° | −23° | 2.6 |
| 25 | 0.833 | 25° | 9° | −24° | 1.6 |

## What still looks wrong

The beard roots crease where they turn under the jaw, particularly when he looks down. The live ±45° yaw and ±25° pitch cause severe folds and genuine collisions. Both proposed tables use ±22° and ±10°. Look at the top and bottom rows of the Blender sheet together. In close-up the finger roots and the angular fleece rims still show their facets. The unpainted shirt reads smooth. The camera can see a compressed wedge of fleece by the raised shoulder. The strike starts steep and only comes fully level one key after impact.

## Picture index

The strips use a local backface-culled depth renderer on the exported skin and the attached club. The look sheet uses Blender. The two audition strips depict the earlier audition body and keep the raw motion for comparison. All named final actions have front and side views. The play-size sheets are clay scale checks.

### Five equal-height views, clay, head and hands

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/compare.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/clay.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/head.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/hands.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/play200.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/play96.jpg

### MM9 audition, LoMM audition and the approved and revised walk

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/TryA.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/TryB.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/walk_pair.jpg

### Strike from the victim, shoulder, club tip and wrist paths

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/victim.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/shoulder.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/arc_0.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/arc_2.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/paths.jpg

### Proposed and live head limits

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/corners.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/live_corners.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/look.png

### Front and side strips, with wrist details

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/Standing.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/wrists_Standing.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/Walking.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/wrists_Walking.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/Jog.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/wrists_Jog.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/Attack.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/wrists_Attack.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/Fidget.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/wrists_Fidget.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/Hit.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/wrists_Hit.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/Death.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/wrists_Death.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/Dead.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/wrists_Dead.jpg
