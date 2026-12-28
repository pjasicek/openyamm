# mm6_natf • STOP A4 • 26 December 2026

Historical STOP A4 measurements. The clay sheets and checks in review/stop_a were refreshed for the five accepted corrections before UV lock. See [STOP_B.md](STOP_B.md) for current evidence.

PeasantF4 A, B and C share this clay character. The two rigid props follow their sockets in the body GLB.
The colours distinguish parts in the olive palette. There are no UVs or textures.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/export/mm6_natf.glb

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/export/mm6_natf_blade_astra.glb

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/export/mm6_natf_shield_astra.glb

| Clay export | SHA-256 |
|---|---|
| Body | `a2b16402e10682b00ad5f9d9da81a9804d6c9d833754bf789f3fe85450676aba` |
| Blade | `8e6aad759c5b900c468c97a123aaadac543919a038f73e3d9a0fd174b21af79a` |
| Shield | `22ec83f6b5f6aaf552374f81eac145ca99999fff22d42a4166a8a02420c8c927` |

## Review 3

**First glance.** I prefer the new face. The installed model has expressive eyebrows,
but its strong brow angle and sideways stare pull my eye away from the face. The smaller
chin, closed mouth and quieter gaze in A4 are closer to the woman in the bitmap.
The clay still needs brows and a more defined upper lid in the paint pass.

1. **Face.** Both meshes have a shared taper from cheek to chin and a common surface
   across the lips. The mouth fades into the cheek without a border. I removed the fine
   strokes near the corners, shortened the nose, widened the wings and opened the eyelids.
   See 20 for the GLB and 18 for the sculpt and their profile overlay.
2. **Hair.** The hair at the sides turns in toward the jaw. The back has a continuous curved hem. There are now
   38 divisions around the head, up from 34. I shortened the sides for clearance in Hit
   and kept the full ±25° yaw and ±12° pitch. The curl treatment is unchanged.
3. **Armour.** One broad opaque shell covers the chest. The only rim follows the outside
   edge and a short vertical seam separates the halves. Both faces are plain. Compare
   the two surfaces in the inset of 01.
4. **Shoulder.** Seven upper vanes roll from the collar over a domed backing.
   The other two rows fall over the upper arm. I kept all 26 vanes and the detailed grain.
   See the first row of 05.
5. **Hips.** The first row is tied under the bottom winding and dips into the V in front.
   The backing has its own raised folds. At the centre back the lower part came in by
   42 mm before scaling, about 40.3 mm in game. The long front points now follow the
   upper pleats over the thigh. I shortened the backing over the left panel so it could
   remain on the pelvis and gave the outer tips on that side thigh weights.
   Check the rear in 05 and the lunge and both runs in 16.
6. **Blade ring.** The smaller ring sits in the lower cuff around its whole circumference.
   I tested the overlap in 360 directions in the plane of the ring. See 09 and grip.txt.

The gait, cut, planted foot, held blade angle, loin cloth, fall and corpse were left as authored.
The ground solver and cloth fit ran again with the new geometry, shifting the final cloth-to-shield gap from 9.021 mm to 9.074 mm. The shield GLB including its
straps, patches and grip is byte-identical to A3. The cast and attack markers are unchanged.

### Measuring the face

The 10× native front in review/lead_native/head.png gives the following spans on the original
pixel grid, counting from zero at the upper left of the first cell. At row 27 the lit cheek
extends from x59 through x83, at row 33 the mouth-level jaw spans x61–81, and at row 39
the chin spans x68–75. Allow about one pixel either way where hair or neck meets skin.

| Source | Cheeks | Jaw | Chin | Jaw / cheeks | Chin / cheeks | Lip projection |
|---|---:|---:|---:|---:|---:|---:|
| natfsta0, palette 796 | 25 px | 21 px | 8 px | 84% | 32% | — |
| GLB | 135.88 mm | 114.00 mm | 44.73 mm | 83.89% | 32.92% | 3.767 mm |
| Detailed | 137.76 mm | 115.10 mm | 43.20 mm | 83.55% | 31.36% | 4.665 mm |

See face.txt. I measured both meshes in the same rest coordinates. The horizontal sections
sample every 0.05 mm across the front of the skin, excluding ears and neck at the back.
The vertical profiles run 0.05 mm off centre in steps of 0.1 mm, with no repositioning for
the overlay. The depth difference averages 0.248 mm and peaks at 1.539 mm under the nose.
Lip projection uses the maximum forward offset from the line joining the nose base to the
front of the chin. In 18 orange is the GLB and blue is the detailed surface.

## Evidence

Unless otherwise stated, measurements and pictures are in

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_a

All 36 commands in gates.txt returned 0 on the final export. The lane wrapper exited with 143 while the last arm reports were still running.
I waited for the reports and ran confirm.sh separately to check all 36 statuses, filenames and timestamps. I checked the diagnostic warnings separately.
The wax check had no texture to evaluate. Blender's two checks ran outside this count.

| Check | Result | Record |
|---|---|---|
| GLB | Natf 11,998 triangles in 31 clay primitives, blade 812 in 3, leaf 2,302 in 9. 76 joints, at most 4 influences. 12 clips | check_glb.txt, parts.txt |
| Front-face coverage | 0 holes in 4,309,855 rays. 14 angles at sampled times across the 12 clips | see_through.txt |
| Live gait and floor | Passed all 3 tiers. Mesh / feet / binding in m for Walk2 1.846 / 1.842 / 1.800, Jog 3.075 / 3.021 / 2.850, Sprint 4.174 / 3.970 / 4.110 | stride.txt |
| Standard and MAW | Standard wander and chase ×0.94, 1.07, 1.20. MAW wander ×0.88, 0.91, 0.94 and chase ×1.04, 1.07, 1.11 | stride.txt |
| Legacy gaits | Passed with the two legacy names substituted for walk and run. Walking 1.846 / 1.843 / 1.800 m and Running 3.066 / 3.031 / 2.850 m. Substituted C chase reaches ×1.46, so keep Jog in the live rows | stride_alias.txt |
| Sway | All five passed. Up / side / nod / tilt for Walk2 and Walking 3.0 / 1.2 / 0.3 / 0.2, Jog and Running 3.8 / 2.3 / 0.6 / 0, Sprint 2.6 / 3.4 / 1 / 0.1 | sway.txt |
| Attack sequencing | Peak world angular speeds in °/s. Pelvis 347.628 f11, chest 488.174 f13, right upper arm 856.640 f14, blade 1019.153 f15 | timing.txt, energy_Attack.txt |
| Direction and follow-through | 39.31° off forward at f14, 5.79° f15, 10.47° f16, 21.25° f17, 21.07° f18. Tip height 1.1179 m f15, 0.5008 m f18. Angle and tip travel per key in the right arm trace | energy_Attack.txt, arm_R_Attack.txt, timing.txt |
| Exact 0.543 s hit | Tip (0.0022, 1.2784, 0.7845) m, 13.52° off forward and moving at 7.928 m/s. Leading bevel 6.16° from velocity. Local joint interpolation with a ±3 ms difference for speed | timing.txt |
| Whole-body energy | Installed → A4 attack. Pelvis travel 11 → 18%, drop 4 → 28%, hip turn 16 → 55°, chest turn 40 → 86°, foot travel 0 → 39%. Hand speed 11.8 → 6.1 per second. The unit for percentages and hand speed is the starting height of the head joint. Cast travel 0 → 7%, turn 0 → 15°, hand speed 3.1 → 3.7 | energy.txt, energy_Cast.txt |
| Arm scan | 12 clips. Right attack maximum 32° upper-arm roll per 0.1 s at 0.30 s in the lift. The left upper arm rolls 30° in recovery at 0.87 s. The cast's right forearm reaches 55° at 0.30 s as the palm turns. At Attack f14–16 the right upper arm spins +0.4°, −2.8°, −1.0° against swings of 28.6°, 14.4°, 14.1° | scan.txt, arm_spin.txt |
| Action seams | Largest vertex change 0.000 mm at stand/action boundaries, all gait loops and Death into Dead. Gaits loop in stride | timing.txt |
| Skin wax | Deferred. The command ran and found 0 images in clay | wax.txt |

The marked attack is deliberately fast. At the sprite's native time the 0.543 s wind-up plays in 0.375 s
(1.448×). That exceeds the guide's 1.3× preference. The blade also peaks above 1,000°/s for one interval.
The 30 Hz trace records the fastest interval ending at f15 (15.7 m/s). Centred ±3 ms samples
during the cut give 15.496 m/s at f14 and 7.928 m/s at the marker. Peak speed comes before the hit.
I retained the requested pace and marker. The private game strip checks Standing only. Live blending remains to be checked at STOP B.

## Physical checks

I compared the reloaded GLBs on 460 keyed poses, including the 0.8 s aliases. The tests cast triangle edges
against the other surface in both directions. The reported distances are the smaller of the two vertex-to-face
minima, so they can be slightly larger than the distance between two edges. Props are on the animated sockets.

| Check | Result | Record |
|---|---|---|
| Shield and blade | No shield face, hide or rib intersections with the tested body and limbs. Minimum 6.24 mm at Attack f23. Blade, knob and ring minimum 16.90 mm, excluding the mounting arm except its hand. Minimum prop-to-prop 428.86 mm. Leaf fixtures clear the core and opposite arm by 60.44 mm | contact.csv |
| Arms | No edge crossings with the core. Right / left minimum for hands including fingers 38.73 / 138.47 mm, forearms 10.73 / 55.04 mm, upper arm skin beyond 9 cm from the joint 4.27 / 1.44 mm | contact.csv, contact.txt |
| Hip and cloth | No crossings. The left panel and edging came within 0.2884 mm of the hip feathers at Sprint f14, including 65 samples across f13–15. Front cloth to skin, cords, left panel and edging 2.91 mm at Attack f21 | contact.csv, roots.txt |
| Feather roots | Of 44 vanes, 35 stay within 3.86 mm of the centreline of the lowest cord at all keys. Nine follow the V on the front, with a maximum separation of 65.06 mm at Hit. In Attack the largest increase in distance from bind is 1.59 mm | roots.txt |
| Attack | Right hand and forearm to head 140.06 mm minimum at f9. Left 187.92 mm at f20. Left elbow at least 102.41 mm below shoulder. Outward margin in moving shoulder frame R 85.79 mm f17, L 33.15 mm f10. In Cast the margins are 73.52 and 105.79 mm | contact.csv, timing.txt |
| Knees and feet | Standing, Fidget, Hit, Cast and Attack. Knee to foot yaw difference 0° using the transverse foot axis. Direct projection of ankle-to-toe shortens under the raised heel and measures −31.848° on L at Attack f19. R foot at most 175.107 mm high, L sole 0.703–33.992 mm above ground in Attack | pose.txt, contact.csv |
| Attack support | Right plant f14–22 at 0.702–0.703 mm. Left f22–27 at 0.768 mm and f28 at 0.703 mm. Both soles within 1 mm at f22. Lowest foot −1.4709 to +0.7680 mm across 33 samples at 240 Hz in f21–25 | revision.txt |
| Left hand and grip | Zero crossings at 460 keys. Closest of 56,100 grip samples to the hand 0.2962 mm, closest of 256,721 hand samples to the grip 0.2765 mm. The signed distance test flagged 49 points, none inside by three-ray parity. Maximum hand drift relative to grip 0.12800 mm | grip.txt, contact.csv |
| Shield fixtures | Tab pairs 0/1, 2/3 and 4/5 intersect the inner hide with 44/42, 44/44 and 44/44 edge hits. Strap ends meet the tabs 36 times each. The two hooks meet theirs 74 and 64 times. Straps clear the outer halves by 5.957 mm, hooks by 2.735 mm | grip.txt |
| Blade attachment | 85 pommel, 191 blade and 512 ring edge hits with the cuff at Standing f12. The intended overlap along 360 rays from the centre of the ring is 3.011342–5.059935 mm | grip.txt |
| Forearm volume | Passed 6,440 sections at 460 keys. Minimum L 89.23% of bind width in Jog and Running f9, R 90.68% in Cast f7. Elbow minima L 94.10% and R 99.53%. In Death, all sections stayed at or above 89.29% L, 94.18% R. Attack minima L 89.27%, R 93.66% | widths.txt |
| Wrist | 0° deflection from the forearm on both sides. The 86° column in the arm trace measures the offset of the rest axes. Largest world rotation per frame R 33.972° in Attack, L 24.852° in Death | timing.txt, arm_spin.txt |
| Head limits | 1,556 poses across 10 living clips, four combinations of ±25° yaw and ±12° pitch. No crossings. Closest measured head clearance to gear 12.755 mm at −25° / +12° in Attack, to the tested arm surfaces 123.789 mm at +25° / +12° in Attack. Also reimported in Blender and rendered four corner views | corners.csv, ../../work/look.log |
| Collar and shoulder | 0 crossings over 6,224 surface tests. Minimum chin clearance to necklace and collar 7.698 mm, hair 4.631 mm. Chin to cap 52.887 mm, hair to cap 11.259 mm | trim.csv |
| Fall | At least one sole within 1.344 mm of floor throughout. End heights in mm for both soles, blade and shield 1.344, hair 1.430, lowest hip vane 1.140. The arms rest on the mounted props, hands at R 71.391 and L 70.578 mm. Cloth to shield 9.074 mm at rest on the ground. No floor crossings | contact.csv, timing.txt, revision.txt |

The arm script reports projections behind planes through nearby triangle centres. Its heading says 6 cm.
The inherited code selects vertices beyond 9 cm. Per side the following are the maximum vertex count and
the maximum indicated depth in centimetres, which may occur in different frames.
The relevant files follow the patterns `arm_L_<clip>.txt` and `arm_R_<clip>.txt`.

| Clip | Left count / cm | Right count / cm |
|---|---:|---:|
| Standing | 1 / 0.7 | 1 / 0.7 |
| Walk2 | 1 / 10.1 | 1 / 0.8 |
| Walking | 1 / 10 | 1 / 0.8 |
| Jog | 1 / 8.2 | 0 / 0 |
| Running | 0 / 0 | 1 / 0.6 |
| Sprint | 0 / 0 | 1 / 9.6 |
| Attack | 3 / 9.3 | 1 / 0.9 |
| Cast | 1 / 0.7 | 1 / 8 |
| Hit | 1 / 0.5 | 1 / 0.7 |
| Fidget | 1 / 0.5 | 1 / 0.9 |
| Death | 14 / 9.8 | 1 / 2.2 |
| Dead | 0 / 0 | 0 / 0 |

I repeated the plane test at all 460 key times. In proximity.csv the 296 flagged points used 221 Plate.Back, 68 Rim, 7 Skin.
The greatest projected depth was 100.584 mm at Walk2 f10 L, where the nearest actual surface was 116.383 mm away.
The closest flagged point was 41.244 mm away at Death f3 L. There was no corresponding surface crossing.
The arm script samples on a 30 Hz grid, which differs slightly from the gait keys. I left its warnings in the reports.

## Hanging panel

At every key I measured the shortest distance between the hanging cloth and skin, lining,
thigh cords or side panel. See drape.csv for the individual sections and the angle
from section 7 to 11 in side view. The hem can be clear of both legs when the thigh pushes the top.
The maximum spacing between neighbouring sections is a check on stretch. The rig fits eleven rigid
sections to a moving curve. It allows some local stretch when a knee passes close to an edge.

| Clip | Contact range in mm | Lower panel from vertical in profile | Longest centre interval in mm |
|---|---:|---:|---:|
| Walk2 | 8.31–12.47 | 2.67–26.86° | 63.54 |
| Walking | 8.31–12.47 | 2.67–26.86° | 63.54 |
| Jog | 5.68–12.16 | 2.63–22.97° | 67.3 |
| Running | 5.68–12.16 | 2.63–22.97° | 67.3 |
| Sprint | 9.51–12.85 | 4.18–28.94° | 70.28 |
| Attack | 2.91–19.89 | 2.48–19.22° | 75.63 |
| Death | 4.48–12.05 | 0.74–56.09° | 83.06 |

The gait check in contact.py requires a 5–15 mm gap on every key. Death and Attack leave that
range. The hem reaches 6.39 mm above the floor in the deepest lunge. The roll at the end of the fall
changes the relevant support to the lower thigh and shield.

The 30 Hz traces below use 441 vertices, including both sides of the cloth and the front vanes
weighted to its upper joints.
The five-sample smoothing residuals are from robe_wobble.txt. Peak steps and largest shares of
points reversing at the same time are from cloth_motion.txt. Ties use the first time.

| Clip | 95th / max residual (mm) | Largest step (mm) at s | Most reversing at s |
|---|---:|---:|---:|
| Standing | 0.0 / 0.1 | 0.3 at 0.067 | 0% |
| Walk2 | 16.3 / 31.3 | 83 at 0.767 | 29% at 0.7 |
| Walking | 17.4 / 30.5 | 83 at 0.733 | 29% at 0.667 |
| Jog | 16.3 / 24.6 | 75.9 at 0.033 | 18% at 0.067 |
| Running | 15.2 / 26.4 | 75.9 at 0.033 | 18% at 0.067 |
| Sprint | 30.4 / 39.9 | 105.6 at 0.233 | 99% at 0.467 |
| Attack | 22.6 / 41.8 | 88.8 at 0.533 | 60% at 0.267 |
| Cast | 2.1 / 7.9 | 20.1 at 0.033 | 0% |
| Hit | 4.3 / 8.3 | 18.8 at 0.033 | 19% at 0.2 |
| Fidget | 0.3 / 0.8 | 6.3 at 0.667 | 0% |
| Death | 9.7 / 24.1 | 76.5 at 1 | 24% at 0.6 |
| Dead | 0.0 / 0.0 | 0 | 0% |

The joint trace in scan.txt finds no frame with an isolated cloth joint move. Several sections reverse
together. In Sprint the seventh joint turns back five times with a maximum step of 118 mm. That
measurement uses the probe 120 mm from the joint in pelvis space. The table uses actual vertices.

## Counts and review method

The body is two triangles below 12,000. See parts.txt for per-part counts. The detailed
body has 2,390,912 triangles, blade 26,816 and shield 279,712 (sculpt.txt). Those are
rest-space sources for the future bake. No normal maps are on the clay.

I inspected all seven pictures at full resolution against the enlarged native bitmaps.
I also checked the four uncropped private game captures, the temporary Blender turn and the
head-limit grid. The reference bar was checked again for this stop. The native clothes override
the tunic and the long wrapped skirt in the old masters.

## Remaining issues and hold

* The headband and eyes are a little lower than the bitmap. The nape finishes higher to
  clear the collar. At 700 px I still see some facets along the eyelids, under the nose,
  at the outside of the shoulder arch and on the long cuff points.
* A small patch of pale backing shows between the vanes on the raised right thigh at
  Attack 19. In Jog 10 and Sprint 13 the points ride high over the bend of the cloth
  at the raised knee. The 30 Hz motion trace still catches a shared reversal in Sprint.
  Contact tests cover keys. The hit and cast marks, the recovery of the feet and the closest pass of the hip and panel
  also have sub-frame checks. Other contacts between keys could escape detection.
* I left the approved blade angle, fast wind-up, small dip between recovery keys and final
  knee bend alone. The private game ran a standing comparison only. The skin
  wax test has no images until paint. No UV freeze, paint, bake, LODs, installation, commit
  or Meshy use. STOP A4 waits for lead E.

## Pictures

Both head sheets pair 700 × 700 px views with matching native crops. In 24 the two
models were captured with the HUD hidden in New Sorpigal in one daylight tour, then
cropped to about 210 px from crown to chin. The comparison uses the installed B row
and the native 796 palette. In the private copy only, the A descriptor loads the olive
clay for comparison. The five standing pairs match crown to sole. The feather and
blade crops hide unrelated parts. The cloth strip omits both weapons.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_a/24_first_glance.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_a/20_head.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_a/18_sculpt_face.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_a/01_sprite.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_a/05_feathers.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_a/16_cloth.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/review/stop_a/09_blade.png
