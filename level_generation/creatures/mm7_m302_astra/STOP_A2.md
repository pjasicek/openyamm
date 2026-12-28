# mm7_m302 · STOP A2 · 26 December 2026

**Astra, round 2.** This is the untextured rig and a separate high mesh for the future bake. The model uses the approved club on Sword. Both sets of rows are proposals. No changes were installed.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/export/mm7_m302.glb

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/export/mm7_m302_high.blend

/home/pjasicek/github/OpenYAMM/assets_source/worlds/mm7/models/mm7_m302_club.glb

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/ready/actors_rows.patch

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/ready/mm7.rows.yml

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/ready/rise_of_baa.rows.yml

## Review 1

1. **Hands.** Both hands start with MPFB. Each is one closed skin with the wrist capped inside the bracer. The thumb and fingers use their own joints. I fitted the grip to the asymmetric, tapered club after reduction. See hands.jpg with the right hand both empty and holding the club. The weapon stays in his right hand in all eight clips.
2. **Detailed mesh.** The 43 named bake groups contain actual raised and recessed geometry in the bind pose. See high.jpg, high_head.jpg and relief.jpg for the ribbed sleeves and elbow bunching, fleece curls, beard and brow strands, waist and boot creases, knee and crotch folds, crow’s feet and forehead lines. The preview colours only distinguish parts. No paint, UV layout or bake.
3. **Mouth.** Removed the exposed lip and mouth geometry. The broad moustache flows from just under the nose into the beard. The closed mouth is entirely covered.
4. **Eyes.** Recessed the sockets. Thinner, flatter brows follow the brow bone. Added creases and a lower lid fold on the high mesh. Eye pivots allow a small downward glance.
5. **Cap.** Domed the crown and raised its front edge to show the forehead. The heavy hook turns back in toward the nape, with the seam and gap visible in profile. The sprite sets the centreline. The original HD master shifts the tail to one side.
6. **Fleece.** The armhole band gets wider and lower over the shoulder and runs into the neck trim. The cuffs have nearly parallel rims, about 103 mm high. The high mesh carries the curls.
7. **Trunk.** The vest draws in at the waist, with more depth over the chest, paired shoulder blades and a hollow along the spine.
8. **Boots and stitches.** Tucked the ankle in, added folds under the cuff and over the instep and lifted the arch over a heel. Seven raised X stitches run down each outer seam to the cuff. The native seams and fitted thighs take precedence over the HD trousers.

9. **Attack.** Kept the MM9 dwarf donor for the broad motion. At 0.400 s his chest has turned away 53°, his pelvis has moved 68 mm to his right and the elbow is flexed 88.7°, 62 mm above and 122 mm behind the right shoulder. The club tip is 768 mm behind the origin. He steps onto the left foot. The blow opens to 45.9° at key 20, crosses centre at chest height, then carries on past the left knee. The tip travels 206 to 313 mm left of centre from 0.800 to 0.867 s and keeps descending through 0.900 s. Compare the earlier direct reach in TryA and the cross-body LoMM audition in TryB.
10. **Fidget and Death.** Fidget now takes 2.500 s. The hand reaches the beard on key 15, rests, strokes down, passes the buckle and returns. Head and eyes track down. Death now takes 1.200 s. He rolls onto his back, legs high, the arms drop wide and the beard and club settle into Dead.
11. **Hit.** The two chains split and the end curls down. The spread goes from 206.8 mm through 249.6 mm at key 5 to 314.7 mm at key 7 and back through 219.3 mm at key 13. The kick and raised arm stay.
12. **Look.** Both row sets use ±30° yaw and ±15° pitch about B_Neck and B_Head. The lower joints of the shell follow the trunk, the upper hair follows the face. The rows still in the game would use ±45°/25°. See the proposed and original corners separately.
13. **Walking.** Retained the approved step phases. The trunk now leans 9.5° forward, up 4.5°. Its yaw spans 39.822° over the step cycle. The paired film uses eighths of the cycle. Both gait tests cover Walking and Jog.

## Motion and timing

| Clip | Keys | Seconds | Source and use |
|---|---:|---:|---|
| Standing | 55 | 1.800 | Approved MM9-derived shoulders and custom breathing |
| Walking | 49 | 1.000 | Second approved gait with new lean and shoulder turn |
| Jog | 35 | 0.700 | Fitted approved cycle with toe roll |
| Attack | 46 | 1.500 | MM9 and keyed load, step, swing and recovery. No donor wrist. |
| Fidget | 76 | 2.500 | MM9-derived gesture with fitted hand, head and eyes |
| Hit | 20 | 0.625 | Keyed from the bitmap, planted right boot |
| Death | 37 | 1.200 | Keyed from the bitmap, fall and settle |
| Dead | 31 | 1.000 | Holds the endpoint of Death |

No spells on MM7 ids 322–330 in monster_data.txt. All nine native melee descriptors reuse eight 125 ms walk frames. The 1.5 s blow is 1.50× the native action time of 1.0 s, allowing another 0.5 s for swing and recovery. The MM7 rows used Standing and the layer used Jog with a 0.29 s hit. Cast and ranged aliases still resolve to Standing. Xeen uses stock 322 and 325.

## Measurements from the export

Record names below refer to this directory.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a

| Check | Result | Record |
|---|---|---|
| GLB | 11,908 body triangles of 12,000, 12 primitives, 67 joints of 110, 4 influences of 4. Separate approved club 1,104 triangles. 8 clips, 0 UV sets, 0 images. | check.txt, detail.txt, measure.txt |
| Proportions | Height 1.285251 m. Crown to jaw 22.72%, shoulder width 41.16%, belt above floor 45.68%, knees R 23.32% and L 25.13%, ankle separation front 16.34%, side 24.74%. Bitmap estimates 20–22%, 40–42%, 47%, 26%, 16–17%, 28%. | measure.txt, compare.jpg |
| Hands | 427 vertices, 850 triangles, one closed component per side. Every edge used twice, Euler characteristic 2. Right hand 0 self-crossings. | shape.txt, round2.txt |
| Sway | Walking up 3.3%, side 3.0%, pelvis 2.4%, nod 3.2°, tilt 0.0°, lean 6.8°, quick 0.2%, stance 22%. Jog 5.5%, 0.7%, 1.2%, 3.2°, 0.1°, 2.2°, 0.7%, 23%. Both OK. The gate uses head joint height and measures its lean separately from trunk pitch. | sway.txt |
| Stride | Walking and Jog measured 1.220 and 1.730. Feet 1.220 and 1.730, both trusted. Rows 1.22 and 1.7295. Playback 1.28× and 1.27× on Standard and MAW. Floor checks 9/9. | gait.txt |
| Attack order | Peak angular speed in °/s. Pelvis 293.33 at key 14, chest 466.03 at 16, upper arm 662.56 at 17, forearm 996.82 at 18, club 1286.50 at 20. Left step 134 mm forward, 19 mm out, 52.72 mm up. | measure.txt, energy_attack.txt |
| Impact | Tip peaks at 16.0574 m/s at 0.667 s. 1.038 mm left of centre, 1.087220 m high and 1.088910 m forward. Shaft pitch 0.4°, yaw −6.4°. Still 12.29 m/s at 0.700 s. Closest forearm or hand to head 11.6 cm, free elbow at least 9.15 cm below shoulder. | round2.txt, energy_attack.txt, measure.txt, detail.txt |
| Body effort | Right hand 5.5 standing head-joint heights/s, pelvis travel 20%, drop 10%, pelvis and chest turn 51° and 96°, chest lean 34°, step 13% in trace units. | energy.txt |
| Arm in torso | 0/349 keys flagged beyond 9 cm from the right shoulder. Maximum reported depth 0.0 cm. | arm_Attack.txt and the seven other arm files |
| Arm spin | Right upper arm 5.5°, forearm 30.6°, hand 34.4° peak axial change per attack frame, hinge turn 37.1° absolute, elbow flex 26.3°–102.4°. Wrist relative to cuff peaks at 44.0° about X on the club side. Fidget peaks at 24.4° about X and 56.8° about Z on the left. | arm_spin.txt, detail.txt |
| Scan | 8 clips, 0 warnings. Largest upper arm spin over 0.1 s is 19° on Hit left. Forearm 78° on Attack right. Highest hand speed 7.6 head-joint heights/s in Hit. | scan.txt |
| Cloth | 709 lock and 96 hook vertices. Peak steps in Hit of 95.4 and 63.1 mm at 0.167 s per 1/30 s sample. Beard reversals at 0.267 and 0.500 s (36% and 49%), hook reversal at 0.267 s (62%). No consecutive reversals. | cloth_motion.txt |
| High mesh | 1,767,808 triangles over 43 bake groups. Geometry only. | high.txt |
| Grip and stroke | Thumb to nearest forefinger vertices 2.424 mm. Closest pad vertices to the surface of the shaft 1.47, 0.87, 1.36, 1.10 and 3.98 mm, palm 1.12 mm. Keys 15–55 in Fidget keep the left hand 1.63–3.31 mm from the beard by nearest vertex sample. | contact.txt, round2.txt |
| Feet | 0 keys below floor to 0.01 mm. Right planted foot moves ≤0.0001 mm in Attack and Hit. Left step ≤0.8297 mm between grounded samples in Attack. Maximum knee pole offsets relative to the foot during Attack 5.2° left and 11.9° right. Jog has 33.1 mm of flight. All endpoint checks passed. | measure.txt, metrics.txt, Attack.csv |
| Fall | At rest club 0.70 mm, fingers 0.90 mm, vest edging 0.35 mm, hook 0.75 mm and soles 0.00 mm above floor. Beard to front fleece 14.77 mm between nearest vertices. | Death.csv, Dead.csv, detail.txt |
| Intersections | Tested 349 keyed poses. Grip drift below 0.01 mm. No crossings between a hand, bracer or club and another tested surface. Worst penetration 0 mm throughout for these parts. | contact.txt |
| Look | 281 living keys × 4 corners at ±30° yaw and ±15° pitch. No hook, upper hair, beard, hand or weapon collisions in the checked pairs. | contact.txt, look.txt |
| Live limits | **Fail** at ±45°/25°. In 1,124 corners 412 hook and 324 upper facial hair overlaps with the coat. Counts can coincide. The rows in ready/ use the tested smaller angles. | live.txt |
| See-through | 0 holes from 2,657,791 rays, 14 directions and 41 sampled poses across 8 clips, LOD0 body. | see.txt |
| Rows | 9 MM7 and 9 Rise of Baa entries. All 18 resolve the nodes and 8 clips, set impact 0.667 s and preserve the skin names. Combined patch passes git apply --check. No rows applied. | rows.txt, ready/actors_rows.patch |
| Deferred | wax_probe requires painted skin. No skirt for robe_wobble. No UV freeze, paint, LODs, shadows, nine-look review or private game at this stop. No Meshy credits used. | STOP B |

The separate closed pieces overlap at the lower jaw and nape, the crotch and the roots of the sleeves. The head-to-coat result includes the jaw and nape sunk into the collar. I checked the long beard, moustache and sideburns, and hook separately at all four corners after recessing the collar up to 15 mm and lowering the front of the shoulder wool up to 13 mm. A signed distance measured from one triangle normal at a joined seam can be misleading. The hand test compares every vertex in the club frame. The tests cover the exported keys. Intermediate animation blends in the game are untested.

### Game mesh by part

Both sides combined in the game GLB, from metrics.txt. Each triangle belongs to a single group. The approved club is separate.

| Group | Triangles | Group | Triangles |
|---|---:|---|---:|
| Face, neck, ears, eyes and nose | 1,972 | Beard, moustache, brows and hair | 1,948 |
| Cap and hook | 704 | Shirt and sleeves | 844 |
| Vest | 464 | Neck, armhole and vest fleece | 1,024 |
| Belt, buckle and studs | 492 | Bracers and rivets | 528 |
| Hands | 1,700 | Trousers and crosses | 1,000 |
| Boots, soles and cuffs | 1,232 | **Total** | **11,908** |

### Attack through contact

Use victim.jpg for keys 6–16 and contact.jpg for keys 18–27. The top row looks down the line at a standing eye height of 1.489 m, the bottom row shows the side. The two wrist films and two front and side films together cover 16 distinct attack keys. The extra shoulder study crops the weapon on purpose. In the path overlays red follows the tip, blue the right hand, green the free hand and gold marks contact.

Here are the angles of the long axis and the speed of the tip from energy_attack.txt, which contains all 46 keys. That tool reports the up coordinate last. The direct GLB measurements in round2.txt use Y up and Z forward and the Sword joint’s longitudinal axis. The axis through the tip differs from the shaft slightly because the club is asymmetrical.

| Key | Seconds | Off forward | Side | Elevation | Tip speed m/s |
|---|---:|---:|---:|---:|---:|
| 6 | 0.200 | 76° | 0° | 76° | 7.5 |
| 7 | 0.233 | 97° | 163° | 82° | 7.7 |
| 8 | 0.267 | 118° | 178° | 62° | 6.8 |
| 9 | 0.300 | 134° | -177° | 46° | 5.2 |
| 10 | 0.333 | 150° | -176° | 30° | 4.5 |
| 11 | 0.367 | 164° | -174° | 14° | 4.1 |
| 12 | 0.400 | 169° | -170° | 5° | 2.2 |
| 13 | 0.433 | 166° | -166° | 1° | 1.7 |
| 14 | 0.467 | 164° | -164° | 1° | 2.7 |
| 15 | 0.500 | 157° | -160° | 11° | 5.6 |
| 16 | 0.533 | 141° | -151° | 27° | 8.2 |
| 17 | 0.567 | 115° | -124° | 41° | 10.7 |
| 18 | 0.600 | 81° | -76° | 50° | 12.6 |
| 19 | 0.633 | 45° | -19° | 41° | 13.5 |
| 20 | 0.667 | 6° | -6° | 0° | 16.1 |
| 21 | 0.700 | 25° | -9° | -23° | 12.3 |
| 22 | 0.733 | 28° | -11° | -26° | 6.3 |
| 23 | 0.767 | 20° | -4° | -20° | 2.7 |
| 24 | 0.800 | 15° | 6° | -14° | 1.8 |
| 25 | 0.833 | 21° | 19° | -9° | 2.5 |
| 26 | 0.867 | 28° | 27° | -8° | 1.8 |
| 27 | 0.900 | 28° | 27° | -9° | 1.7 |

## What still looks wrong

- The club gets onto the forward line late. It is level at the hit, but the shaft still pitches up 41.6° one key earlier. The release turns the forearm 78° over 0.1 s. The club wrist peaks at 44° on the contact key, 4° above the guide. The wrist-to-cuff change between keys peaks at 12.49°. I kept the loaded shoulder and the straight hit. The long wind-up and fast release are the main motion judgment for the lead.
- The palm closes against the grip in all four main views. I closed the light at the thumb web in Walking. In the magnified Jog palm view at about 0.3 s there are still two bright pixels inside that fold. The tips are rounded but angular in close-up. The free fingers hold a spread pose while the hand follows the beard.
- At a downward corner there is a compressed fold where the moustache meets the locks. The locks stay grouped as they fan. The game mesh still shows facets at the outer brows, cap seam and boot cuffs. The brow ridges and some of the trouser creases on the high mesh are quite regular. How much of the relief will read on the final skin is untested.
- The current production head angles fail. Keep the two reduced row sets with this body for any later game test.

## Review pictures

I inspected the complete set at full size. The comparison plate places the five native views beside the game mesh, the detailed mesh and the corrected HD reference. The two play-size strips compare the silhouette at 200 and 96 pixels. Film cells are 320–445 pixels high, one row per view and at most eight frames per row. The trajectories and play-size strips are separate diagrams.

### Shape and play size

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/compare.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/clay.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/high.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/head.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/high_head.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/relief.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/hands.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/play200.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/play96.jpg

### Body and look

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/Standing.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/Walking.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/walk_pair.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/Jog.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/Fidget.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/Hit.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/Death.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/Dead.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/corners.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/live_corners.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/look.png

### Auditions, strike and paths

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/TryA.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/TryB.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/Attack.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/release.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/victim.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/contact.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/shoulder.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/arc_0.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/arc_2.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/paths.jpg

### Wrists

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/wrists_Standing.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/wrists_Walking.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/wrists_Jog.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/wrists_Attack.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/wrists_Attack_release.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/wrists_Fidget.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/wrists_Hit.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/wrists_Death.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/review/stop_a/wrists_Dead.jpg
