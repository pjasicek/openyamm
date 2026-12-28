# Dark dwarf with crossbow · MM8 632 · STOP A

Historical first round. STOP_A2.md supersedes these results. The review folder and exports are reused.

The lead's native sheets were the modelling guide. The body and rigid crossbow are separate exports.
The reviewed assembly uses the Crossbow socket. The string and bolt move with the DarkDwarf rig.
The rigged study uses flat study colours for the first tier. There are no UVs or painted textures.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/export/mm8_m632.glb

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/export/mm8_m632_crossbow_astra.glb

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/work/m632.blend

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/work/m632_detail.blend

## Shape

Measurements from the front of stand.png at 664 px including horns, compared to Standing at zero in metrics.log.
Rim, lip, knees and belt edges are soft in the sprite, so the first column is approximate.

| Landmark | Native | Export | Export mm |
|---|---:|---:|---:|
| Crown to mouth | 22.0% | 22.66% | 317.3 |
| Shoulder width with plates | 53.0% | 54.21% | 759.3 |
| Belt centre from floor | 44.0% | 44.62% | 624.9 |
| Knee centre from floor | 22.3% | 22.75% | 318.6 |
| Outside soles | 57.0% | 57.78% | 809.3 |

The native wide knees, layered broken hide edges, low comb, narrow nose guard and single rear plait
took precedence over the taller HD figure and its polished metal shoulders. The horn shafts curve back
in profile, the thin tips flare out in front. The beard has three joints and the plait two.
The three future looks keep the same face and hair. The reference sheets show green, blue and red
bracers with white, gold and pale yellow cloth. Preserve the differences in trim and undershirt.
I tried two Legends of Might and Magic dwarves on this body. The first gave Standing, both walks,
Running, Sprint, Hit, Fidget and the two death states a steadier chest and lower free elbow.
I used the crossbow donor for the recoil and solved the lift, catch and wrists against the actual stock.
See [the clip and donor table](README.md#motion-selection) for individual choices and rebuild instructions.

| Part from metrics.log | Triangles |
|---|---:|
| Face and neck | 1614 |
| Helmet, sockets and horns | 1296 |
| Hair, moustache, brows, beard and plait | 2524 |
| Mail, flaps and belt | 1424 |
| Shoulder plates and spikes | 856 |
| Arms, sleeves and bracers | 1392 |
| Palms and fingers | 1216 |
| Legs, boots and cuffs | 1400 |
| Moving string and bolt | 138 |
| **Body total** | **11,860** |
| Separate crossbow | 760 |
| **Assembled** | **12,620** |

The sculpt is separate from LOD0. It has 1,222,336 triangles on the body and 18,880 on the rigid bow
across 177 objects (detail.log). It uses the fitted game mesh as a cage. The relief lives in geometry.
No projection or normal bake has taken place. I used the MPFB hand sheet to guide new topology built
around the two handles. Each hand has one continuous skin from the wrist to all five fingertips.
The grip and knuckle close-ups led to another pass on the thumb pad and the approach to the handle.

## Runtime contract

Read the named regression in game/outdoor/HeadlessOutdoorDiagnostics.cpp. It checks all three summoned actors,
bounds of 166 ± 3 units, the 1.05 s melee event, a shared mm8_m632.glb with material variants 1–3,
DarkDwarf with three reduced meshes, Crossbow and both look pivots, eight clip durations and eight animation
states without changing tick, HP, ID or XY. README.md lists the durations and future row changes.
This rebuild keeps those identifiers, timings and height, including the legacy Walking clip alongside Walk2.
The only users of the old bow are the three Dark Dwarves. Their future private bindings will point at
mm8_m632_crossbow_astra.glb and use the measured strides. No gameplay or manifest edits.
The palette variants, reduced meshes, shadows and private game regression belong to B.
The proposed walk, run and sprint strides are 1.375, 2.565 and 2.740 m.
The current bindings use 1.4009, 2.896 and 3.1509 m. There is no planned change to the test.

## Shot and floor

From the victim the bow settles across the face just below the eyes. Two hands hold while the bow stays level.
The next frame shows the gold limbs rising above the eyes. The bare rail, recoil and release of the front hand
sell a shot even in silence. The release key is intentionally still. The 1.050 s clip event fits the 1.250 s game event. The sprite calls for a held aim and then
recoil, so the blade-speed rule for melee swings would give a misleading event time here.
This monster has physical damage and no missile. No bolt travels into the world.

The stock points straight forward from 0.750 through 1.050 s. The tip is 766.4772 mm forward of the rig origin,
1,130.7621 mm up. Speed is 0 at the trigger. At 1.0667 s the muzzle recoils at 5.2286 m/s, including
−1.9464 m/s forward. Pitch reaches +15.729° at 1.100 s. The string moves from −14.3657 to +207.2767 mm
on the rail. The bolt contracts to 0.0001 scale between the release and the key at 1.0833 s.
Both reset while the right hand lowers the stock from 1.37 to 1.53 s. This is a short visual reset.
There is no hand-loading sequence in the source. See line.csv for all 94 keys.

An inverse kinematics solve follows the two grips. The left arm crosses toward the fore-stock as required
for a right-handed shot. The left elbow stays at least 42.4707 mm below its shoulder. The right elbow stays
at least 183.7518 mm outside its shoulder in the frontal projection. The string, grip caps, stock, bow and
bolt are included in the collision check. Only deliberate finger and palm contact on the two wooden handles
is excluded from the zero-overlap test. The mesh checks use triangle intersections and nearest surface
distances on the exported samples. An additional grip check measures the depth of hand vertices inside each handle's straight sides.
These tests do not guarantee clearance between keys. The full tests are at the baked key rate, the shared arm and cloth summaries at 30 Hz.

## Checks on the exported files

Each evidence filename in the table is relative to the review directory.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/

| Check | Measured result | Evidence in that directory |
|---|---|---|
| GLB and Blender import | 6,254 body vertices, 408 bow vertices. One primitive each. 68 bones, at most 3 positive weights per vertex. Ten clips, zero UV layers. | check.log, metrics.log, blender.log |
| Loop and action seams | 0.0000 mm at every loop, across Death to Dead and at entry to Attack, Hit, Fidget and Death. Gaits close on their own stride phase. | metrics.log |
| Planted feet | Standing, Attack, Hit and Fidget have 0.000 mm drift | metrics.log |
| Lift | Pelvis 54.9°/s at 0.250 s, chest 118.0 at 0.333, right upper arm 169.4 at 0.383, stock 168.9 at 0.583 | metrics.log |
| Shot | 19 level keys from 0.750 to 1.050 s, 0° at release. Muzzle peak 5.2286 m/s at 1.0667 s, stock 638.1°/s. | attack.log, line.csv, metrics.log |
| Shared weapon trace | At 30 Hz, samples 31 and 32 bracket the trigger at 0° then 11° above level, 0° sideways on both. Muzzle speed 0.0 then 2.6 m/s. Head clearance 11.0 then 13.2 cm. | attack.log |
| Both hands | Right grip contact on all 654 keys, left grip on 21 from 0.733 through 1.067 s. Butt to plate 7.77 mm at aim. All eight spikes seated. | contact.log |
| Wrist | Worst sideways bend 24.6° left during Death at 1.100 s. Greatest rotation over two keys 24.8° right in Hit at 0.133 s. Attack peaks 21.0° right, 19.1° left sideways. | metrics.log |
| Mesh contact | 0 unintended overlaps in the tested groups. No penetration frame for weapon, fingers, cuffs or beard. Fidget reaches 1.63 mm between fingers and beard at 0.667 s. | contact.log |
| Look | 502 living keys × 4 corners at ±25° and ±15°, plus 654 neutral keys. No intersection at any corner. Closest forearm or hand vertex to head surface in Attack 98.79 mm right and 107.47 left. Neutral 107.97 and 107.47. | contact.log, look.log, look.png, turn1.jpg, turn2.jpg |
| Fall | 91 keys, low point stays at 0.00 mm to two decimals. Dead rests at 0.0 mm on plait and soles. Horn 0.3 mm, comb 4.3 mm, plate 3.1 mm, grip cap 1.0 mm. | contact.log, floor.jpg |
| Skin wax | Probe ran, 0 images. No skin result until paint. | wax.log |
| Hand topology | One closed shell on each side, 306 vertices and 608 triangles each. 0 crossings on 654 right and 654 left poses. | finger.log, model.py assertions |
| Gait, live roles | Walk2 1.360 / 1.388 m, Running 2.565 / 2.545, Sprint 2.737 / 2.743. Bind at 1.375, 2.565, 2.740 m. All three floors pass. Standard speed factors 0.91–1.31, MAW 1.01–1.44. | gait.log, stride.log |
| Gait, old role | Walking 1.349 / 1.349 m. Speed range 0.91–1.44 with Running and Sprint. All three floors pass. Each pair is measured stride / estimate from feet. | legacy.log |
| Sway, both walks | Head vertical / horizontal 1.8 / 3.6% of mean head height. Pelvis 2.3%, nod 0.6°, tilt 0°, lean 3.2°, fast bounce 0%. | sway.log |
| Sway, run and sprint | Head 2.8 / 4.1%, pelvis 1.9%, nod 1.1°, tilt 0°, lean 2.5°, fast bounce 0%. | sway.log |
| Knees and planted feet | Largest absolute direction difference 3.13° in Standing, 3.13° in Attack, 3.81° in Hit, 3.26° in Fidget. Largest step 0.41° in Attack. | summary.log |
| Arm in torso | 0.0 cm at all 332 shared samples over ten clips. No worst frame. | arm.log, summary.log |
| Attack energy | Pelvis forward and side travel 3%, drop 3%, pelvis / chest turn 14° / 31°, chest lean 5°. Hand peaks L 2.7 at 1.17 s, R 1.8 at 1.38 s in the tool's head-height units per second. | energy.log |
| Rotation | Largest upper arm spin 28° versus swing 59° on left in Attack. Right 8° versus 15°. Peak forearm roll 36° right. Right upper arm largest single step 1.6°. | scan.log, spin.log |
| Cloth motion | Fastest displacement per frame in mm for skirt / front / braid / beard 14.3 / 16.5 / 8.4 / 24.1. Maximum reversing fraction 0% on all four. | cloth.log, summary.log |
| Wobble | Highest 95th / maximum in mm for back 1.4 / 2.4, front 3.4 / 5.6, locks 4.4 / 7.7. | wobble.log, summary.log |
| Intentional contact on wood | Maximum vertex depth L 1.24 mm at 0.7667 s in Attack, R 1.62 mm at 1.0333 s in Death. At release R 1.14 mm and L 1.24 mm. | grip.log |
| See through | 0 holes from 4,772,996 rays on the body across all ten clips, 14 directions. | holes.log |

## Visual review and limitations

I opened the enlarged native sheets and the character, material and attack examples again for this stop.
I reviewed the films and close-ups, including the extreme look poses. I moved the shoulder spikes
into their plates, lowered the flying corners of the apron, cleared the thighs, delayed the death kick
until the back landed, and refitted the two thumbs and left-hand catch.

- The native bolt nearly touches the floor. In the front view the new point ends about 10 cm higher.
  I left clearance because he carries it at a forward angle as he moves.
- The beard has straighter, more symmetrical locks. They bunch under the chin at maximum downward pitch.
  In profile there is daylight between the lower beard and chest. On the back it arches a little above the mail.
- The close views show the seam between the wrist and the hand and some angular finger joints.
  The left palm is 8.9 mm off the floor in Dead. The right is wrapped around the grip, 21.5 mm up.
- The single stroke is brisk. Fidget stays at the regression's 1.25 s. I kept Death at 1.50 s.
  The crossbow uses a braced lift and a level pause in place of a melee wind-up.
- The boot surface is more regular than shaggy fur. The field of scales is also quite even.
  The clay colours show boundaries only. Final skin response, material contrast and the three palettes
  cannot be judged until painting. No Meshy credits used.

No installation, live data edits, game run, automated game regression, UV freeze, paint, LODs or shadows.
Stop for lead review here.

## Early motion auditions

These seven sheets show the two donor sets during fitting. They predate the final hand and shoulder work.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/tryStanding.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/tryWalk2.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/tryRunning.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/tryAttack.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/tryHit.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/tryFidget.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/tryDeath.jpg

## Picture index

Five pairs at 664 px, followed by the shaded turnaround and distance check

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
then Sprint, Attack at release, Hit and Fidget. The columns run from −25° yaw with −15° and +15° pitch
to +25° yaw with −15° and +15° pitch.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/head.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/hands.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/look.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/turn1.jpg

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/review/a/turn2.jpg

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
