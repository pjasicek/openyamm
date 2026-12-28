# Dark dwarf with crossbow · MM8 632 · STOP A2

The lead's native sheets were the modelling guide. The body and rigid crossbow are separate exports.
The reviewed assembly uses the Crossbow socket. The string and bolt move with the DarkDwarf rig.
The rigged study uses flat study colours for the first tier. There are no UVs or painted textures.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/export/mm8_m632.glb

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/export/mm8_m632_crossbow_astra.glb

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/work/m632.blend

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/work/m632_detail.blend

## Review 1

1. **Crossbow.** The hands encircle two waists of the same wooden stock. A narrow, flat-ended butt broadens into the middle.
   A paired rail guides the bolt. The thin gold limbs use 23 sections per curve. The right hand stays on the stock behind
   the middle. The left supports it from below, just behind the bow.
2. **Skirt.** The scales form a ring that continues under the belt, opens over the thighs and dips in front.
   The torn white and dark purple hems overlap at the side seams. The moving hem follows the rise and fall of each thigh.
   Two extra fold bones turn the lower edge down as the thigh lifts the middle. I corrected the winding
   and thickness of the lining and matched the triangle diagonals across it.
3. **Mantle.** A continuous hide saddle covers the shoulders and runs up to the hair at the back. The outer edges follow
   the plates as he lifts the arms. The inner collar is dark hide. All eight spikes remain.
4. **Trunk.** Two breast masses and shoulder blades taper into the mantle. The belly rolls forward over the belt.
5. **Hair.** Long white locks cover the nape and gather into a single braid. The ears are covered. The beard has
   a full centre under unequal locks from cheeks and temples. The cheek hair settles against the stock during the hold.
6. **Wrists.** The hand skin extends inside each bracer. The wrist follows the forearm, then the skin blends into the palm.
7. **Muscles.** Changes in the game outline cover the shoulder, upper arm, elbow, forearm, thigh and knee.
   The detailed cage adds muscle divisions and tendons.
8. **Sculpt.** The mail uses 64 scales around the trunk and 14 mm courses, previously 30 and 27 mm. Studs rise from
   the joins. The boots have jagged mail cuffs, dark swept clumps of fur and toes extended by 26 authored mm.
9. **Left hand.** The thumb turns in beside the loosely closed fingers until he reaches for the stock or beard.
10. **Attack.** The right foot steps back and plants. The shoulders turn and lean into the shot. He pauses at eye height,
    fires, rocks back with the muzzle high, leaves the open hand up and lowers the stock one-handed as his foot returns.
    I extended the recovery to keep the weapon and step readable. The release time is unchanged.
11. **Hit.** At the same 0.60 s he recoils to his right, head and chest back. The beard swings out and up.
    The left hand opens and the weapon swings out nearly horizontal.
12. **Fidget.** One 2.50 s stroke. The palm faces the beard, the locks yield under the hand and the head follows down.
13. **Look.** I kept ±25° yaw and ±15° pitch. Both pivots, the new cheek hair, mantle and spikes are in the contact test.

## Shape and rig

Measurements from the front of stand.png at 664 px including horns, compared to Standing at zero in metrics.log.
Rim, lip, knees and belt edges are soft in the sprite, so the first column is approximate.

| Landmark | Native | Export | Export mm |
|---|---:|---:|---:|
| Crown to mouth | 22.0% | 22.66% | 317.3 |
| Shoulder width with plates | 53.0% | 54.21% | 759.3 |
| Belt centre from floor | 44.0% | 44.62% | 624.9 |
| Knee centre from floor | 22.3% | 22.75% | 318.6 |
| Outside soles | 57.0% | 59.58% | 834.5 |


The native crouch, projecting belly, rough hide plates and single plait take precedence over the old HD design.
I discarded the metal cheek flaps and stiff front apron. The old audition sheets are historical.
The clip sources and reasons for each choice are in README.md. Both walks and the run use the steadier
of the two LoMM dwarf trials. I kept its breathing, reaction, fidget and death timing as motion references.
The raise and hand placement are fitted to the wood, with recoil from a LoMM crossbow layer.

| Parts from metrics.log | Triangles |
|---|---:|
| Face, eyes and neck | 1366 |
| Hair, brows, beard and plait | 2716 |
| Horned helmet | 1200 |
| Hide mantle and spikes | 980 |
| Mail, skirt and belt | 1652 |
| Arms, sleeves and bracers | 1024 |
| Hands and wrists | 1360 |
| Legs, boots and cuffs | 1544 |
| Moving string and bolt | 138 |
| **Body** | **11,980** |
| Rigid crossbow | 1072 |
| **Assembly** | **13,052** |

## Binding and event

The regression mm8_dark_dwarf_actor_models_keep_tiers_crossbow_and_native_roles needs new expected durations
of **Attack 1.90 s** and **Fidget 2.50 s** at install, per the lead. README.md has all ten lengths.
The attack event is still at 1.050 s in the clip and 1.250 s in play. Physical damage only for 175–177.
From the victim the rising limbs, bare track and opening hand signal the shot in silence.
The string snaps forward and the quarrel collapses to 0.0001 scale. Both reset on the downstroke at
1.60–1.84 s. There is no travelling missile or hand reload. The same three actors will need the new
private bow attachment. No manifest, engine or regression edits.

## Checks on the exported files

Evidence filenames below refer to this directory.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/

| Gate | Result | Files |
|---|---|---|
| GLBs and reimport | 6,300 body vertices, 556 on bow. One primitive each. 102 joints. At most 4 positive weights per vertex. Ten clips, zero UV layers. | check.log, metrics.log, blender.log |
| Bake source | 167 objects, 1,067,722 vertices. Body 2,105,152 triangles, bow 29,632. | detail.log |
| Seams | Loop deltas, entries from rest to Attack, Hit, Fidget and Death, and Death into Dead are 0.0000 mm. Gaits close at their stride phase. | metrics.log |
| Foot plant | Standing, Hit, Fidget and left foot throughout Attack 0.000 mm drift. The right goes back 185.73 mm and rises 45.15 mm. From 0.45 to 1.41 s its greatest drift is 0.0001 mm. | metrics.log |
| Wind-up | Pelvis peak 59.9°/s at 0.233 s, chest 117.2 at 0.300, right upper arm 186.1 at 0.367, bow 154.2 at 0.583. | metrics.log |
| Shot | 19 level keys 0.750–1.050 s. Muzzle height 1074.3504 mm. At 1.0667 s the muzzle reaches 5.6869 m/s and the stock 521.3°/s. Peak angle from target 44.6464° at 1.1833 s. | line.csv, metrics.log |
| Shared trace | At 30 Hz, samples 31 and 32 bracket the trigger. Elevation 0° then 8°, lateral 0° then −2°, muzzle speed 0.0 then 2.8 m/s. Head clearance 9.1 then 13.0 cm. | attack.log |
| Hands and stock | Contact on all 750 right hand keys and 19 left hand keys from 0.750 through 1.050. Butt to plate 3.55 mm at aim. Stock to cheek hair 2.71 mm in neutral, 1.94–2.79 mm at the corners. All eight spikes seated. | contact.log |
| Wrist | Worst lateral bend 24.6° right in Hit and left in Death. Biggest two-key rotation 20.2° right in Hit at 0.117. Attack lateral bend at most 21.7° right and 24.2° left. Left elbow at least 7.3 mm below shoulder in Attack. | metrics.log, line.csv |
| Mesh contact | 0 unintended crossings in the tested groups. Left hand to beard 0.57 to 4.91 mm over the stroke from 0.8 to 1.78 s. | contact.log |
| Look | 598 living keys × 4 corners at ±25° yaw, ±15° pitch, plus 750 neutral keys. No intersection at any corner. Closest forearm or hand vertex to head surface in Attack 91.18 mm right and 112.88 mm left. | contact.log, look.log, look.png, turn1.jpg, turn2.jpg |
| Fall | 91 keys, low point stays at 0.00 mm to two decimals. In Dead, plait and soles 0.0 mm, horn 0.3, comb 4.3, plate 3.1, right palm 1.1, stock 8.2. | contact.log, floor.jpg |
| See-through | 0 holes from 4,786,424 rays. The animated body was tested at 45 poses over ten clips from 14 directions. | holes.log |
| Skin wax | Ran with 0 embedded images. No reading until paint. | wax.log |
| Hand topology | One closed shell on each side, 342 vertices and 680 triangles each. 0 crossings on 750 right and 750 left poses. | finger.log, model.py assertions |
| Gait, live roles | Measured stride / estimate from feet in m. Walk2 1.360 / 1.405, Running 2.565 / 2.548, Sprint 2.737 / 2.771. Proposed bindings 1.375, 2.565, 2.740 m. All three floors pass. Standard multipliers 0.91–1.31, MAW 1.01–1.44. | gait.log, stride.log |
| Gait, old role | Walking 1.349 / 1.350 m. With Running and Sprint, speed factors 0.91–1.44. Three floors pass. | legacy.log |
| Sway, both walks | Head vertical / horizontal 1.8 / 3.6% of mean head height. Pelvis 2.3%, nod 0.6°, tilt 0°, lean 3.2°, fast bounce 0%. | sway.log |
| Sway, run and sprint | Head 2.8 / 4.1%, pelvis 1.9%, nod 1.1°, tilt 0°, lean 2.5°, fast bounce 0%. | sway.log |
| Knees and planted feet | Largest absolute difference in direction 3.13° in Standing, 3.86° in Attack, 5.05° in Hit, 3.26° in Fidget. Largest step 0.30° in Attack. | summary.log |
| Arm in torso | 0.0 cm at all 380 shared samples across ten clips. | arm.log, summary.log |
| Attack energy | Pelvis forward and side travel 11%, drop 3%, pelvis / chest turn 16° / 37°, chest lean 10°. Hand peaks L 3.8 at 1.18 s, R 2.1 at 1.07 s in head heights per second. | energy.log |
| Rotation | Largest upper arm spin 36° versus swing 55° on left in Attack. Right 9° versus 19°. Peak forearm roll 53° right. Right upper arm largest single step 1.5°. | scan.log, spin.log |
| Intentional contact on wood | Maximum vertex depth L 0.99 mm at 0.7500 s in Attack, R 1.62 mm at 1.8333 s in Attack. At release R 1.00 mm and L 0.99 mm. | grip.log |
| Cloth motion | Fastest displacement per 30 Hz frame in mm for skirt / front / braid / beard 32.3 / 48.4 / 13.1 / 61.6. Maximum reversing fractions 0 / 21 / 0 / 23%. | cloth.log, summary.log |
| Wobble | Highest 95th percentile / maximum in mm for back 6.5 / 12.7, front 6.9 / 19.1, locks 8.7 / 13.8. The front peaks at 0.70 s during Death and the beard at 0.20 s in Hit. No reversals in the gaits or Attack. | wobble.log, summary.log |
| Skirt and lining | 0 self-intersections on each of Apron, Mantle and Scales across 750 keys. | finger.log |

The body and bow tests use the baked GLB keys. The shared arm and cloth tools sample at 30 Hz.
The triangle overlap test covers 28 pairs of groups at neutral and 11 at each look corner.
It exempts fingers and palms on the wood. The separate grip test measures
that contact in the frame of the stock. Head clearance uses the hand, cuff and forearm vertices
against the head including the moustache. The long beard and braid are separate groups.
The hand is meant to meet the long beard during Fidget. The tests cover the keys and listed
pose combinations. They do not prove continuous clearance between keys.

## Visual review

I checked the native views, the quality references, and the final full-size sheets. The first and last
poses of the shot differ most from the side sprites. I kept the loaded point about 13 cm above the
floor in Standing and carried it farther forward to clear the boots. His turn starts early and
the free hand comes off as soon as the bolt disappears. In the native d frame it stays up
under the fore-stock a little longer. The cheek rest is on the hair. In profile the shoulder
plate hides the very end of the butt.

The new lining stays under the scales. In the fast gait the top of the skirt still spreads out
over a nearly horizontal thigh. The point bends down and the trailing side drops. The back is
fuller and the skirt flares more than in the native stand. The front keeps a curl in Dead.
I see a hard bend on the inside of the carrying wrist, especially in the underside close-ups.
I can still see a gap between the relaxed thumb and forefinger. During the stroke the hand
reads flat against the locks from the side. The fingers are rather straight and the gap
measurement is to the nearest point on the hand, not a seal along the whole palm.

The beard bunches under the moustache at full downward turn, particularly in Hit. Its lower
locks look more symmetrical than the sprite and stand clear of the belly in profile. The dark
underside of the hide shows under the nape. The coloured study makes the boots and mail look
plain on the game mesh. The fine geometry is still separate. No skin reading, reduction, private
game run, regression run, install, or paint at this stop.

In the final detail pass I confined the arm and leg creases to the bends, varied the boot tufts,
widened the studs and broke up the wood grain on the stock. In the front view the fur on the toes
still looks combed. The studs are difficult to pick out on the lower rows of the skirt.

## Picture index

Five equal-height pairs at 664 px for each mesh, then the shaded turnaround and distance check

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/sculpt1.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/sculpt2.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/compare1.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/compare2.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/clay.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/distance.png

Sculpt for the bake, in the same five views, with a second three-quarter view and close-ups

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/detail.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/detailHead.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/detailMail.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/detailOpenR.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/detailGripR.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/detailOpenL.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/detailGripL.jpg

Head, open and closed hands, four look corners. Turn sheets follow Standing, Walking, Walk2, Running,
then Sprint, Attack at release, Hit and Fidget. In turn1 and turn2 the columns run from −25° yaw with −15° and +15° pitch
to +25° yaw with −15° and +15° pitch. The shared look.png has the reverse column order.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/head.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/hands.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/look.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/turn1.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/turn2.jpg

The grip and the shot compared to the eight side bitmaps, a through h

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/stock.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/shot1.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/shot2.png

Attack including release and recoil, victim at eye height, five views of the shoulder seat and the paths.
The aiming line follows the stock. Yellow is the muzzle, cyan the right wrist, red the left wrist.
White rims mark release. The victim strip shows game time. Other strip captions show clip time.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/Attack.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/Attack2.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/victim.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/shoulders.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/trajectory.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/paths1.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/paths2.jpg

The skirt from front, side and back with the arms and crossbow hidden, then the beard stroke from three angles

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/skirtWalking.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/skirtWalk2.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/skirtRunning.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/skirtSprint.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/skirtAttack.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/stroke.jpg

Remaining films, with front and side on top and two angles on each hand beneath.
The wrist cameras isolate each working arm so the other hand cannot hide the grip.
Each Extra sheet adds four in-between samples to the eight main ones. The last plate is the landing from four angles.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/Standing.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/StandingExtra.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/Walking.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/WalkingExtra.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/Walk2.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/Walk2Extra.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/Running.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/RunningExtra.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/Sprint.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/SprintExtra.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/Hit.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/HitExtra.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/Fidget.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/FidgetExtra.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/Death.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/DeathExtra.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/Dead.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/DeadExtra.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/floor.jpg
