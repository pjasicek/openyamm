# mm6_natf · STOP B · 26 December 2026

**I prefer the candidate at first glance.** The eyes meet the viewer, the mouth has volume, the knee-length
cloth moves independently and the leaf shield and ivory blade identify this sprite. The installed model has
stronger leather wear and deeper contact shadows. Its high gaze, coarse dark hair, tunic and skirt pull
it away from the native woman. See game_tiers.png and game_face0.png first.

## Review 4, before the freeze

I compared the corrected export with the enlarged stand, front, side and rear heads and the weapon
and cloth references. I ran the 36 commands and the Blender coverage and look checks before packing.
The clay reports and boards are in review/stop_a. The older 24_first_glance is from A4. File references below otherwise mean review/stop_b.

| Request | Change and check | Clay evidence |
|---|---|---|
| 1. Hair | Lowered the base from 1.42796 to 1.39250 m, 35.46 mm. Rounded the edge inward under the cheeks, gave the nape more volume and shared its motion with neck and upper spine. Kept yaw ±25° and pitch ±12°. | 20_head.png, parts.txt, trim.csv |
| 2. Band | Widened the centre from 23 to 32 mm and dropped the lower front edge 9 mm. The sides meet hair above the temples. | 20_head.png, 18_sculpt_face.png |
| 3. Lips and nose | Added vertical fullness above and below the mouth seam, level corners and a lighter lower lip. Smoothed the nasal wings locally. Projection 3.315 mm on the game mesh, 4.028 on the sculpt. Cheek, jaw and chin widths 135.88 / 114.00 / 44.73 mm, ratios 83.89% and 32.92% against about 84% and 32% on natfsta0. | face.txt, 18_sculpt_face.png, 20_head.png |
| 4. Cap | Extended the underlayer toward the collar under the separated vanes. The dark area now ends on a feather surface. No background dots through the near shoulder. | 05_feathers.png, see_through.txt |
| 5. Knob | Rebuilt the knob with 16 segments and seven rings, radial normals and a continuous overlap with the feather cuff. 09 uses flat preview normals. 25 uses the actual exported normals. | 25_knob.png, grip.txt |

## Paint and rows

Three shared sets cover body, head and the two props. The same images serve all three skins. The red
mask channel controls the band, leather, cords, hanging cloth, thigh panel, ankles and dyed half of the leaf.
The other half stays tawny and the inside stays dark hide. The blade stays ivory. I took the palette IDs from the
descriptor and sprite frame tables and fitted 16-stop ramps to changing pixels in five native stand views.
See scripts/tiers.py, work/colors.log and receipt.txt.

| ID | Descriptor | Palette | Variant | Appearance |
|---:|---|---:|---|---|
| 604 | PeasantF4 A | 795 | natf_a | dusty mauve |
| 605 | PeasantF4 B | 796 | natf_b | olive green |
| 606 | PeasantF4 C | 797 | natf_c | red |

Only these three rows use the old props. The patch changes six paths only. ForearmBlade, LeafShield and
B_R_Hand, the two movement speeds and sprint, scale, events and all clip assignments remain. Each row resolves
Standing, Walk2, Jog, Sprint, Attack, Cast, Hit, Death, Dead and Fidget. The body also retains Walking and Running.
The hold clips for the private game camera exist only in that copy. The patch was checked against the live
table without writing it. The private 6d07.blv regression checks A within 168–186 game units and consistency
within one unit for all three at the old scale. It passed, 1 test and 0 failures (height.log).

I used a project copy of uv_atlas.py with Sparrow. I separated coincident faces of the two rigid props
when the first trial produced small islands. The bake stopped before any gear paint. The final gear layout
has its own hash. I kept the head and body UVs unchanged. The seven source hashes are in work/frozen/manifest.json.
Each group is baked separately, with tangent normals and 12 short occlusion rays from the detailed surface.
The portrait and curls use the existing Codex painting from mm6_natf_codex/references_hd/head_design.png
projected into the frozen head layout. I registered
facial features to the sculpt, excluded the eyeballs, softened the painted nostril edges and added dark brow
arcs, muted eye whites and lip highlights. Each feather has a shaft and broken barbs in its own coordinates.
The cloth has warp and weft, the leaf has scars on hide, the tusk has lengthwise grain and a darker root.
The collar uses metallicFactor 1 with metal restricted to the collar in the blue channel. The green channel
controls roughness. The bone, cords, hair and skin remain dielectric.

| Atlas | Base pixels per side | Triangles | Use | Density p10 / p50 / p90 | Spread | Islands | Fragments | Stretch p90 | Zero area |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| Head | 2048 | 2,994 | 74.7% | 668 / 741 / 1171 | 1.75 | 21 | 0% | 1.11 | 0 |
| Body | 2048 | 9,004 | 71.8% | 1129 / 1199 / 1271 | 1.13 | 301 | 0.4% | 1.30 | 0 |
| Gear | 1024 | 3,198 | 78.6% | 923 / 936 / 947 | 1.03 | 81 | 0% | 1.03 | 0 |

See uv.json and quality.txt. The face receives a deliberate density increase. The final probe sees
each prop's portion of the shared gear separately (3.4% blade and 75.3% shield). Normal, ORM and mask
are 1024 on the close sets. The far meshes have independent atlases for transfer. Their fragmentation
is much higher, reaching 28.3% on body LOD1 and 33.9% on blade LOD3. The thin blade reaches 2.35 stretch at LOD1.
I used these only at distance. See texture_quality.json for every material.

## Final checks

| Check | Result | Record |
|---|---|---|
| Gate execution | 36 / 36 returned 0 including both arms for each clip. See warnings below. Blender checks are separate. | gates.txt |
| GLB and identity | No FAIL. 76 joints, 4 influences maximum. All oriented near triangles, positions and weights verified against clay. The inverse binds, nodes, 12 clips and all channel samples match. 3 variants on all 4 body and shield colour levels. | check_glb.txt, receipt.txt |
| Skin | Median RGB 112/63/36 body, 113/64/37 head. Probe body / head luma 91 / 77, SD 33.4 / 9.4, p5–95 62–171 / 65–95, fine detail 7.12 / 1.91. Normal deviation 15.7 / 17.1 and roughness means 194 / 184. No wax sheen in the close views. | ../../work/paint_Body.log, ../../work/paint_Head.log, wax.txt |
| Live gait and floor | Passed all 3 tiers. Mesh / feet / binding in m for Walk2 1.846 / 1.842 / 1.800, Jog 3.075 / 3.021 / 2.850, Sprint 4.174 / 3.970 / 4.110 | stride.txt |
| Standard and MAW | Standard wander and chase ×0.94, 1.07, 1.20. MAW wander ×0.88, 0.91, 0.94 and chase ×1.04, 1.07, 1.11 | stride.txt |
| Legacy gaits | Passed with the two legacy names substituted for walk and run. Walking 1.846 / 1.843 / 1.800 m and Running 3.067 / 3.031 / 2.850 m. Substituted C chase reaches ×1.46, so keep Jog in the live rows | stride_alias.txt |
| Sway | All five passed. Up / side / nod / tilt for Walk2 and Walking 3.0 / 1.2 / 0.3 / 0.2, Jog and Running 3.8 / 2.3 / 0.6 / 0, Sprint 2.6 / 3.4 / 1 / 0.1 | sway.txt |
| Attack sequencing | Peak world angular speeds in °/s. Pelvis 347.628 f11, chest 488.174 f13, right upper arm 856.640 f14, blade 1019.153 f15 | timing.txt, energy_Attack.txt |
| Direction and follow-through | 39.31° off forward at f14, 5.79° f15, 10.47° f16, 21.25° f17, 21.07° f18. Tip height 1.1179 m f15, 0.5008 m f18. Angle and tip travel per key in the right arm trace | energy_Attack.txt, arm_R_Attack.txt, timing.txt |
| Exact 0.543 s hit | Tip (0.0022, 1.2784, 0.7845) m, 13.52° off forward and moving at 7.928 m/s. Leading bevel 6.16° from velocity. Local joint interpolation with a ±3 ms difference for speed | timing.txt |
| Whole-body energy | Installed → candidate attack. Pelvis travel 11 → 18%, drop 4 → 28%, hip turn 16 → 55°, chest turn 40 → 86°, foot travel 0 → 39%. Hand speed 11.8 → 6.1 per second. The unit for percentages and hand speed is the starting height of the head joint. Cast travel 0 → 7%, turn 0 → 15°, hand speed 3.1 → 3.7 | energy.txt, energy_Cast.txt |
| Arm scan | 12 clips. Right attack maximum 32° upper-arm roll per 0.1 s at 0.30 s in the lift. The left upper arm rolls 30° in recovery at 0.87 s. The cast's right forearm reaches 55° at 0.30 s as the palm turns. At Attack f14–16 the right upper arm spins +0.4°, −2.8°, −1.0° against swings of 28.6°, 14.4°, 14.1° | scan.txt, arm_spin.txt |
| Action seams | Largest vertex change 0.000 mm at stand/action boundaries, all gait loops and Death into Dead. Gaits loop in stride | timing.txt |

The requested attack retains its 0.543 s marker and 0.933333 s clip. Native playback scales its wind-up
to 0.375 s (×1.448). This exceeds the guide's ×1.3 preference. The blade exceeds 1,000°/s for one interval.
The maximum deviation from the approved tip path was 0.00406 mm (revision.txt).

## Surface contacts and head turns

I compared the reloaded GLBs on 460 keyed poses, including the 0.8 s aliases. The tests cast triangle edges
against the other surface in both directions. The reported distances are the smaller of the two vertex-to-face
minima, so they can be slightly larger than the distance between two edges. Props are on the animated sockets.

| Check | Result | Record |
|---|---|---|
| Shield and blade | No shield face, hide or rib intersections with the tested body and limbs. Minimum 6.24 mm at Attack f23. Blade, knob and ring minimum 16.90 mm, excluding the mounting arm except its hand. Minimum prop-to-prop 427.84 mm. Leaf fixtures clear the core and opposite arm by 60.44 mm | contact.csv |
| Arms | No edge crossings with the core. Right / left minimum for hands including fingers 38.73 / 138.47 mm, forearms 10.73 / 55.04 mm, upper arm skin beyond 9 cm from the joint 4.27 / 1.44 mm | contact.csv, contact.txt |
| Hip and cloth | No crossings. The left panel and edging came within 0.2884 mm of the hip feathers at Sprint f14, including 65 samples across f13–15. Front cloth to skin, cords, left panel and edging 2.91 mm at Attack f21 | contact.csv, ../stop_a/roots.txt |
| Feather roots | Of 44 vanes, 35 stay within 3.86 mm of the centreline of the lowest cord at all keys. Nine follow the V on the front, with a maximum separation of 65.06 mm at Hit. In Attack the largest increase in distance from bind is 1.59 mm | ../stop_a/roots.txt |
| Attack | Right hand and forearm to head 137.68 mm minimum at f9. Left 177.84 mm at f20. Left elbow at least 102.41 mm below shoulder. Outward margin in moving shoulder frame R 85.79 mm f17, L 33.15 mm f10. In Cast the margins are 73.52 and 105.79 mm | contact.csv, timing.txt |
| Knees and feet | Standing, Fidget, Hit, Cast and Attack. Knee to foot yaw difference 0° using the transverse foot axis. Direct projection of ankle-to-toe shortens under the raised heel and measures −31.848° on L at Attack f19. R foot at most 175.107 mm high, L sole 0.703–33.992 mm above ground in Attack | ../stop_a/pose.txt, contact.csv |
| Attack support | Right plant f14–22 at 0.702–0.703 mm. Left f22–27 at 0.768 mm and f28 at 0.703 mm. Both soles within 1 mm at f22. Lowest foot −1.4709 to +0.7680 mm across 33 samples at 240 Hz in f21–25 | revision.txt |
| Left hand and grip | Zero crossings at 460 keys. Closest of 56,100 grip samples to the hand 0.2962 mm, closest of 260,371 hand samples to the grip 0.2765 mm. The signed distance test flagged 82 points, none inside by three-ray parity. Maximum hand drift relative to grip 0.12800 mm | grip.txt, contact.csv |
| Shield fixtures | Tab pairs 0/1, 2/3 and 4/5 intersect the inner hide with 44/42, 44/44 and 44/44 edge hits. Strap ends meet the tabs 36 times each. The two hooks meet theirs 74 and 64 times. Straps clear the outer halves by 5.957 mm, hooks by 2.735 mm | grip.txt |
| Blade attachment | 123 pommel, 202 blade and 549 ring edge hits with the cuff at Standing f12. The intended overlap along 360 rays from the centre of the ring is 3.011342–5.059935 mm | grip.txt |
| Forearm volume | Passed 6,440 sections at 460 keys. Minimum L 89.23% of bind width in Jog and Running f9, R 90.68% in Cast f7. Elbow minima L 94.10% and R 99.53%. In Death, all sections stayed at or above 89.29% L, 94.18% R. Attack minima L 89.27%, R 93.66% | widths.txt |
| Wrist | 0° deflection from the forearm on both sides. The 86° column in the arm trace measures the offset of the rest axes. Largest world rotation per frame R 33.972° in Attack, L 24.852° in Death | timing.txt, arm_spin.txt |
| Head limits | 1,556 poses across 10 living clips, four combinations of ±25° yaw and ±12° pitch. No crossings. Closest measured head clearance to gear 12.755 mm at −25° / +12° in Attack, to the tested arm surfaces 123.586 mm at +25° / +12° in Attack. Also reimported in Blender and rendered four corner views | corners.csv, ../../work/look.log |
| Collar and shoulder | 0 crossings over 6,224 surface tests. Minimum chin clearance to necklace and collar 7.698 mm, hair 21.408 mm. Chin to cap 48.628 mm, hair to cap 8.276 mm | trim.csv |
| Fall | At least one sole within 1.344 mm of floor throughout. End heights in mm for both soles, blade and shield 1.344, hair 1.431, lowest hip vane 1.140. The arms rest on the mounted props, hands at R 72.988 and L 70.578 mm. Cloth to shield 9.074 mm at rest on the ground. No floor crossings | contact.csv, timing.txt, revision.txt |


### Diagnostic warnings

arm_in_body uses the planes of nearby triangle centres. Its heading says 6 cm, its selection starts at 9 cm.
On repeating that test at all keys I found 316 flags in proximity.csv, 229 against Plate.Back, 80 Rim
and 7 Skin. The worst depth was 100.584 mm at Walk2 f10 L, with an actual distance of 116.383 mm.
The closest flagged point was 41.244 mm from a surface at Death f3 L. The two-way surface tests above
found no corresponding crossing. The original 30 Hz sampling differs slightly from the gait keys.

| Clip | L max count / depth cm | R max count / depth cm | Panel max mm per 1/30 s | Max reversing % | Wobble p95 / max mm |
|---|---:|---:|---:|---:|---:|
| Standing | 1 / 0.7 | 1 / 0.7 | 0.3 | 0 | 0.0 / 0.1 |
| Walk2 | 1 / 10.1 | 1 / 0.8 | 83 | 27 | 15.7 / 31.3 |
| Jog | 1 / 8.2 | 0 / 0 | 75.9 | 15 | 14.9 / 24.6 |
| Sprint | 0 / 0 | 2 / 9.6 | 105.6 | 98 | 28.3 / 39.9 |
| Walking | 1 / 10 | 1 / 0.8 | 83 | 27 | 16.8 / 30.5 |
| Running | 0 / 0 | 1 / 0.6 | 75.9 | 15 | 14.5 / 26.4 |
| Attack | 4 / 9.3 | 2 / 0.9 | 88.8 | 56 | 21.3 / 41.8 |
| Hit | 1 / 0.5 | 1 / 0.7 | 18.8 | 14 | 4.1 / 8.3 |
| Death | 17 / 9.8 | 1 / 2.2 | 76.5 | 18 | 9.7 / 24.1 |
| Dead | 0 / 0 | 0 / 0 | 0 | 0 | 0.0 / 0.0 |
| Cast | 1 / 0.7 | 2 / 8 | 20.1 | 0 | 1.9 / 7.9 |
| Fidget | 1 / 0.5 | 1 / 0.9 | 6.3 | 0 | 0.3 / 0.8 |

See arm_L_*.txt, arm_R_*.txt, cloth_motion.txt (376 panel vertices), scan.txt, robe_wobble.txt and
film_*.png. Sprint has the fastest reversal. The cloth changes direction with the moving thigh, and
the hanging panel remains between the legs. The lunge and fall also have short reversals. These are
diagnostics and the biggest residual motion risk in the strips. All five gait cycles met the 5–15 mm
cloth contact check at every key.

## Far levels and shadows

This is a new body and outfit. I used the batch 5 limits and kept the accepted near mesh. The installed
model is a visual reference. The per-level differences below compare each candidate level to its own
immediate predecessor. The counts come from switch.txt and check_glb.txt. File sizes include the images.

| Mesh | Installed triangles in file order | Candidate triangles | Installed bytes | Candidate bytes |
|---|---|---|---:|---:|
| Body | 8,613 / 4,287 / 2,137 / 1,068 | 11,998 / 4,000 / 1,600 / 900 | 15,625,440 | 28,149,220 |
| Body shadows | 8,613 / 4,287 / 2,137 / 1,068 | 1,200 / 1,000 / 600 / 350 | | |
| Blade | 898 / 378 / 144 | 896 / 448 / 224 / 106 | 1,581,180 | 4,216,504 |
| Blade shadows | No separate set | 210 / 160 / 100 / 66 | | |
| Shield | 1,272 / 642 / 156 | 2,302 / 1,150 / 560 / 268 | 3,271,840 | 5,972,792 |
| Shield shadows | No separate set | 338 / 254 / 150 / 80 | | |
| Candidate assembled | | 15,196 / 5,598 / 2,384 / 1,274 | | |
| Candidate assembled shadows | | 1,748 / 1,414 / 850 / 496 | | |

I used separate part budgets and retained the source weights for each surviving vertex. I matched the
cloth samples on its two faces after seeing folds invert on independent reductions. I rebuilt the
two sides of the leaf as a 14 mm closed shell at each lower level. The LOD2 straps keep 136 triangles
to avoid collapse. Far UVs are separate. See far.py, far_uv.py and lods.py. Base maps on levels 1–3 are
2048 / 1024 / 512 for the body, 512 / 256 / 128 for the blade and 1024 / 512 / 256 for the shield.
The shadows use geometry alone. far_check.py passed for all three files, seven reduced meshes each.

I chose the upper body budgets. At 4,000 the belt and collar already change and the gaps between fingers
shrink. At 1,600 the hip tips and shoulder lose depth as the feather paint moves to the backing. At 900
the head, hands and ankles are angular and the blade tip can be narrower than a pixel. I did not try
3,400 / 1,350 / 700 or cut more from the accepted LOD0. See switch_1 through switch_3 and far_1
through far_3. The first pair on shade_0 compares the close silhouette with its first shadow.
The other shade boards compare consecutive shadows. The enlarged shadow head and hands simplify most.

The small images use the nominal switch frames in pixels or shadow texels at the same projection on both
sides. The assembled figure and isolated props share the same scale. The table gives silhouette intersection
over union in percent, then mean and p99 absolute channel difference inside the common silhouette, on
a 0–255 scale. Shadow values describe the grey preview of the caster. See switch.txt and difference.py.

| Switch | Frame | Assembled | Blade | Shield |
|---|---:|---|---|---|
| Colour 0→1 | 500 | 97.43 / 9.46 / 93 | 95.66 / 7.16 / 64 | 99.66 / 2.53 / 13 |
| Colour 1→2 | 200 | 95.58 / 8.38 / 89 | 95.61 / 2.92 / 34 | 98.53 / 1.79 / 20 |
| Colour 2→3 | 80 | 96.34 / 5.07 / 44.38 | 95.45 / 2.67 / 21 | 98.50 / 1.67 / 14 |
| Shadow 0→1 | 256 | 98.44 / 2.16 / 67 | 98.25 / 1.33 / 34.45 | 99.17 / 0.94 / 28 |
| Shadow 1→2 | 192 | 95.54 / 6.52 / 123 | 96.89 / 2.68 / 43.29 | 98.21 / 2.09 / 48 |
| Shadow 2→3 | 64 | 95.93 / 6.29 / 80.75 | 94.84 / 1.85 / 27.6 | 95.80 / 5.20 / 77.96 |

### Coverage

The Blender scan is in see_through.txt. The denser scan in holes_0.txt through holes_3.txt uses all 460
keyed poses of the body at each level, 14 directions and a 6 mm grid. It flags a back face ahead of a
front face by over 25 mm and separately counts missing front faces. The flags below require attention
even when another part of the body is visible behind them.

| Level | Blender flags / rays | All keys flags / samples | Background | Where I looked |
|---|---:|---:|---:|---|
| 0 | 0 / 4,310,870 | 2 / 79,467,005 | 0 | Hip at Death f17 |
| 1 | 0 / 4,305,048 | 415 / 77,720,827 | 0 | Front of hip and cloth, Walk2 and Walking f23 |
| 2 | 3 / 4,253,474 | 338 / 73,885,273 | 0 | Left forearm and elbow in Attack, Jog and Running |
| 3 | 14 / 4,228,415 | 785 / 72,397,541 | 0 | Upper arms, elbow bends, pelvis and left hand |

I saw no daylight through the cap, torso or cloth at play size. A dark patch remains at the cap's inner end.
The last paint change was confined to head and body images. The body accessors on all eight meshes, nodes,
skin, animation and material bindings have the same digest before and after that transfer in input.txt and
output.txt. This keeps the earlier physical tests and full four-level scan applicable. I reran the standard
checks, including Blender, the private regression, game views and texture checks after the paint change.

## In the game

I inspected the 44 raw game captures, texture maps and all 47 STOP B boards at full size. game_tiers compares 604–606 with the
installed woman and natfsta0 using 540 px from crown to sole. game_face0, game_face1 and game_face2 put
the installed and new 605 at 700 px crown to chin. These are Lanczos enlargements of game crops measuring
309–406 px. The sprite uses nearest neighbour. The three head_* sheets also show the back. The turn_*,
hands, finish, look, film_*, trajectory, victim, switch_*, shade_* and far_* sheets use the exported GLBs
and studio lighting. look_check is the independent Blender reimport.

game_family shows 604 and the installed man 617 together. game_materials compares 605 and 617 from
the same position and adds the mm7_m406 material reference from its own scene. I used the same skin
medians, broad pale quills and brown hide, with a darker inner face and worn dyed outside. His shoulder
feathers have stronger dark breaks and his shield lining is nearly black. Her feather shadows are softer
and her shield lining warmer. In daylight the forehead just beneath the band measures RGB 130/91/70
against the requested approximate 138/96/74. The lit cheek is 134/90/69 and his exposed forehead 145/103/82.
These are different surface angles and distances. See skin.txt for sample rectangles. Dull gold remains
visible from the side, in the dark at 05:12 and in torchlight. See game_gold and game_dark.

The HUD-free game boards use a private copy, VSync on, model shadow quality 3. Daylight is oute3.odm,
torchlight is 6t5.blv. game_day and game_dark hold the nearest exported keys on 606 for the raised arm,
cut, cast, recoil, Walk2 and Sprint from the player camera. Their _fall boards show Death at 0.5 and 0.8 s
and the final Dead pose. Forcing the nearest key puts the cut at 0.533 s and the cast at 0.433 s. The exact
hit was tested separately above. The private pose clips are absent from ready. game_lod2 and game_lod3
force each level on all three tiers at range and close up, installed above, candidate below.

### Remaining concerns

* The new eyes still open wider than the bitmap's. The bob is more regular than the sprite, with a dark
  groove near one temple and a slightly high edge at the nape. There is a faint colour step low on the neck.
  The headband and leather have less wear than the installed woman's. The new mauve is paler than 795,
  the green a little lighter and the red more coral than 797. Her front shield is much more edge-on than
  the sprite. Its broad side is easiest to see during Hit.
* The first distance change visibly simplifies the fringe and belt shading. When forced close the far
  levels show uneven hip feather edges and merged fingers. LOD3 picks up an extra sliver of gold at the
  throat. These changes and the depth warnings are the main risks at range.
* Sprint reverses the cloth sharply, the attack recovery is fast and there is a small between-key sole
  dip. Mesh contacts and head limits are measured on the near model. Coverage and visual checks extend
  to the reduced models. The stills do not test continuous in-game blending, AI combat, the Swarm particles
  or live switching hysteresis. I kept the original release socket and events.
* All batch 5 gate families ran. Meshy spend was 0 credits. No installation, build, staging or commit.

## Delivery and SHA-256

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/ready/mm6_natf.glb
e08e932f6e9c09977666d08a46c352f1fd8f1b33828bdd23fb2706b81455de96

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/ready/mm6_natf_blade_astra.glb
53d48c233b497345dc17c6ab84a7e4abea64b58a6af0013d629cabe244bfec3b

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/ready/mm6_natf_shield_astra.glb
c526ca2769cfc6f301d2154419ef43ed1ca310bf26d08ecadc5db9d81e193a3f

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/ready/actors_rows.patch
62cfecebc03947b0981176dcc06349c8da6bee44c4ade9df66df057a38d94095

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/ready/sha256.txt

## Full-size pictures

### Corrected clay before UVs

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_a/01_sprite.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_a/05_feathers.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_a/09_blade.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_a/16_cloth.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_a/18_sculpt_face.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_a/20_head.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_a/25_knob.png

### Painted model and game

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/far_1.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/far_2.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/far_3.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/film_Attack.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/film_Cast.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/film_Dead.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/film_Death.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/film_Fidget.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/film_Hit.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/film_Jog.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/film_Running.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/film_Sprint.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/film_Standing.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/film_Walk2.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/film_Walking.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/finish.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/game_dark.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/game_dark_fall.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/game_day.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/game_day_fall.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/game_face0.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/game_face1.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/game_face2.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/game_family.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/game_gold.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/game_lod2.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/game_lod3.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/game_materials.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/game_tiers.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/hands.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/head_604.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/head_605.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/head_606.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/look.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/look_check.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/shade_0.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/shade_1.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/shade_2.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/shade_3.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/switch_1.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/switch_2.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/switch_3.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/trajectory.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/turn_604.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/turn_605.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/turn_606.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_b/victim.png
