# mm8_m440 (MM8 ogre): what Claude fixed in Astra's model

Written while the work goes on, 26 December 2026. Before = `work/before_claude/mm8_m440.glb`. Scripts of this round: `scripts/claude/`.
Order of the build: `body.py` (skin, rig, weights) -> `cloth.py rig` -> `cloth.py sim` -> `gear.py` -> `low.py` + `assemble.py` -> `export.py`.
Pictures: `review/claude/fixes/F<n>_before.jpg` and `F<n>_after.jpg` (same camera, same frame). "Before" is always Astra's model; for faults of my own (F12, F16 to F19) it does not show the fault itself.

### F1. The neck: a hump behind the helmet swallows its rim (the user's first mark)
- Seen: Standing, side and three-quarter from behind      Severity: high
- Cause: the head sits at its old human height, and the trapezius was then RAISED to meet it, three times: `body.py` `p[:,1]+=tr*55*g(y-1374,92)`, the `backbone` ridge up to y 1495, and `anatomy.refit` `hump*(62+13*...)`. The crest ends above the rim of the helmet (y about 1420).
- Fix: `scripts/claude/body.py`. (1) Head and neck joints moved forward and down (`HEAD` z 252, y 1371; `NECK` z 118), so that the head hangs in front of the shoulders as on the sprite. (2) The neck is a tube of its own along an inclined axis (0,1262,66) -> (0,1408,236), joined to the trunk with a thin-plate solve (`fair`). (3) `ceiling()`: a roof curve `CAPZ` over trunk and deltoids (height by depth z, falling to the sides) that nothing may pass.
- Proof: back below the top of the helmet, 20/50/90/130 mm behind it, at equal height: 91/96/102/108 -> 181/183/190/198 mm; the sprite has 152/152/152/161. The hump is gone, but the back now lies about 30 mm LOWER than on the sprite (open, lead's choice: raising it costs helmet clearance). `review/claude/marks.txt`, F1_before, F1_after
- Rule: helmet rim free all round in Standing, head turned 25 degrees and in every clip. Measure on the sprite where the back starts under the rim, move the head joint FIRST, never lift the shoulders to a head that is too high.
- Catch it earlier: STOP A, profile outline of the sprite laid over the model at equal height (`posed.py`, third row).

### F2. The chest stands out like a shelf (the user's second mark)
- Seen: Standing, side      Severity: high
- Cause: breast and paunch were added as separate bumps on an upright torso (`body.py` `32*np.clip(1-pec**2..)`, `+23*g(y-993,68)`; `anatomy.py` `front*(36*g(u-105,77)...`, `+29*g(y-960..)`), each time by eye from the front.
- Fix: `outline()` in `body.py`: three curves by height, FRONT, BACK and WIDTH, measured on the side and front sprite; the skin is moved onto them with one smooth offset per height, and only then the muscle relief (difference of the base mesh to its own blurred copy) is put back.
- Proof: foremost point near the middle line at equal height, y 960/1000/1040: 327/366/366 -> 225/241/242 mm. From y 1080 up the line meets the throat under the chin, not the chest (parts checked), so those values are not compared. Trunk depth against the side sprite: chest +8 %, belly +3 %. `review/claude/marks.txt`, `thickness.txt`, F2_after
- Rule: front line, back line and width of a trunk are curves measured on the sprite; relief is added after them and never changes the outline by more than about 8 mm.
- Catch it earlier: STOP A, the same outline overlay in profile, not only from the front.

### F3. The head is too large and the body looks like a man under it
- Seen: front, beside the sprite      Severity: medium
- Cause: head scaled 1.34 to 1.59 in `body.py` (`hd=...`); helmet 294 mm wide at the rim against about 245 on the sprite.
- Fix: head x .84, z .85, face below the rim x 1.13 in height (long muzzle); helmet newly made to 244 x 304 mm.
- Rule: helmet width and depth from the sprite in millimetres before the face is modelled.
- Catch it earlier: STOP A, width of the helmet over height of the figure, front and side.

### F4. Arms and legs look like tubes, shoulders square
- Seen: three-quarter, wind-up of Attack      Severity: medium
- Cause: every limb of the base mesh was unfolded with constant factors (`upper=...*[1.42,1,1.38]`, `lc*thick`) and then given sine-shaped muscles; the edge between trunk and arm was relaxed until nothing was left.
- Fix: Catmull-Clark subdivision of the CC0 base mesh with its own muscle targets (dorsi, pectoral, V-shape) instead of a linear one; per-bone frames with separate width and depth curves (`seg()`); deltoids under the same roof as the trapezius.
- Rule: keep the anatomy of the base mesh and scale it; do not draw muscles with formulas. Compare limb width with the sprite, limit 10 %.
- Catch it earlier: STOP A, unpainted grey at three-quarter, no gear.

### F5. The vest: cut lines, open edges, no thickness
- Seen: front and shoulder from 1 m      Severity: high
- Cause: `leather.py` cuts the vest into the reduced GAME mesh (points only every 30 to 60 mm), so the outline follows the triangles; seam points are pulled 2.3 mm inwards and the lining lies half a millimetre under the skin.
- Fix: `vest_field()` in `gear.py`: a signed distance to strap centre lines (polylines with a half width) and to a rib band, smoothed five times on the DENSE skin (53,514 points), cut there, lifted 11 mm, the furrows bridged (8 smoothing steps, at least 7.5 mm left), the rim rounded, walls 5 mm deep into the skin. Skin and vest are reduced separately; the weights come from the skin.
- Rule: cut clothing on the dense mesh, reduce afterwards. The wall of the edge ends inside the skin, never on it.
- Catch it earlier: STOP A, shoulder strap from 1 m.

### F6. The belt is a box
- Seen: side, back      Severity: high
- Cause: `sculpt.py` makes the belt as an ellipse from fixed numbers ((223-12f) x (193+8f)), all weights on the pelvis; the body under it was changed later.
- Fix: `belt()` measures the body with rays every 7.5 degrees at each height, bridges hollows, adds 14 mm of leather. Weights: lower edge pelvis, upper edge as the skin under it, thighs left out (`beltw`).
- Rule: everything that lies on the body is measured on the finished body by rays; no fixed ellipse.
- Catch it earlier: STOP A, belt from the side.

### F7. The mail skirt ends in a straight vertical cut at the hip
- Seen: side, Standing and Walking      Severity: high
- Cause: `drape.py` `a=1.44+t*(2*pi-2.88)`: the sheet starts 82.5 degrees from the front, exactly at the hip; its joints were only moved, never turned, and each clip has its own hand corrections.
- Fix: `cloth.py`. Sheet from 37 degrees round the seat, hem curve by angle from the sprite, rag with a short mail flap in front as a second sheet. Both are simulated against the posed skin (position based, 8 steps per frame), then fitted to a net of 38 joints that move AND turn; `repair()` measures the sheet that the game will draw, pushes it out where it comes nearer than 12 mm to the skin and solves again.
- Proof: twelve hip views of the drawn mesh in six clips, no skin through the mail: `review/claude/skirt_views.png`. Distances from the fit itself (dense sheet as the joints move it against the dense skin, NOT the reduced mesh), worst frame, after the last repair (F16): Standing 10.8, Hit 7.6, Fidget 8.4, Death 4.2, Walking 2.5, Running 1.2, Jog 1.2, Sprint 1.3, Attack -1.9 mm (first fit: Standing 1.4, Hit -0.8, Running -13.6, Sprint -29.7). Measured before the seat was sunk by up to 17 mm (F17), which only adds room. F7_after
- Open: the front corner of the sheet lifts off the raised left thigh and shows its edge
- Rule: check the sheet as the joints draw it, not the simulated one; a coarse net cuts corners by up to 35 mm.
- Catch it earlier: STOP A, side view of the raised knee.

### F8. Shin plates float, wraps look like cut paper
- Seen: legs from 1 m, Walking      Severity: medium
- Cause: `plate()` and `fur()` in `sculpt.py` stand on a circle of fixed radius round the bone, although the calf is not round and lies behind the bone.
- Fix: `Limb` in `gear.py` measures the section of the limb (36 rays); wraps are bands with six rows: tucked in above, thick, tufts turned outwards, turned in again below; plates follow the smoothed section.
- Second cause, found on the way: a rigid plate that takes the AVERAGE skin weight of its place gets a share of thigh and foot and swings off the shin. `rigidw()` allows only the named joints (calf; forearm and its twist).
- Rule: a rigid plate has one weight set, from its own bone only. Look at it with the knee bent.
- Catch it earlier: STOP A, legs from 1 m in Walking, not in the rest pose.

### F9. Toe nails hover in front of the toes
- Seen: feet from 1 m      Severity: low
- Cause: fixed coordinates in `sculpt.py`; the toes were changed afterwards.
- Fix: `gear.py` finds tip and slope of each toe on the skin.
- Rule: see F6.
- Catch it earlier: STOP A, feet from 1 m.

### F10. The helmet sinks into the back at the bottom of the blow
- Seen: Attack, frame 63      Severity: medium
- Cause: head and neck stayed upright while the chest bent (`head=.38*cpitch`, `neck=.75*cpitch`).
- Fix: `head=max(.38c, c-24)`, `neck=max(.75c, c-10)`: beyond a limit the head goes down with the chest.
- Proof: helmet inside the shoulders 44 -> 23 mm (`gates.py`), F10_before, F10_after. Not zero.
- Rule: head against chest has a limit in degrees, not a constant share.
- Catch it earlier: contact of the helmet with the shoulders on every frame of every clip.

### F11. In the wind-up he looks away from the victim
- Seen: Attack, player's eye      Severity: high
- Cause: the head took over two thirds of the chest's turn (`cyaw*.67*load`, about 37 degrees). His left forearm also cut the raised knee and thigh (31 mm).
- Fix: share .67 -> .26; the left arm opened in four keys.
- Proof: forearm against knee 31 mm -> no contact; F11_before, F11_after
- Rule: the eyes stay on the victim during the whole wind-up; judge it from the player's place.
- Catch it earlier: strip of the attack from the player's eye.

### F12. The belt stretches at the back when he bends
- Seen: Attack, frame 64, back      Severity: medium. My own first belt.
- Cause: upper edge fully on the spine, lower edge fully on the pelvis.
- Fix: the upper edge keeps half its weight on the pelvis (`k = 1 - .5*smooth(890,990)`).
- Proof: height at the back in the blow, from 131 mm at rest: 215 (+64 %) -> 172 mm (+32 %). Still visible. F12_after
- Rule: measure a belt's height in the deepest bend.
- Catch it earlier: back view of the lowest frame of the attack.

### F13. Hit: the neck stretches and the head is thrown up
- Seen: Hit, side      Severity: medium
- Cause: `neck-=grunt*15` on top of the head's own 19 degrees; made for the old high head.
- Fix: neck 15 -> 3, head 19 -> 17.
- Proof: pictures only, F13_before, F13_after
- Rule: after a head joint is moved, look at every clip that lifts the head.
- Catch it earlier: Hit from the side, at its peak.

### F14. Limbs off the sprite's thickness
- Seen: front and side at equal height      Severity: high (found by the lead's rule)
- Cause: I modelled width by eye and measured last. First measurement: upper arms +20 to +35 %, waist +18, belly depth +13, wrists -27 and -37, lower shins -20 and -27, neck -15 %.
- Fix: width and depth curves in `body.py`; three shin pelts instead of two; greaves lifted less.
- Proof: now 13 of 16 lines within 10 %. Outside: his right upper arm +15, his left wrist -18, right lower shin -11 %. One sprite pixel is 6.4 mm; the wrist line on the sprite probably includes the back of the hand, and the edge of the right shin is lost in black. `thickness.png`, `thickness.txt`
- Rule: 16 lines, front and side, limit 10 %, BEFORE gear is made.
- Catch it earlier: `thick.py` on the naked body.

### F15. Death: the helmet lies in the floor
- Seen: Death and Dead      Severity: high
- Cause: `ground()` looked only at skin and club; the helmet is gear.
- Fix: helmet points added to `ground()` (`worn()`), last neck angle -195.9 -> -181.
- Proof: helmet 33 to 36 mm deep -> Dead 0.0; deepest moment of Death 8.1 mm; the shared floor check fails -> PASSED. F15_after
- Rule: the floor test runs on the exported GLB with everything he wears.
- Catch it earlier: floor gate straight after each export.

### F16. The skirt trembles
- Seen: `motion_trace/scan.py`      Severity: medium. My own first simulation.
- Cause: too little damping, and the repair pushed each frame on its own.
- Fix: damping 2.2 -> 5, smoothing over time sigma 1.4/1.1 -> 2.6/2.4, 17 smaller repair rounds instead of 7.
- Proof: "turns back" counts of all cloth joints: Attack 219 -> 36, Death 210 -> 37, Running 103 -> 6, Jog 151 -> 14, Walking 151 -> 29, Sprint 104 -> 8, Hit 31 -> 0, Fidget 18 -> 0, Standing 9 -> 7 (`scan.txt` of the final export). No picture (a still does not show it).
- Rule: a repair that works per frame is always followed by smoothing over time and a new distance check.
- Catch it earlier: scan.py right after the first simulation.

### F17. Holes: toe nails without a floor, back of the belt
- Seen: `see_through.py`      Severity: low. My own.
- Cause: nails were lofted without an end cap; the skin under the belt was removed too far down.
- Fix: nails closed; skin kept under the belt. Kept skin then came THROUGH the skirt under the belt in every clip, so the seat is sunk by up to 17 mm there.
- Proof: holes 122 -> 59 of 4.7 million rays, nails 71 -> 0, skin through the skirt gone (eight back views). With the skin not sunk it was 29, but with the visible fault. Left: 48 at the back of the belt, 38 of those from steeply below; 9 behind the left calf. No picture.
- Rule: after closing a hole look at the place again; the gate counts holes, not skin that comes through.
- Catch it earlier: see_through before the first pictures.

### F18. Skin comes through forearm wraps and vest strap
- Seen: hand close-up of the lead's viewer sheet (`compare_hand.png`), all clips; right shoulder strap from behind in the wind-up (Attack 30 and 40)      Severity: high. My own.
- Cause: the reduced band has 12 columns and lies only 5 to 7 mm over the skin, so its flat faces cut into the round arm; skin and band are also reduced separately.
- Fix: `skin_part()` in `gear.py` sinks the covered skin by 8 mm under wraps, biceps pelts and shin pelts, fading out over 14 to 20 mm before each edge, and by 9 mm under the vest from 3 to 13 mm inside its edge. No extra triangles; the outline does not change.
- Proof: pictures only: 24 close-ups of both forearms and the left leg in five clips, no skin through the bands; 16 views of the vest in six clips, clean; before, patches in most of 8 views of the right forearm. `compare_hand.png` is the after picture.
- Rule: under every closed band the skin goes at least 8 mm deeper, before the reduction.
- Catch it earlier: close-ups in flat COLOUR per material. A one-colour grey picture hides this fault completely; mine did.

### F19. A pointed flap of skin sticks out of the inner thigh
- Seen: long strides and the raised knee (Running 38, Sprint 12 and 20, Attack 30 and 64), from the side      Severity: high. My own.
- Cause: `assemble.py` gave the reduced skin the weights of the 4 nearest dense points. Where the thighs touch in the bind pose these lie on BOTH legs, so points at y 604 had .51 of one thigh and .49 of the other and stayed halfway between the legs.
- Fix: 24 nearest points, weighted by how far their normal agrees with the point's own normal (`clip(dot)^2 / d^4`); a surface that faces the point gives nothing. The same rule for the normals taken from the dense mesh.
- Proof: longest stretched edge: Running 38 61 -> 226 mm before, 68 -> 128 after; Sprint 12 61 -> 244 before, 79 -> 140 after. `skirt_views.png` is the after picture. Picture: `review/claude/fixes/F19_before.jpg`, `F19_after.jpg`.
- Rule: weight transfer by distance alone is wrong wherever two skin surfaces touch (thighs, fingers, armpits, chin on throat). Compare normals.
- Catch it earlier: list the ten edges that stretch most in the longest stride, straight after the binding.

## Round after STOP A (the lead's nine corrections and the lessons of the first final review)

Pictures: `review/claude/fixes/F<n>_before.jpg` and `F<n>_after.jpg`, all pairs together in `review/claude/before_after_2.png`; before = the model of STOP A.

### F20. The loincloth is a small rag that folds up on the thigh
- Seen: Walking and Running from the front      Severity: high. My own.
- Cause: hem cut to one short length, and the free simulation pushed the cloth sideways off the thigh.
- Fix: `rag_hem` in `gear.py` long at his right third, short at his left, as on the sprite; motion as in F29.
- Proof: F20 pair.
- Rule: compare the length of a hanging cloth with the sprite in the walk frame, not only at rest.
- Catch it earlier: front view of one walk and one run frame before the gear is called done.

### F21. Bare skin under the skirt in every stride
- Seen: Running from the front      Severity: high. My own.
- Cause: no garment under the skirt; the sprite is black there.
- Fix: short dark breeches 6 mm over the skin down to y 628, own material `Breeches`, same weights as the skin.
- Proof: F21 pair.
- Rule: under every short skirt goes a dark layer of its own, never black paint on skin.
- Catch it earlier: low view of the longest stride.

### F22. Vest closed too high, V too narrow
- Seen: Standing from the front      Severity: medium.
- Cause: front straps modelled too near the middle line.
- Fix: straps moved out, neckline lower, his right strap .92 and left 1.12 wide as on the sprite.
- Proof: F22 pair. No number; the outline does not show it.
- Rule: measure the bare part of the chest on the sprite as a share of the shoulder width.
- Catch it earlier: overlay of the front view with material borders.

### F23. Shoulder spikes: two loose cones instead of a pad with spikes
- Seen: Standing, his left shoulder      Severity: medium.
- Cause: spikes were set straight on the vest.
- Fix: leather pad (part `Pad`) and five spikes of uneven length and lean; the inner ones shortened to .62 so that the turned face stays free (3 mm in the worst frame of Attack).
- Proof: F23 pair, `contact.txt` spike-face.
- Rule: spikes need a base that is seen; test them against the turned head in every clip.
- Catch it earlier: contact gate with the spikes as a part of their own.

### F24. Ear without a hollow, tusks too long, horns with visible corners
- Seen: head in profile      Severity: medium.
- Cause: ear lost its rim in the reduction; horns had six sides.
- Fix: ear points get importance .965 in the reduction (not 1.0, see traps), horns 8 sides, tusks shorter and slimmer.
- Proof: F24 pair.
- Rule: small features that make the face go on the protected list before the reduction.
- Catch it earlier: head at one metre straight after the reduction.

### F25. Fingers like planks
- Seen: his left hand from the front      Severity: medium.
- Cause: too few points across, no knuckles.
- Fix: knuckles and rounder sections in `body.py`, digits importance .80, nails as own pieces. The grip did not change.
- Proof: F25 pair. Still angular from very near: the triangles are spent (11,988 of 12,000).
- Rule: spend triangles on the hands before wraps and cords.
- Catch it earlier: hand picture beside a finished model.

### F26. The belt stretches in the blow
- Seen: Attack from the side      Severity: medium. My own.
- Cause: belt weights changed from pelvis to chest within a few centimetres.
- Fix: weights linear over 560 mm of height, small share of the skin below.
- Proof: longest stretch in Attack 43 % -> 10 % (measured alike), Hit 15, Death 13, others at most 6. F26 pair.
- Rule: stiff bands get a slow, even change of weights, never the skin's own.
- Catch it earlier: edge stretch of belt, vest and wraps per clip.

### F27. Right upper arm and left wrist off the sprite's thickness
- Seen: `thickness.txt`      Severity: low.
- Fix: right upper arm .90, wrist bump .64 in `body.py`.
- Proof: within 10 % (read off a grid picture, by eye). F27 pair.
- Rule: as F14.
- Catch it earlier: as F14.

### F28. Helmet sinks into the shoulders at the bottom of the blow
- Seen: Attack .95 to 1.1 s      Severity: medium.
- Cause: the head stayed level while the chest bent down.
- Fix: bend at the nape limited: head at most 15 degrees against the chest, neck 8 (`fit.py`).
- Proof: 23 mm -> 8 mm (`contact.txt`), F28 pair.
- Rule: limit the angle between head and chest, not the head alone.
- Catch it earlier: contact gate with the helmet.

### F29. The skirt passes through the thighs, then flies up like a plate
- Seen: every gait and Attack      Severity: high. My own, twice: first a free simulation, then my first strands.
- Cause: free cloth joints know nothing of the leg; my first repair added up over three rounds and spread to the neighbours.
- Fix: `strands()` in `cloth.py`: each column hangs like a strand, each link turns outwards only as far as the leg needs, falls back at most 300 degrees per second (480 in Attack), two rounds, elevation capped. Simulation only in Death.
- Proof: "turns back" counts Walking 29 -> 1, Jog 14 -> 1, Attack 36 -> 2, Death 37 -> 8; nearest point to the skin, front cloth, 12 mm outside instead of 60 mm inside. F29 pair.
- Rule: a short stiff skirt is solved from the leg outwards; free simulation is for long loose cloth.
- Catch it earlier: distance of the cloth to the skin per frame, printed by the script itself.

### F30. The blow looks at the ground, trunk bent double, club with its nose up
- Seen: Attack .95 to 1.2 s beside sprite frames `ae2` and `af2` (lessons 1 and 3 of the first final review)      Severity: high. Worker and lead had both passed it.
- Cause: we had checked the path of the club and the contact, never the attitude at the hit beside the sprite.
- Fix: `fit.py`: extra chest bend 19 -> 6 degrees and its curve 15/17 -> 4, head turned 7 degrees towards the victim, hips 34 mm higher, club 8 degrees lower in the follow-through. Length and hit moment did not change.
- Proof: face at the hit 11 -> 4 degrees to the side; lowest 44 -> 21 degrees down; club at 1.03 s 2 up -> 6 down; helmet contact stays 8 mm. F30 pair.
- Rule: hold the hit frame beside the sprite's hit frame, same side, before any gate.
- Catch it earlier: a sheet of the eight sprite attack frames beside eight of ours.

### F31. Closed rings and the vest waste the atlas
- Seen: UV layout      Severity: medium. My own first layout.
- Cause: cords, rims, hems and belt unfold to closed rings with nothing inside, the vest to a tree with long arms.
- Fix: `uv.py`: rings cut into 2 or 3 sectors, the vest at sides and shoulders, before the packing.
- Proof: gear atlas 60.0 % -> 70.7 %, 918 -> 977 texels per metre. Picture: `review/claude/fixes/F31_before.jpg`, `F31_after.jpg`.
- Rule: open every ring before packing.
- Catch it earlier: look at the layout picture, not at the number only.

### F32. Half of the studs cannot be seen
- Seen: magenta dots on helmet, vest and plates in the look into the openings (lesson 14).      Severity: high. My own fault from the first round.
- Cause: `loft()` finds the outward side of a piece from its volume. A stud of the near model is one ring and a tip, open below: hardly any volume, so the sign was chance. The normals were made from the wrong side as well, and the winding gate, which compares faces with normals, passed.
- Fix: `gear.py`: a stud is turned by the direction it stands on; faces and normals of the frozen mesh flipped in place (same order, same UVs), the normal map flat there.
- Proof: 25 of 44 studs turned inwards -> 0 (`work/d/stud.py`); magenta share at most 0.17 % in 56 views (`openings.py`, `review/claude/openings.png`). Picture: `review/claude/fixes/F32_before.jpg`, `F32_after.jpg`.
- Rule: give open pieces their outward direction, never guess it from the volume.
- Catch it earlier: draw the inner sides magenta once per model; the winding gate cannot see a face and a normal that are wrong together.

### F33. The blow is a cut, not a swing
- Seen: speed of the hand (lesson 15): 11.4 m/s for the right hand, over 11 reads as a cut.      Severity: medium.
- Cause: the club was held at the top until 0.70 s, so the whole way down had to fit into 0.25 s.
- Fix: `fit.py`, `clips()`: the way down leaves the hold 0.05 s earlier (a bend of the clock between 0.40 and 1.10 s). Length 1.60 s and hit 0.955 s stay.
- Proof: right hand 11.4 -> 9.0 m/s, left 8.3 -> 6.6; slowest moment after the hit 0.61 m/s, never a frozen pose (`speed.py`); contacts unchanged. Picture: `review/claude/fixes/F33_before.jpg`, `F33_after.jpg`.
- Rule: slow a blow by leaving the hold earlier, not by moving the hit.
- Catch it earlier: print the speed of both hands with every attack.

### F34. The leather hem of the skirt is gone in the paint
- Seen: the renders for the painter: a brown line instead of the broad hem of the sprite.      Severity: medium. My own fault.
- Cause: the detailed mesh that is baked had its last row of scales down to the edge; only the near mesh had the broad hem.
- Fix: `gear.py`: scales of the detailed mesh stop above the hem, baked again.
- Proof: hem about 1 cm -> 5 to 8 cm wide. Picture: `review/claude/fixes/F34_before.jpg`, `F34_after.jpg`.
- Rule: compare the material map with the flat colours of the near mesh before the pictures are painted.
- Catch it earlier: one look at the renders of every set beside the sprite.

### F35. Kneecaps on the side and back of the legs, the same scar in every view, warts like nipples
- Seen: painted leg pictures at full size.      Severity: high in the model, caught before it was projected.
- Cause: the painter sees a leg cut out of its body and does not know which way it faces.
- Fix: `CODEX_BRIEF.md`, part DIRECTIONS: where each view looks and what may appear in it only once; the tone tied to one finished picture.
- Proof: kneecaps in 4 of 4 views -> only in front. Picture: `review/claude/fixes/F35_before.jpg`, `F35_after.jpg`.
- Rule: tell the painter the direction of every view and the place of every landmark.
- Catch it earlier: look at all four views side by side before projecting.

### F36. Marks of the head: lower teeth, horn tips, crest studs
- Seen: the sprite's head at 20 to 40 times (lesson 17).      Severity: medium.
- Cause: I had listed the marks from the restored picture. On the bitmap a row of pale lower teeth stands between the tusks, the horns are dark red-brown at the root and pale grey at the tip, the studs of the crest are dull bone, not gold.
- Fix: four worn lower teeth painted into the front picture (`codex_edit.sh`, one place of one picture), horns painted again, crest studs graded towards bone (`tune.json`).
- Proof: mark list 3 of 6 -> 6 of 6 (brows, eyes, tusks were there). Picture: `review/claude/fixes/F36_before.jpg`, `F36_after.jpg`.
- Rule: enlarge the native bitmap, not the restored one, and write the list before modelling.
- Catch it earlier: as said.

### F37. Studs of the helmet crest twice, once modelled and once painted
- Seen: the helmet render for the painter.      Severity: medium. My own fault.
- Cause: the places of the studs were taken by the number of the row along the crest, and the near and the detailed mesh have 15 and 34 rows.
- Fix: `gear.py`, `crest_path()`: both meshes take the places from the same line of 34 rows; the six studs of the frozen mesh moved there.
- Proof: distance between modelled and baked stud up to 45 mm -> under 2 mm. Picture: `review/claude/fixes/F37_before.jpg`, `F37_after.jpg`.
- Rule: places of small parts never depend on the resolution of the mesh.
- Catch it earlier: lay the baked material map over the near mesh before painting.

### F38. Club, vest and cloth 3 to 7 times as light as the sprite in the game
- Seen: game pictures by day with the model and the original sprite at the same place (lesson 8).      Severity: high.
- Cause: the targets of the grade were taken from the brief and from the viewer; the light of the game is brighter, and worn steel with strong sheen turns white under the sky.
- Fix: `tune.json`: targets set from the measured pictures, sheen of the club iron 0.45 -> 0.16 to 0.22.
- Proof: ratio of brightness to the sprite, near picture by day (skin after F45: shoulder 1.24, thigh 1.03): club 6.9 -> 3.6, vest 5.5 -> 3.6, cloth 3.3 -> 2.0, helmet 2.0 -> 1.7, plates 1.4 -> 1.1, thigh 1.4 -> 1.2. The installed model lies above in every one of them by eye. Picture: `review/claude/fixes/F38_before.jpg`, `F38_after.jpg`.
- Rule: judge colour in the game beside the sprite, never in the viewer.
- Catch it earlier: first game picture right after the first merge, before any fine work.

### F39. Hands and feet lighter than the trunk
- Seen: the same game pictures.      Severity: medium. My own fault.
- Cause: the grade set the middle tone before the cavity shading; the trunk under vest and arms has much of it, hands and feet hardly any.
- Fix: `compose.py`: the target is the middle tone after the shading, per part.
- Proof: middle tone hand / trunk 141 / 99 -> 92 / 92 before the last tuning.
- Rule: measure the tone of the finished texture, not of a step in between.
- Catch it earlier: print the final middle tone of every part of one material side by side.

### F40. Dull grey eyes
- Seen: head at one metre in the game.      Severity: medium.
- Cause: painted in the shade of the brow, then graded and shaded like skin.
- Fix: own grade for the eyes: no cavity shading, 1.75 times lighter, more contrast.
- Proof: by eye; the pale eyes of the sprite read at 5 m. Picture: `review/claude/fixes/F40_after.jpg` (no picture of the old state was kept).
- Rule: eyes get their own grade in every model.
- Catch it earlier: headshot in the game, not only in the viewer.

### F41. Smeared end of the club, pale patch on top of the shoulder
- Seen: game pictures at one metre, by day and in the dungeon.      Severity: high at the club, which points at the player.
- Cause: the four views look level; what faces up was seen by none and was filled with the nearest colours.
- Fix: `base.py`: a fifth view from above for trunk, arms and club, painted like the others; `merge.py`: grain of filled places comes from the most even patch (a wart had repeated as a pattern under the chin).
- Proof: club seen at all 0.69 -> 0.73 plus the whole end face, trunk 0.79 -> 0.82. Picture: `review/claude/fixes/F41_before.jpg`, `F41_after.jpg`.
- Rule: ask for every set: which faces does no view see, and will the player see them?
- Catch it earlier: print the area seen by no view before the pictures are painted.

### F42. Dark hole in the skirt at the top of the blow
- Seen: attack film, his right thigh, frames 22 to 26 at 30 fps.      Severity: high. My own fault, made by F33.
- Cause: the new timing of the downswing stood in the export only; the cloth was simulated against the old timing, so body and skirt were up to 330 mm apart at the same frame and the thigh came through.
- Fix: `fit.py`: the time warp stands in `frames()`, which cloth, gates and export all read; cloth simulated again; clearance of the drawn sheet to the skin 12 -> 16 mm (back sheet), 17 -> 20 mm (flap).
- Proof: exported body against source at the same frame up to 329 mm -> 0.0 mm; skin outside the skirt at frame 46: 93 cm2 -> clear (what is left, 26 cm2 at frame 33, is the raised thigh in the front opening); walk 11 -> 2 cm2 (`review/claude/under_cloth.txt`). Picture: `review/claude/fixes/F42_before.jpg`, `F42_after.jpg`.
- Rule: change the timing of a clip in the one function that every step reads, and simulate the cloth again afterwards.
- Catch it earlier: `cmpglb` check: pose the exported GLB and the source at the same time, the difference must be 0; `scripts/claude/under_cloth.py`: rays from the skin into the body must not meet the outer face of the cloth.

### F43. Dark wedge with a hard edge on both kneecaps
- Seen: game picture at one metre.      Severity: medium. My own fault.
- Cause: the cavity bake held the shadow of the greave's tip from the bind pose; when the knee bends the plate moves away and the shadow stays.
- Fix: `bake.py`: greaves, cuffs, their studs and the bone toggles take no part in the cavity bake of the skin; `Skin ao` bakes that map alone. Cavity of the hands 0.55 -> 0.22, because the free hand opens in the blow.
- Proof: by eye in the game: dark wedge -> gone Picture: `review/claude/fixes/F43_before.jpg`, `F43_after.jpg`.
- Rule: a part that moves against the skin next to it casts no baked shadow on it (lesson 12 of the batch).
- Catch it earlier: look at the cavity map alone, laid on the body: every black patch with a sharp edge that is not under a tight cover is wrong.

### F44. Tone step along a straight line on the shoulder
- Seen: game picture at one metre.      Severity: medium. My own fault, made by F39.
- Cause: the grade gave trunk and arms a middle tone of their own, and evened out each towards its own middle; the trunk has much shaded skin under the vest, so its lit skin came out lighter.
- Fix: `compose.py`: all skin of the body is graded as one piece, by the lit skin only (cavity above 0.85); evening-out reads across the joints.
- Proof: `seams.py`: step between arm and trunk up to 0.28 -> 0.07 (natural log), merged paint 0.04. Picture: `review/claude/fixes/F44_before.jpg`, `F44_after.jpg`.
- Rule: parts that meet without a border share one grade.
- Catch it earlier: `scripts/paint/seams.py` after every grade: finished colour against merged paint at the cut edges.

### F45. Head lighter than the body, step under the ear
- Seen: game picture at one metre.      Severity: medium. My own fault.
- Cause: the head has its own texture and had its own target colour; on the border the merged paint agreed (0.01), the finished colour did not (0.46).
- Fix: `compose.py`: the skin of the head takes over the factors of the body skin; one target for both, body a little lighter, face a little darker.
- Proof: step at the 57 cut edges between neck and face, middle value 0.46 -> 0.08 (natural log). Picture: `review/claude/fixes/F45_before.jpg`, `F45_after.jpg`.
- Rule: a second texture for the head is no reason for a second grade.
- Catch it earlier: `scripts/paint/seams.py Nape Face`: compare the columns color and paint.

### F46. Black paint in the armpits
- Seen: textured close-up of the raised free arm, attack at .43 to .70 s.      Severity: small. My own fault.
- Cause: the pictures were painted with the arms down, so the painter put a black shadow on the chest side of the pit. The arm side was painted light in another picture.
- Fix: `merge.py`: the broad tone of arm, trunk, leg and nape never falls below 0.68 of the middle tone of that part, per part, so that the light side does not run into the dark one. Finer dark things (hair, creases, scars) stay.
- Proof: worst step between arm and chest 1.60 -> 0.66 (natural log). The pit is still darker than the arm. Picture: `review/claude/fixes/F46_before.jpg`, `F46_after.jpg`.
- Rule: the painter paints the pose he sees; look for painted shadow wherever a clip opens the body.
- Catch it earlier: `scripts/paint/seams.py Arm.L Torso`: a step above 1 in the column paint; and a textured close-up of each opened joint, not only grey ones.

### F47. Two studs of the forearm guards stand inside the plate
- Seen: magenta spots in `openings.py` that I had taken for rounding.      Severity: small. My own fault.
- Cause: the side of a stud was tested against the origin of the arm. Near the elbow that line runs along the arm and says nothing about outside. Faces, normals and tip agreed with each other, so the test of F32 passed.
- Fix: `gear.py`: test against the axis of the limb; the two studs of the frozen mesh turned by 180 degrees in place (faces and UVs unchanged).
- Proof: tip 6.6 mm inwards -> 6.6 mm outwards, like the other 14 plate studs (`work/d/st4.py`). Picture: `review/claude/fixes/F47_before.jpg`, `F47_after.jpg`.
- Rule: "outside" of anything on a limb is measured from the axis, never from a joint.
- Catch it earlier: every magenta spot in `openings.py` gets a name (which part, how many pixels) before it is called harmless.

## Round after the first final review (merged_1.md, points A and B), up to STOP C1

Made by the worker of 26 December, written down on 27 December by his successor from the edit scripts (`work/d/e1.py` to `e18.py`), the picture pairs and the lead's answer to C1; causes that the scripts do not prove say "probably".
Before = the model of the final review (`work/before_c1/`), after = the model of STOP C1; pictures `review/claude/fixes/F<n>_before.jpg`, `F<n>_after.jpg`.

### F48. The face is a man's, 4 to 5 cm too flat
- Seen: side view beside the sprite (R1-1)      Severity: high.
- Cause: the head was only scaled, never moved in depth; probably judged from the front.
- Fix: new `headform.py`: one change of form for skin, eyes, tusks and jaw joint: nose, lips and chin up to 29 mm forward (`OUT`), eyes, brows and mouth up to 32 mm up (`UP`), jaw angle and ear up, `underjaw()` under the mouth. Neck 14 % deeper.
- Proof: muzzle on the sprite's outline: `review/claude/c1/01_profile_chest_overlay.png`; accepted by the lead at C1.
- Rule: everything on the head goes through one function, or eyes and tusks stay behind.
- Catch it earlier: profile overlay with a vertical line at the front of the helmet.

### F49. Chest from the side: a pointed shelf with a hollow below (the user's second mark, not yet solved)
- Seen: side view with the arms hidden (R1-7)      Severity: high.
- Cause: the outline was fitted on the middle strip of the trunk only; muscle relief put on afterwards stood out again.
- Fix: `body.py`: `LINE`, the wanted front line by height, applied five times to the finished surface, relief included; throat to breast relaxed.
- Proof: front line on the sprite's from throat to belt, `01_profile_chest_overlay.png`; accepted at C1.
- Rule: fit the outline last, on the surface that is drawn.
- Catch it earlier: overlay from the side with the arms left out (`beside.py ... hide=`).

### F50. Helmet without its broad band from ear to ear, dome too pointed, fat horns
- Seen: front and side beside the sprite (R1-2, R1-9, R1-14, R3-7)      Severity: high.
- Cause: the HD references had lost the band; the native frames show it.
- Fix: `gear.py`: `cross_path()`, band 42 mm wide with eight large studs just behind the horns; dome 222 x 276 mm with a fuller curve (`DX` 2.5); horns 33 to 2 mm thick, small collars; tusks to 60 %.
- Proof: `06a_helmet_side_beside_sprite.png`, `06b_...`; accepted at C1.
- Rule: list the marks of each sprite side view before modelling (lesson 19).
- Catch it earlier: grey stop, side view beside the raw sprite.

### F51. Upper arms flat like boards, pelts like bands
- Seen: front view (R1-3, R3-5)      Severity: medium.
- Cause: the arm had been narrowed by view, deep from the side; the pelt sat in the middle of the arm.
- Fix: `body.py`: section 1.28 to 1.38 wide, 1.36 to 1.39 deep instead of 1.10 to 1.33 and 1.45 to 1.54; `gear.py`: three overlapping layers directly under the shoulder muscle, uneven ends (`rag` .34), pale patches by material.
- Proof: F51 pair, `07_arms.png`.
- Rule: check a limb in both views; one measure alone makes a board.
- Catch it earlier: thickness by height, front and side.

### F52. Hem too wide, seat too flat
- Seen: front, back and side (R1-4, R3-3)      Severity: medium.
- Cause: the mail hung from the widest place all round.
- Fix: `cloth.py`, `_profile`: at the sides the mail follows the thigh, round the seat it hangs from the widest place; seat 27 mm further back.
- Proof: F52 pair. The front was still wrong: F67.
- Rule: hang cloth from the skin below it, angle by angle.
- Catch it earlier: outline overlay from the front.

### F53. Forearm guards narrow and standing off
- Seen: front and side (R3-4)      Severity: low.
- Cause: a leaf shape with a high ridge.
- Fix: `gear.py`, `ch`: 60 to 184 mm wide, nearly no ridge (3 mm), 7 columns.
- Proof: F53 pair.
- Rule: a guard on a round limb follows the limb, it has no keel.
- Catch it earlier: close view along the forearm.

### F54. Strap like a lapel, spikes on a brown pad
- Seen: front view (R1-8, R1-12, R2-8, R3-8)      Severity: medium. The strap itself was replaced later: F65.
- Cause: strap cut in the front view only; the pad was my reading of one blurred frame.
- Fix: three long spikes in a row on the strap, each with the weights of the skin below it (`spikes()`).
- Proof: F54 pair.
- Rule: a part that stands on another takes the weights of the place it stands on.
- Catch it earlier: one raised-arm frame.

### F55. Side panels of the skirt stand off like a board
- Seen: Hit and every left step (R2-1, R1-5)      Severity: high.
- Cause: the strand model let a panel hang from the belt although the thigh pushed it out: it could only stand.
- Fix: `cloth.py`, `carried()`: the panels at the sides turn about the hip joint with the thigh below them.
- Proof: gap of the side panels to the skin, worst frame, now 21 to 39 mm (`c1b/skirt_gap.txt`); F55 pair; accepted at C1.
- Rule: what lies on a limb moves with the limb; what hangs free swings.
- Catch it earlier: `gap.py` after every cloth run.

### F56. The skirt trembles in Sprint
- Seen: Sprint (R2-11)      Severity: medium. No picture pair, it shows in motion only.
- Cause: joint turns were taken from two edges of the sheet: in a sharp fold they made half turns between two frames.
- Fix: `best_turn()`: turn by least squares over 5 x 7 points; the push off the skin goes partly straight out.
- Proof: third difference of the drawn sheet at most 8.7 mm (Death), 7.6 mm (Sprint).
- Rule: fit joint turns to a patch, never to single edges.
- Catch it earlier: third difference of the drawn cloth per clip.

### F57. Splinters in armpit and shoulder
- Seen: Attack, Hit, Death (R2-2)      Severity: high.
- Cause: the change from chest to upper arm weights was a few centimetres wide.
- Fix: `body.py`, `near_`: 60 smoothing steps of the weights in a sphere of 235 mm round the joint; corpse pose with the arm less far back.
- Proof: `14_shoulders.png`, `folds.txt`; accepted at C1.
- Rule: a shoulder needs a wide passage of weights, on breast and back as well.
- Catch it earlier: `folds.py` over all clips.

### F58. The corpse's head bent back 63 degrees
- Seen: Dead (R2-3)      Severity: medium.
- Cause: head turn keyed without looking at the angle to the chest.
- Fix: `fit.py`: chest and head keys of Death.
- Proof: `13_corpse.png`; accepted at C1.
- Rule: state angles between neighbours, not only world angles.
- Catch it earlier: corpse from the side.

### F59. Hit: trunk turns away, head hardly moves
- Seen: Hit (R2-4)      Severity: high.
- Cause: the donor turns away; the sprite stays square, throws the head back, club out to his right.
- Fix: `fit.py`: turn 28 % of the donor, head -33 degrees, club hand out.
- Proof: `11_hit_front.png`, `12_hit_side.png`; accepted at C1.
- Rule: lay every sprite frame of a clip beside the same moment of the model (`spritepose.py`).
- Catch it earlier: before the first film.

### F60. The club does not hang behind the back in the wind-up
- Seen: Attack .45 to .55 s (R2-6)      Severity: medium.
- Cause: path keyed level.
- Fix: `fit.py`: club nose 44 to 46 degrees down for four frames.
- Proof: `10_attack_side.png`; accepted at C1.
- Rule: as F59.
- Catch it earlier: as F59.

### F61. The blow stops at shin height
- Seen: Attack .98 to 1.2 s (R2-5)      Severity: medium.
- Cause: hand keys waited there.
- Fix: `fit.py`: hand low and on past the left foot, up in one curve.
- Proof: club lowest point 4 mm over the floor; `09_attack_front.png`; accepted at C1.
- Rule: as F59.
- Catch it earlier: as F59.

### F62. Running club hides the face
- Seen: Jog and Sprint from the front (R2-10)      Severity: low.
- Cause: carry pose of the walk used for the runs.
- Fix: `fit.py`: club lower and out to his right in the runs. Walk: heel leaves the floor over more frames (R2-9).
- Proof: F62 pair, `15_walk_sprint.png`.
- Rule: face free in every gait from the front.
- Catch it earlier: one front frame per gait.

### F63. Forefoot short, nails like caps
- Seen: front and side (R1-13)      Severity: low.
- Cause: the foot had been taken over unchanged.
- Fix: `body.py`: forefoot 30 mm longer with the toe joint; `gear.py`: nails flatter and narrower.
- Proof: F63 pair.
- Rule: move the joint with the shape.
- Catch it earlier: foot from the side.

### F64. Corner of the loincloth climbs over the belt
- Seen: Walking and Attack      Severity: medium. My own.
- Cause: the push off the raised thigh lifted the free corner without a limit.
- Fix: `cloth.py`, `repair()`: height limit for the front sheet, the rest goes outwards.
- Proof: F64 pair. Set again in F68.
- Rule: a limit for every push.
- Catch it earlier: frame with the highest knee.

## STOP C1b (27 December): harness, breast, hips, skirt

Faults of STOP C1, named by the lead in `review/final/lead_answer_C1.md` or found on the way. Before = boards of STOP C1, except F71 (state of that morning); after = the present model.

### F65. A vest where the sprite has two crossed straps
- Seen: front of hit frame nd0 (lead)      Severity: high.
- Cause: the standing frame sa0 was taken for the front: there the club hides the crossing. The frames with a free chest are the hit, attack, walk and fidget ones.
- Fix: `gear.py`: one strap from each shoulder to the crossing at y 1022 and down round the other flank, 92 mm wide, 9 mm thick, edges rolled, weights of the skin below; behind they meet on the spine and part again. Eight gold studs of 32 mm in pairs.
- Proof: `c1b/06_hit_nd0_trunk.png`, `c1b/07_harness.png`; evidence frame by frame in README.md.
- Rule: before modelling dress, list for every part the frame that shows it whole.
- Catch it earlier: a board of all native fronts of all clips at the grey stop.

### F66. Breast, flanks and belly had no form below the vest
- Seen: same frames      Severity: high.
- Cause: the skin under the vest had never been modelled.
- Fix: `body.py`: lower edge of the breast (furrow at y 1035, arch at 1010), ribs on the flank, bare triangle over the belt. Relief 5 mm, so that the chest line stays on the sprite.
- Proof: `c1b/13_profile_chest.png`: front line on the outline of sa2.
- Rule: bare skin gets its muscles before the dress goes over it.
- Catch it earlier: picture without dress.

### F67. Hips: shelf under the belt, wings of mail
- Seen: front (lead)      Severity: high.
- Cause: (1) the thigh weights changed to pelvis within 130 mm (y 720 to 850): the bent thigh pushed a shelf out; (2) the skirt hung from the widest place.
- Fix: `body.py`: hip outline by height (`HIP`), weights over 190 mm (655 to 845); `hipline.py` (new) corrects the outline in the STANDING pose and carries it back into the bind pose.
- Proof: `c1b/01_front.png` and F67 pair: narrowest at the belt, one slope to the hem.
- Rule: an outline is right only in the pose in which it is compared.
- Catch it earlier: overlay with the standing frame after every change of weights.

### F68. Thigh bare up to the belt when it is raised; edge of the mail stands off like an open box
- Seen: Walking f22 and f50, Attack f57      Severity: high.
- Cause: the back sheet ended 37 degrees beside the middle, a separate short flap of mail hung behind the loincloth: between them nothing covered the thigh.
- Fix: `cloth.py`: the skirt reaches round to 20 degrees on both sides, its edges lie under the loincloth; the flap is gone. Loincloth from his right hip to the left thigh (`FA` -50, `FB` 43 degrees), ragged, its ends carried by the thigh.
- Proof: `c1b/08_hips_skirt.png`, `c1b/09_skirt_attack_sprint.png`; sprite wg0, wc0.
- Rule: an edge of cloth ends below another piece, never beside it.
- Catch it earlier: frames with the highest knee, front and 45 degrees.

### F69. Buckle too small, loincloth too narrow
- Seen: front (lead)      Severity: medium.
- Cause: measured on the standing frame, where the club covers half of it.
- Fix: `gear.py`: ring 136 x 68 mm with a dark middle; loincloth 1.3 times as wide, 9 mm thick, torn edge, long over the right thigh.
- Proof: F69 pair, `c1b/06_hit_nd0_trunk.png`.
- Rule: as F65.
- Catch it earlier: as F65.

### F70. Straps square at the shoulders
- Seen: three-quarter and back (lead)      Severity: medium.
- Cause: the strap was cut from the skin by a field with corners and stood off at its edge.
- Fix: `gear.py`: strap along a smooth path, edge rolled over 18 mm down to the skin.
- Proof: F70 pair, `c1b/12_neck_behind_helmet.png`.
- Rule: a strap follows a path, it is not a cut-out.
- Catch it earlier: close view from above.

### F71. A step above the chest when the head flies back (the user's second mark, in the hit)
- Seen: Hit f17 from the side, found with the arms hidden      Severity: high. Not on any list.
- Cause: neck and chest weights changed within 5 cm at the edge of the breast, and the throat met the breast in a sharp corner.
- Fix: `body.py`: corner filled and relaxed (170 steps, then 27 mm out to the sprite's line); neck and chest share the throat down to y 1115 (`gorge`, 70 steps).
- Proof: F71 pair; sprite nd1, nd2: one slope from chin to breast. Standing line unchanged or nearer to the sprite.
- Rule: look at every joint in its extreme pose, also where it is right at rest.
- Catch it earlier: side view of the hit with hidden arms.

### F72. Third spike pointed into the chin
- Seen: side view after F71      Severity: medium. My own, no picture pair.
- Cause: spike carried by the skin; F71 turned that skin upwards.
- Fix: `gear.py`, `SPIKES`: 5 cm lower, pointing forward as on sa2.
- Proof: `c1b/03_side_his_left.png`: tip free below the jaw.
- Rule: after a change of the skin look at everything that stands on it.
- Catch it earlier: side view.

### F73. One frame of trembling at the corner of the skirt
- Seen: Walking f20 and f45      Severity: medium. No picture pair, it shows in motion only.
- Cause: the last push of `repair()` was not smoothed in time; `gap.py` looked at the back sheet only, the front one was worse.
- Fix: `cloth.py`: the pushes are smoothed over time once more before the last solution.
- Proof: third difference, Walking: back sheet 17.5 -> 4.4 mm, loincloth 27.3 -> 5.8 mm (`c1b/trembling.txt`).
- Rule: last step of a repair over time is always a smoothing; test every sheet.
- Catch it earlier: third difference per sheet and clip.

### F74. From below one looks into the body behind the belt
- Seen: `see_through.txt`: 46 of 55 open rays from below at the middle of the back      Severity: low. No picture pair.
- Cause: the lower lip of the belt bridges the furrow of the back, 35 mm of air between lip and skin; skin under the belt was cut away there as well.
- Fix: `gear.py`: lip 42 mm deeper at the middle of the back, nothing cut behind.
- Proof: open rays 55 -> 9 of 4.8 million (STOP C1: 13).
- Rule: a band over a furrow gets a lip that reaches its bottom.
- Catch it earlier: `see_through.py` after every change of the body under a band.

## Round after STOP C1b (corrections of `review/final/lead_answer_C1b.md`)

Boards: `review/claude/c2grey/1_…png` to `7_…png`.

### F75. Thigh through the mail in fast frames
- Seen: Sprint f14, Attack f67, Walking (lead)      Severity: high.
- Cause: the cloth was solved on an ideal sheet with thickness zero; the drawn sheet has 6 mm, bends between its 40 joints and cuts through a round thigh.
- Fix: `settle.py` (new, last step of the cloth): least squares per clip on the DRAWN points of the reduced mesh, with fresh contacts in 46 rounds, smooth in time.
- Proof: `cloth_distance.txt` (`clear.py`), board 1.
- Rule: a distance is solved and measured on the triangles that are drawn.
- Catch it earlier: `clear.py` after every change of cloth, legs or clip.

### F76. Mail beside the raised thigh instead of on it
- Seen: my first version of F75, Walking f22, Attack f57      Severity: high, my own.
- Cause: a rule "nothing rises over the belt" pushed the front corner behind the thigh; later a corner that stood free like a flag.
- Fix: no such rule for the mail; the front corner is drawn down to the skin five times as strongly as the rest.
- Proof: board 1, Walking f22 and f50, Attack f57 and f67.
- Rule: cloth over a raised thigh lies on top of it, also when that is higher than the belt.
- Catch it earlier: view from the front and from -60 degrees at the highest knee.

### F77. Loincloth climbed over the belt and buckle; comb in Death
- Seen: Death 0.75 to 1.3 s (lead), Walking      Severity: high.
- Cause: its upper edge was fixed to the pelvis all the way across, so a raised thigh could only lift it; saw teeth of equal length.
- Fix: joints at its upper edge as well (rig 106 joints), `hung()`: the side of the raised thigh slides between the legs; four soft tongues, long at his right (`RAG`); buckle 8 mm further out.
- Proof: board 4.
- Rule: what hangs from a belt may slide along it.
- Catch it earlier: Death f36, f44, f60.

### F78. Hem as a hard folded lip
- Fix: `gear.py`, `sheet()`: edge thinned to 2.5 mm, sheet 6.5 mm, hem laid on the thigh by F75.      Proof: board 2.

### F79. Notch at the hip, belt like a cone, corner of the hem standing off behind
- Cause: skirt followed the thigh's hollow under the belt; belt edge had its own radius.
- Fix: `cloth.py`, `_profile()`: outline from belt to hem without hollow; lower belt edge follows the skirt (+11 mm); hem behind may not lie further out than the row above; `hipline.py` slope.
- Proof: board 3. In the hit a small corner of the front panel still looks out at his left hip.

### F80. Helmet rim 37 mm in the neck in the hit
- Fix: `fit.py`: neck 23, head 25 degrees (was 15 and 33): the same look upwards, bend shared by the neck.
- Proof: `helmet_rim.txt` (`rim.py`): at most 12 mm, the depth at rest; board 5.

### F81. Death 12.9 mm under the floor
- Cause: `ground()` knew skin and vest, not belt and pelts.      Fix: all worn parts count.      Proof: `contact.txt`.

### F82. Seen parts with a quarter of the texture density
- Cause: `uv.py` gave a small scale to faces that touch a hidden corner; corners shared with seen faces counted as hidden.
- Fix: a corner counts as hidden only when all its faces are.      Proof: `texture_quality.txt`: skin, gear, head, club filled 71 / 70 / 68 / 64 %, fragments at most 1.9 %, stretch 1.18 to 1.26.

### F83. Paint from joined pictures: pale club bands with blue pebbles, light mail, odd triangles in the skin (points 15 to 17)
- Cause: narrow light bands and coarse mail in the old pictures; skin sets that did not overlap, so faces no picture saw were filled from far away.
- Fix: 94 new pictures, one part and one view each; breast, belly and back have sets of their own that overlap; dark smooth iron and mail with small scales in brief and `tune.json`; studs get a flat normal by rule.
- Proof: boards 1 to 3 in `review/claude/c2/`; `normal_sign.txt` right in 100 %.

### F84. Too light by day (point 18)
- Seen: beside the sprite the club wood was 3.7 times, the loincloth 1.7, the belt 1.8, the shin pelts 1.5 times as bright.
- Fix: `tune.json` targets of Oak, Fur, Hide, Belt, Leather, Helmet and the three cloth ramps lowered. No repainting.
- Proof: `brightness.txt` (`work/f/bright.py`, same boxes in the game pictures).

## Traps in my own work (so that nobody repeats them)

- Astra's `quick`-style helpers put `scripts/` in front of the search path: my preview loaded Astra's old `fit.py` and therefore posed the new body with the OLD skeleton; the comparison with the sprite looked right and was wrong. Append old folders to the path, never insert them, and print the joint count of the rig in use.
- Blender's Decimate modifier protects the LOW weights of a vertex group; for "keep this" weights set `invert_vertex_group = True`. The first run took the triangles out of the face and hands.
- The arm spread between modelling pose and exported pose does not cancel for blended vertices: pose with the exported points and their inverse bind matrices (`fit.skinned`), as the game does.

- A viewer script given a clip name it does not know shows Standing without a word. The role of the blow is `attack_melee`. Check that the first film moves.
- A results file built with a wildcard mixed two runs. Name the files, and compare their times with the export.
- "Helmet 57 to 60 mm in the body" (contact.txt, inside.py) was the hidden lining of the helmet, which lies in the skull in every pose. Subtract what is inside at rest; then: Attack 0 to 14 mm.
- Two quick checks of mine gave nonsense (signed distance to the nearest point, for cloth hanging free and for the walls of the vest). A number that cannot be true (-124 mm) is a fault of the script: do not report it, look at the place.
- A picture opened while the build still ran was the old one. Compare the time of picture and mesh before judging.

## Kept

- The attack, its length (48/30 s) and hit moment (.955 s); only head, neck and left arm changed. The answers to the lead's questions are in `HANDOFF.md`.

- The face (Astra's features, only scaled), hands with the solved grip, feet and toes, the club.
- The skeleton's names, joint order of the body and limb lengths.

## After the three last reviews (`review/final/merged_2.md`), STOP E, 27 December 2026

Pictures: `review/claude/e/1_…` to `6_…` (one board per point), `7_switch.png` (far levels), `8_game.png`. Numbers: the text files in the same folder.

### F85. Corpse: hands, head, club and the back of the skirt in the air (point 1)
- Found by: corpse_height.txt and all three reviewers. Before: hands 20 to 72 mm, belt 53, club 20 mm.
- Repair: `settle_dead.py` solves small turns of the seat, spine, skull and both arms for the last pose until every resting part meets the floor (`dead.json`); `fit.py` fades them in from the landing on, each part when it lands. The skirt sinks last (`settle.py`, floor pushed harder than the other wishes).
- Lesson: solve the resting pose once and fade it in; single offsets per clip frame fight each other.

### F86. The club whips across the back in the wind-up (point 2)
- Repair: `fit.py`, `windup()`: the turns of the right arm between lifting and the start of the blow are smoothed in time; the blow itself, its path and the hit at .955 s are not touched.
- Trap: the attack warps its own clock; smoothing by the warped time called itself. Use the unwarped clock.

### F87. Forearm, wrap and cords through the metal guard (point 3)
- Repair: `pass2.py` and `weld.py`: plate and studs hang rigidly on the twist bone of the forearm, the forearm skin follows the same bone there, wrap and cords are pushed under the plate; the same for the shin plates. New check over every frame of every clip: `scripts/claude/guard.py`.
- Lesson: a rigid plate over soft skin needs the same bone below it, not more distance.

### F88. Hem corner at the left hip, flap through the buckle (point 4)
- Repair: `settle.py`: in the attack the skirt slides along the raised thigh toward the knee instead of folding at the hip; the top row of the loincloth is tucked behind the belt and follows the pelvis.
- Second try: the tucked row was counted as a contact and pushed the flap over the buckle; it is left out of the contacts now.
- Left: a sharp corner of the skirt stands off the hip for some frames of the blow (Known).

### F89. Jagged heel of the club hand (point 5)
- Repair: `pass2.py`: the heel is smoothed and its weights evened; the grip does not change.

### F90. Paint: cords over the plates, brown patches beside the straps, second ivory line behind the tusks (point 6)
- Repair: `merge.py`: the ivory line is taken out at both tusks, the strip beside the straps and the patches are filled from all body skin of the same family. No new pictures.
- Not kept: a repair of the faint edge in the stubble; it made hard pale boxes and was taken out again.
- Quick ones done with it: tusks shortened at the top (point 9).

### F91. Far levels and shadows
- New, all in `scripts/lod/`: `reduce.py` collapses edges by the error over six poses, not only at rest; weights are always the ones of the near model's vertices. `maps.py` bakes own small textures for each level.
- First try: horns shrank to loose slivers with a gap to the helmet, the loincloth to a rag, two tiny closed pieces turned inside out. Now the horns are rebuilt as three-sided tubes from rings of the near horn, the loincloth keeps only its outer layer and counts three times, pieces that collapse inside out are left to the texture.
- Third try: the loincloth with one layer was open from behind (LOD2 130 cm2 of 14 directions together); its outer faces are added once more, turned. `holes_all.py` found it, no picture did.
- Trap: a board made while the pictures were still rendering showed the first try again. Compare the times before judging.

### F92. Back of the skirt 2.6 mm under the floor while he falls (made by F85)
- Repair: `settle.py`: the floor counts eight times against the other wishes of the cloth. Lowest point of the whole fall now 1.2 mm under the floor.
