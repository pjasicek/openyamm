# mm6_natf, MM6 cannibal woman with arm blade and leaf shield: messages of the lead

## Task (2026-12-26, lead E)

Brief: `astra_prompts/mm6/B08_mm6_natf.md`. Project: `mm6_natf_astra/`. Work up to STOP A. `../BATCH5_NOTES.md` is binding.
I looked at the native bitmaps enlarged (`mm6_natf_astra/review/lead_native/`). Where this task contradicts the brief or the masters, this task wins.

1. **The masters and the installed model invent her clothes.** They show a green tunic, a long wrap skirt and feathers at its hem. The sprite has none of these. Masters are good for face, hair, collar ring and materials only. Make new body masters from the bitmaps first
   (three-quarter, front, back, left, right, `CLAUDE_HD_MASTER_REFERENCES.md`), and check each against the sprite before you model. The head: `mm6_natf_codex/references_hd/head_design.png` fits, but its hair is too wide.
2. **Body:** a strong adult warrior, broad shoulders, muscled arms, belly and thighs, dark brown skin. A fighter's build and stance, no pin-up shape or pose. Head calm and dignified, full lips, no caricature.
3. **Hair:** one short rounded afro bob to just below the ears, dark reddish brown, a closed mass with an uneven outline. Narrow green-yellow band across the forehead.
4. **Clothes as on the sprite:** flat yellow-gold ring collar; a short fringe necklace of thin white bone rods; a green moulded breast piece with a rim, joined at the back by a dark band, opaque and well covering; three or four green-yellow cords round the waist;
   a ragged pale fur and feather hip piece, pointed in front, full and covering behind; four hanging cords on the right thigh; a green cloth panel with a rim on the left thigh; a long green loin cloth between the legs to below the knee, darker behind. Three cords at each ankle. Bare feet with toes.
   She never looks naked, in no clip and from no side: the hip piece covers like short trousers and has a closed dark lining.
5. **Right arm:** feather cap on the RIGHT shoulder only. Feather cuff on the right forearm with a long pale curved blade strapped along the outside of the forearm (round knob near the elbow, small ring), its point well past the open right hand. The blade is rigid on the forearm; the hand is empty and free.
6. **Left arm:** yellow straps on the forearm, behind a very long leaf-shaped shield, about 60 to 65 % of her height: midrib, one half green, the other tan, dark inside. Never through leg, body, hair or ground.
7. **Must match the installed man `mm6_natm`** (`mm6_natm_opus/`): the same skin (texture medians 112,63,36 on the body, 113,64,37 on the head; forehead in the game about 138,96,74), the same feather and fur construction (flat broad overlapping feathers, no icicles, see his reviews), the same shield materials.
   Put both side by side in the same light at STOP A (clay) and STOP B (game).
8. **Attack.** Sprite: blade arm out to the side at shoulder height, then up over the head while the leaf shield covers the front and one foot lifts, a cut down and across, ending in a deep lunge with the blade pointing forward and down. The user's decisions stay: sword-and-shield type slash, one-handed armed cast,
   "speed up the attack anim 2x", "some leg/hip movement also please" (now 0.933 s, hit 0.543 s). Keep that pace; replace the accepted motion only with something clearly better, and show both. The cutting edge leads the blow, not the back.
9. Clips and names stay: Standing, Walk2, Jog, Sprint, Attack, Cast, Hit, Death, Dead, Fidget. The sprite's fidget equals its stand: give her a small calm one. Hit: leans back, shield swung up. Death: thrown back with the shield flung up, ends on her back, blade and shield flat on the ground.
   Monster C throws Deadly Swarm: `Cast` with sparkles on the free right hand (`B_R_Hand` today).
10. **Shield and blade are new files** `mm6_natf_shield_astra.glb` and `mm6_natf_blade_astra.glb`. First look whether any other row uses the present ones.
11. Tiers from `mm6_natf/native_variants/` (palettes 795 to 797): state per tier what changes on the bitmap before you build the ramps.
12. Regression case `mm6_peasant_f4_actor_model_tiers_share_the_native_height`: read what it checks and list what your version changes. Live rows: ids 604 to 606 in `assets_dev/worlds/mm6/models/actors.yml`.
Closest finished work: `mm6_natm_opus/` (feathers, loin cloth, shield straps, private game).

## Review 1: STOP A (2026-12-26, lead E): the best first stop of the batch; one more round (STOP A2), no UV freeze

I read your pictures at full size against `review/lead_native/`. **Good and settled:** her build and dignity, the outfit of the sprite well covered on all sides, both hands, ankle and waist cords, collar, curls and skin of the detailed mesh, the gaits, the direction and rhythm of the new attack (clearly better than the old one: keep it, with its length and hit time), the armed cast.

**My own mistake first:** I gave you 60 to 65 % for the shield. The walk sprites show it nearly upright: **about 85 to 88 % of her height**, tip at brow height, lower end at the ankle. Measure it yourself on `walk.png` and build to that.

**Shape, in this order:**

1. **Shield and how she wears it.** Besides the length: yours stands a forearm's length in front of her on two gold pegs that end in the air. Sprite (`fidget_hit.png`, `death.png` c, `walk.png` side): the forearm lies **along the inside of the shield**, held by two broad yellow bands round forearm and shield, the fist just past them.
   No pegs. In the stand it hangs slanted, top forward, lower end behind her calf. It is broader in the upper third and tapers long to the lower tip; a slight fold along the midrib; rough hide surface.
2. **Feathers must match the man's** (`mm6_natm_opus`, and your own picture 05 shows the difference): his are long, flat, overlapping and lie close. Yours are short, thick, pointed scales in even rows: a pine cone. Sprite: shaggy grey-beige strands of uneven length that hang down, on cap, cuff and hip.
   The cap follows the round of the shoulder instead of standing off as a stiff shell.
3. **Hip piece.** A tutu: it stands off all round, and in walk and run the front feathers point level forward. Sprite: a ragged hide that lies on the hips, low in front, with one long point in the middle, short at the sides, full behind. The dark closed lining stays. On the left the green panel and the feathers cut through each other (picture 16, Attack 16 to 23): lay the panel under them.
4. **Loin cloth.** A plank, standing a hand's breadth before the legs even at rest and flying out at 45 degrees through the whole run. It hangs from the hip piece **between** the thighs, soft and wavy, narrower, the dark back part behind it. In the walk the forward thigh pushes it, in the run it swings and falls again.
5. **Hair in the game mesh.** A helmet with straight edges, two sharp corners at the jaw and a pinch on the crown. The outline must be the round, uneven ball of the sprite: spend 300 to 500 triangles more here, taken from cords and waist rings. No corners, no pinch.
6. **Face in the game mesh.** The lips are a flat shape with a hard jagged edge, the brows black bars, the eyes stare. Round the lips and let their corners run out, lids lower over the eyes, brows broader and softer (paint may do them). The detailed face is closer; bring the game mesh to it.
7. **Legs.** In the side view she squats: knees far forward, hips low. Sprite: legs nearly straight, belt at about 61 % of the height (yours 57), knee at 28 %. Lengthen the legs, stretch the stand. Same for Fidget, Hit and Cast, which start from it.
8. **Blade.** From the side a broad kitchen knife with kinks. Sprite: slim, thick at the root, one even curve, tapering to a long point like a tusk, round knob at the elbow, ring at the wrist. More cuts along the length, narrower.
9. **Thigh cords** hang free in the air like chains. They run round the thigh and lie on it at the outside, with a little slack only at the lower ones, and turn with the thigh.
10. **Necklace:** thin rods of uneven length in two or three staggered rows, not one comb.

**Clips:**

11. **Death.** The sprite lies half turned to the side, one leg over the other, cloth fallen across the thighs (`death.png` d to f). Yours lies square to the viewer with the knees apart and the cloth as a board above her. Turn hips and legs to one side, thighs together, cloth down on them. The shield is flung up on the way (b, c) and ends flat under or beside the arm.
12. **Hit** is tame. Sprite: a step back, trunk and head thrown back and to her right, shield swung across and up in front of her, blade arm out behind. Same length.
13. **Attack:** a deeper lunge at the end, the rear knee near the ground as on `attack.png` d, trunk behind the blade. In the wind-up (b) the shield covers the front. Do not change the blade's path.
14. **Fidget** can be seen only in a comparison of frames. Head turns to look aside, weight goes to one hip, the fingers of the free hand open and close. Calm, but visible.

**Pictures at STOP A2:** the same boards; 05 and 06 beside the man with the new feathers; the shield arm from behind, inside and above; loin cloth in walk, run and attack from the side in eight frames; death beside `death.png`; head at 700 px. Then stop again. No UV freeze before my word.

## Review 2: STOP A2 (2026-12-26, lead E): one short round more (STOP A3), still no UV freeze

**Settled, do not touch again:** proportions and legs, size and tilt of the shield, the attack (path, length, hit time, lunge), Hit, Cast, Fidget, all gaits of the body, collar, necklace, waist and ankle cords, thigh cords, curls and skin of the detailed mesh, right hand, head limits 25 / 12.

What is left are the parts that make her outline. I looked at `01_sprite`, `17`, `19`, `20`, `21`, `22`, `23`, `15`, `16` and all films beside `lead_native/stand.png`.

1. **Hair is a hood.** In profile (`20_head.png`, lower left) a visor juts out a hand's breadth over the forehead, behind it is an empty hollow, and the sides end in a straight cut far from the cheek. Sprite: a full round ball that **starts at the upper edge of the band**, lies on the forehead there, and comes down at the sides in front of the ears to the jaw, touching the cheeks. No roll, no hollow,
   no bare forehead above the band. Outline round in all four views with small irregular bumps; back lower edge a little uneven, ending at the nape.
2. **Mouth.** Upper and lower lip meet in a shelf with a square cut end on both sides (`20_head.png`). Close the mouth: one soft line, both lips full and round, corners running out into the cheek. The upper lip in profile a little ahead of the lower. Brows painted, not raised plates.
3. **Breast piece.** Yours is a flat straight band. Sprite: a piece of moulded armour in two rounded halves, each with a raised rim, that meet in the middle, joined at the back by the band. Opaque and as well covering as now. Take out the horizontal ridge that the detailed mesh runs across it.
4. **Feathers: cap, cuff, hip.** Still rows of equal flat slats: the cap is a box with a corner on top, the hip piece a pleated skirt with a level hem. Sprite: shaggy tufts.
   - Cap: a round thick cushion over the shoulder, widest at mid height, rising from the collar and closing in again on the upper arm. Three or four overlapping rows, tips lifted a little, lengths differing by up to a half.
   - Cuff: a thick shaggy sleeve from the wrist to the elbow, the feathers pointing up to the elbow and outward. Close the open underside, where the bare forearm and the white frame show (`16_cloth.png`, Attack 16 to 23, third column).
   - Hip: follows the hip bones in front as a V with one long ragged point in the middle, **short at the sides** so that the thigh with its cords is free, a full thick tuft behind. The dark lining stays closed below it and shows nowhere as an area: in the lunge the feathers now open like blinds and show it as stripes (`22`, Attack 14 to 20). More overlap at the back and right side, or let the vanes share weights.
   - Broad vanes like the man's, split and grouped into tufts, no two neighbours alike. The detailed mesh has a level line round the hips where its pattern begins: remove it.
5. **Loin cloth.** In walk and run it keeps one bent shape in front of the forward knee, a stiff strip a hand away from the body (`22_drape.png`, all rows). It hangs **between** the thighs: as the legs pass it is vertical, the forward thigh pushes its upper half only as far as the thigh really is, the lower half falls straight down from there and lags. Rest on the skin with 5 to 15 mm, not 60. Narrow at the top, a third wider at the hem, wavy, irregular lower edge.
6. **Corpse.** The cloth stands in the air like a plank over her legs (`15_landing.png` middle row, `Death` side view 0.567 s to the end). It falls down on the thighs and over to the ground side. From the feet she is a heap with the hips on top and no head to be seen (`23_death.png` f): turn the hips back by about a third and draw the upper leg less up, so that the body lies long as in `death.png` f.
7. **Shield grip.** From above (`21_straps.png`) the hooks of the handle and the ends of the bands stop in the air before the hide. Bring them down to it, with a stitched patch as on the sprite (brown leather blocks under the yellow bands). No yellow plates on the outside. The left thumb sticks straight up: close it round the grip.
8. **Blade.** It stands off the cuff on a bracket, and the ball floats beside the elbow. Lay it on the feathers of the cuff, the ball against the outer elbow, the ring round wrist and blade in bone white, not gold. Then let the right arm hang closer in the stand: on the sprite the blade points nearly straight down, ending beside the knee, yours points 40 degrees outward. Attack keeps its path from 0.10 s on.
9. **Attack recovery at f21 to f25:** both feet are off the floor by up to 37 mm. The front foot stays planted until the rear one carries.

**Pictures at STOP A3, only these:** head in four views at 700 px, game mesh and detailed mesh; standing in five views beside the sprite, game mesh and detailed mesh; the three feather pieces close, front, side, back; `22_drape` again; `16_cloth` again; death in six frames and the corpse from feet, side and above; shield arm from above and behind; blade arm; attack from the side. Rerun the gates these changes touch and name what is not clean. Update README and HANDOFF. Then stop. No UV freeze.

## Review 3: STOP A3 (2026-12-26, lead E): six points on the shape, then a small STOP A4, then paint

**Settled, do not touch again:** everything from Review 2's list, and now the loin cloth, the fall and the corpse, the shield with straps, patches and grip (I measured the patches: 2 mm from the hide), the planted foot, the blade's angle in the stand, the curls of the detailed hair, the grain of the detailed feathers.

I put `17`, `18`, `20`, `05`, `16`, `22` beside `lead_native/stand.png`, `lead_native/head.png` and beside the installed model (`review/ingame/before/01-close.png`). At first glance the installed woman still has the better face. After the freeze that cannot be repaired cheaply, so it comes first.

1. **Face.** Yours is a broad, square, heavy face: the jaw is as wide as the cheekbones, the chin is a flat block, folds run from the mouth like jowls. It reads as a man of fifty. Sprite: a woman of about 30, a clear **oval**: widest at the cheekbones, narrowing evenly to a small rounded chin, smooth full cheeks, calm eyes.
   - Jaw at mouth height about 80 to 85 % of the cheekbone width, chin about a third of it. Measure the same two widths on `natfsta0` and give both numbers.
   - Mouth: game mesh still has a shelf with sharp square corners and a hard line round it (`20`, all three views); the detailed mesh pouts, with wrinkles and scratches beside the corners (`18`). Both: one calm closed line, lips full but **not pushed forward**, corners fading into the cheek, no ring, no scratches. In profile the lips stand about 5 mm ahead of the line from nose base to chin, not more.
   - Nose: short, wide wings, soft bridge. Eyes a little larger and more open. Skin of the cheeks smooth, no planes.
   - Both meshes the same face: overlay the profiles.
2. **Hair, lower edge.** From behind it ends in two lobes with a square notch over the neck (`20`, lower right). Sprite: **one** rounded lower edge right across the nape, level with the sides. If the collar is in the way in Hit, shorten the lobes rather than cut the middle. From the front the lobes stand away from the jaw like bells: draw them in to the jaw. A few more vertices where the outline shows corners at crown and forehead.
3. **Breast piece.** Now two balls with a mark in the middle of concentric rings. Sprite: moulded **armour**, wider than high, flatter, the two halves meeting in a short vertical seam, a raised rim round the outside only. Smooth plain surface: remove the rings and the centre marks from the detailed mesh completely. Opaque and covering as much as now.
4. **Shoulder feathers.** The top is still cut flat with a corner outside (`05`, first row). On the sprite the cap rises from the collar as a round hump and curves down over the arm. You lowered it to clear the hair at full turn: take a smaller head yaw instead (20 is enough), or thinner hair on that side, and give the hump back.
5. **Hip feathers.**
   - In the lunge (Attack 14 to 23, right side and front) and in the walk the first row slips down and a **bare grey ring** shows under the cords, as wide as two cords (`16`, `22`). The first row must start under the lowest cord in every frame, and the underlayer carries feathers of its own in shape and later in paint.
   - Behind they stand out like a ballet skirt (`05` side view, `17` profile). Sprite: they lie on the buttocks and hang straight down from the fullest point. Bring the lower third in by about 40 mm.
   - The front points stick out forward like spikes in the lunge and in both runs (`16`, column 3, Attack 16 and 19, Jog 10). They fall with gravity over the loin cloth.
6. **Ring on the blade.** A wide hoop floats round the wrist with air on all sides (`09`). Draw it in until it lies on the lower edge of the feathers, all round.

**STOP A4, only these pictures:** head in four views at 700 px, game mesh and detailed mesh, each beside the sprite's head at the same size; a first-glance strip (installed, yours, sprite: head and shoulders, front and three-quarter); standing in five views beside the sprite; `05_feathers` again; `16_cloth` again; blade arm. Rerun head clearance, see-through and the hand and weapon test, the rest only where you touched it. Say honestly which face looks better at first glance. Then stop. No UV freeze.

## Review 4: STOP A4 (2026-12-26, lead E): shape accepted with five corrections. Then freeze, paint and go on to STOP B

Face proportions, breast piece, shoulder cap, hip feathers in every clip, and the ring are right now. Thank you for the numbers. Do these five **before** the freeze and check them yourself against the sprite; no extra stop:

1. **Hair is too short.** In `20_head.png` it ends at mouth height all round and leaves a long bare neck. Sprite: it reaches the **chin** from the front, lower still at the sides, and behind it covers the neck to a finger above the collar. About 30 to 40 mm lower, measured on `natfsta0`, `sta2` and `sta4`; the lower edge full and rounded, not a bell with a rim.
   If the clearance suffers: yaw 20 instead of 25, thinner toward the right shoulder.
2. **Headband** lower and wider: on the sprite its lower edge lies just above the brows and it runs into the hair at the temples. Yours sits high on the forehead like a tiara.
3. **Mouth and nose of the game mesh.** The lips have become a thin flat line; sprite: full, soft lips, the lower one lighter. Give both lips volume upward and downward, not forward. The wings of the nose have a hard round groove (`18`, `20`): soften it. Corners of the mouth level, not down. Calm, not sour.
4. **Shoulder cap:** two or three small holes and a dark open corner on the collar side (`05`, first and third picture). Close them.
5. **Knob on the blade** is a coarse golf ball: smooth normals; no gaps where the blade enters the feathers.

**Freeze and paint.** UVs from `claude_shared/uv_atlas.py`, own head set, rules of `claude_shared/TEXTURE_QUALITY_PASS.md` and `CLAUDE_CREATURE_TEXTURES.md`: one shared set, region mask, three ramps (rows 604, 605, 606 = palettes 795, 796, 797, from the tables), no baked colours per tier.
- **She must be the sister of the installed `mm6_natm`**: skin medians as in the task, same feather paint (shaft, barbs, grey-beige with warm shadows), same shield hide, both sides. Side by side in the same light.
- Brows are painted: two clear dark arcs as on the sprite, that alone gives the installed face its look. Eyes calm, whites not bright. Skin deep brown with warm light and cool shade, pores, no blotches, no wax (`wax_probe.py`), no baked shadow on jaw and throat that reads as a beard.
- Hair: curls in the paint and at the outline, dark reddish brown with lighter tips, no even ringlet stamp.
- Breast piece and headband: green leather with a painted sheen, worn rim. Collar: dull gold, with a metal map like `mm7_m406`; not on cords or bone. Blade: ivory, darker at the root, fine length grain. Loin cloth: woven cloth with folds, darker behind.
- No common noise over everything, every material its own detail.

**STOP B:** what `BATCH5_NOTES.md` lists, and in particular
- first glance in the game: installed, yours, sprite, for all three tiers at the same height; head at 700 px from front, three-quarter and profile, again with the installed one;
- beside `mm6_natm` in one picture;
- attack and cast from the victim's eyes, hit, fall, corpse, walk and run, by day and in a dungeon, HUD off;
- LOD1 to LOD3 and shadows with sizes, body, shield and blade, each beside the level above it at its switching distance;
- all required gates on the final GLBs; rows, new shield and blade files, every clip name of the rows answered; candidate files and checksums in `ready/`.
Say honestly which of the two looks better at first glance. Not installed. Then stop.

## Claude round (26 December 2026, lead E). Rules: `opus_wave/BATCH8_NOTES.md`

Beside accepted models (`review/claude/compare_{body,head,hand,back}.png`) the body holds up best of the five; face, hair and feathers do not. Seen by the lead; review everything yourself first and add what I missed. First count and name the paint sources: there is no `references_repaint/`.

**Animation, attack first** (`review/claude/lead/attack_front.png`, `attack_side.png`; sprite `review/lead_native/attack.png`; hit .543 s, clip .933 s):
1. The path follows the sprite: arm out, raised behind the shield, cut down into the deep lunge. Keep it unless you show better. Check: does the blade reach the victim's line at .543 s or only the hand; energy order; the jump between .70 and .80 s out of the kneeling lunge (she rises in a tenth of a second); whether the shield edge passes through hair, thigh or floor; the shield hiding her completely from .20 to .36 s is right on the sprite, but only for one frame there.
2. Sprint: the cloth reverses sharply (worker's own word). Then all other clips.

**Modelling:**
3. Face: small, flat and tired, soft like wax, thin brown lips, no cheekbones. The sprite shows a strong, calm woman of about 30 with full lips, broad nose, clear brow and an alert look. Same quality as `mm6_natm` and the women in `mm7_m214_astra/review/claude/lead/bar_women_heads.png`.
4. Hair is a round ball. On the sprite it is a thick bob: flat on top, straight down past the jaw, widest at jaw height, with a full nape. Loose curls at the outline.
5. Headband is a patch on the forehead with cut corners. It must run round under the hair and lie on the skin.
6. Collar stands off the neck like a plastic ring; the bone sticks are single matches. Fitted hammered metal, sticks closer and denser.
7. Feathers at shoulder, forearm and hip: big flat leaves. On the sprite they are many narrow, layered, shaggy plumes with dark gaps. Same kind as on `mm6_natm`, but smaller.
8. Hip cords: flat, few and hanging away from the thigh; on the sprite four or five round cords lying on it. Side cloth on the left hip and the loin cloth need thickness and folds.
9. Shield: from the front narrow with straight edges; compare width and curve with the sprite. Limb thickness table as in the rules, front and side; upper arms and calves look right to me, measure them.

**Texturing:**
10. Skin: clean, but glossy and even; pores, darker knees, elbows and knuckles, muscle shading as on `mm6_natm`, whose skin tone it already matches.
11. Collar and bracelets flat yellow, blade plain cream, breast piece like plastic: gold with wear, bone with cracks and yellowed root, stitched dyed hide.
12. Feather paint is one repeated leaf. Head atlas has a density spread of 1.75.

**Good, stays unless you show better:** posture and proportions, skin tone, outfit after the sprite, hands with fingers and nails, three verified palettes, clip lengths. Coverage of breast piece and hip piece stays as it is in every frame.

## Claude round, review of STOP A (26 December 2026, lead E): blow, face sculpt, collar, walk, run, Fidget, Cast accepted; ten corrections, then a short STOP A2

I opened the five views, head, hands, details, shield, the attack from the victim's eye, right and above, Death, and Sprint, Walk2, Hit, Fidget and Cast at full size. The blow is the best of the batch: overhead arc, deep lunge, tip on the victim's line. Keep it. Before UVs:

1. **Feathers (most visible fault).** Shoulder, forearm and hip consist of folded spikes with a kink at the root; in grey they read as metal shards. The sprite shows broad, soft plumes that overlap like shingles in rows. The user's requirement is that she matches the installed `mm6_natm`: put both beside each other (`compare_refs/mm6_natm_*`) and use his kind of feather. Flat vanes with a slight curve, broad in the middle, rounded ends, root hidden under the row above. Fewer and broader ones also free triangles.
2. **Coverage at the armpit:** the 4.5 cm of extra bare side skin is not acceptable. The breast band is closed all round again as on the sprite, at least as high as in the state before the round, in every frame. The front cups stand off the body like a shell (`05_details`, shoulder -90): they lie on her and run into the band.
3. **Hip lining:** the jagged edge at lower back and groin is closed in the mesh, not left for the paint. She stays covered from every side and in every clip, corpse included.
4. **Side cloth on the left thigh:** it reads as an outline drawn on the skin (`hip 60`). Real thickness, folds and a free lower edge, as on the sprite.
5. **Pelt behind:** on the sprite it hangs in a few large tufts, lowest in the middle; ours is an even fringe.
6. **Face outline:** the sprite's face is broad and round, ours narrow and long, and the hair closes round it like a hood. Widen cheeks and jaw a little and let the hair begin further back at the temples. The sculpt itself (brow, nose, lips) stays.
7. **Hair:** the outline has small regular teeth like a saw blade. Larger, irregular curls in the silhouette and some volume inside the mass.
8. **Shield in the attack:** from the victim's eye it hides the whole face on frame 7 and about half on 6 and 8 to 10. Hold it lower or further out in the wind-up so that the face stays free on every frame. In Hit it may cover the shoulder, not the face.
9. **Wrist ring** floats around the wrist with a wide gap: it sits on the feathers or the skin. Round the fingertips; close the see-through specks at the feather roots.
10. **Neck and left upper arm** (-13 %, -11 %): bring both within 10 % where the sprite can be read, otherwise keep the reasoned exception.

**Texture bar for the next stage** (`BATCH8_NOTES.md`): body atlas 2048, at least 1,000 px/m, every surface from painted pictures, 28 or more with one view each; skin, feathers and shield beside `mm6_natm`.
**STOP A2 shows:** `01_five_views`, `02_head_1m`, `05_details` again, one board beside `mm6_natm`, `film_attack_eye`, `film_Hit_front`, the corpse from four sides, and the limb table. Then I release UVs and paint.

## Claude round, review of STOP A2 (26 December 2026, lead E): accepted; six corrections, then UVs and paint without waiting, next stop is STOP B

I opened five views, head, details, the comparison with `mm6_natm`, corpse, heights, the attack from the victim's eye and Hit. Breast band, face, limb widths and heights, shoulder feathers, shield in front of the face and the blow are accepted. First, in grey:

1. **Blade: yes, to the sprite's length** (about 10 % longer, tip at 23 % of body height in Standing). Hit moment and clip lengths stay. Check again: floor and own body on every frame of every clip, reach, aim at the victim, corpse.
2. **Shield: to the sprite's length too** (84 to 11 % of body height in Standing, now 84 to 17.5 %), width in proportion. It must clear the floor in Walk, Sprint, Attack, Hit and Death; correct the arm there, not the shield. The face stays free from the victim's eye.
3. **Hair:** the front edge is still one smooth rim round the face, like a hood (`02_head_1m.png`, 0, 35 and 90 degrees). Break it with a few curl clumps of different size that overlap the headband and the temples. The outline of the crown is angular; make it a round, soft mass as on the sprite.
4. **Hip pelt:** it reads as rows of petals, the same as the shoulder feathers. On the sprite it is shaggy fur in long, pointed, uneven strands that run together, with the longest point at the front middle. Under the belt at the front there is a gap with a dark hole between the tufts; close it.
5. **Forearm feathers:** on the sprite a broad, ruffled bunch from 52 to 67 % of body height; ours is a narrow sleeve. Fuller, with some feathers standing off.
6. **Corpse:** the front cloth runs out stiffly over the thigh and hangs in the air, and the pelt stands off the hip like a ring, so that one sees into it (`08_corpse.png`, hip 0 and 180). Both lie on body and floor. The coverage stays closed. Remove the last two back-face specks as well.

Measure coverage on **every** frame this time, not on every second. Save the boards in `review/claude/stop_a3/`, look at them yourself beside the native bitmap, then go on **without waiting for me**. If the longer blade or shield breaks a clip and you cannot repair it, stop and tell me.

**Then UVs and the full painted set:** body atlas 2048, head 1024, at least 1,000 px/m on the body, every surface from painted pictures, 28 or more with one view each, through `claude_shared/codex_slot.sh`; blade and shield have painted pictures of their own. Skin, feathers and shield match the installed `mm6_natm` side by side in the same light; the skin needs pores, folds and soft shine, not a flat brown (`mm7_m342` was rejected as wax). Fur, feathers, bone, woven cloth and gold are five clearly different materials. All three looks against their native palettes.
**STOP B shows (LOD0 only, no far levels):** head from eight sides, body from five beside the sprite, beside `mm6_natm` and beside two accepted women, every material at one metre beside `mm6_dwa1`, all three looks, the number of pictures, the output of `texture_quality.py`, pictures in the game by day and in a dungeon, and the attack film once more. Candidate in `ready/`, not installed.

## Claude round, review of STOP B (27 December 2026, new lead E): face, skin, cloth, shield and blow accepted; seven corrections, then a short STOP B2, then the three final reviewers

I opened twelve boards: head, five views, beside `mm6_natm`, materials, shield and blade, hands, attack from the victim's eye, corpse, other clips, game by day (row and close) and dungeon. Accepted: the face (the best part of the round), skin with pores and knees, woven cloth, breast piece, shield outside, straps, three looks, blow and clips, coverage. **Skin tone stays:** measured in `03_beside_mm6_natm.png` her belly has luma 67 against his 77, the thigh 71 against 61, the same hue; do not grade it towards the sprite. Density accepted (1,012 px/m on open surface).

1. **Feathers (must; the user's own requirement: like `mm6_natm`).** Beside his they read as roof slates: hard, broad, dark warm grey (median 130 122 112 against 146 142 151 on his cape), forearm darker still, rows of black dots along the edges (`05`, feathers of shoulder and forearm). Same light cool grey-white as his, fine barbs running out from the shaft, soft and slightly frayed ends, dark only in the gaps between rows. Remove the dots at their source (bake or gutter), not by blurring. More and narrower vanes where triangles allow.
2. **Hip pelt:** broad flat blades with blurred paint (`05` fur back, `08` R120). Strands must be visible at one metre: sharp fine hair along each tuft, ends split, colour closer to the grey-white of the sprite, no cloudy layer between them.
3. **Hair:** outline angular at crown and nape, and two lumps like beads at the cheek (`01`, -35 and side). Round soft mass with unequal curls; the lumps go or become a curl.
4. **Blade fastening:** from the front and from behind it floats beside the forearm with a gap (`08`, R0 and R180), the root is cut off square and the ball sits on it. On native 0, 1 and 2 it lies against the forearm and is held at the wrist. Let it lie on the feathers and be held visibly by the wrist ring; shape the root round into the knob. Bone, ring and rods from near white to ivory. Compare width and curve with native 0 and 2 and give the numbers.
5. **Side cloth, left thigh:** on native 0 it covers the outer half of the thigh from the front, down to about mid-thigh; ours is a narrow strip at the side. Overlay and widen it forwards. Coverage only grows.
6. **Eyes** look startled (`01` front, game face): the upper lid covers the top of the iris. Collar by day olive (`13b` face): warmer gold. Wrap the smooth upper part of the shield grip.
7. **Contact gate:** no exit 1 on the final model. Exempt exactly the sewn vertices of the side cloth by name, keep the rule for the rest, and give the depth in mm for `grip_x` and `Rupper_x` instead of counts.

**STOP B2 shows:** the boards 01, 02, 03, 05, 07, 08, 11, 13b and 14 again, before and after for each point, all gates on the new candidate in `ready/` with checksums. If the mesh changes: freeze UVs again and repaint only the changed parts, clips unchanged. No far levels.

## Claude round, review of STOP B2 (27 December 2026, new lead E): accepted; the three final reviewers run on `ready/` (`474962b9...`), which stays frozen until the lead releases it

I opened before/after, five views, the board beside `mm6_natm` and the day pictures. Feathers, skin and shield now match him; face, hair, pelt, side cloth, blade accepted. Lighter feathers than the sprite are accepted (the user's order: like `mm6_natm`).
To be done now, outside `ready/`:
1. See-through at the waist and the roots of the pelt back to the STOP B level (14 rays; at most about 50).
2. Attack: the one frame with +15 px bare skin closed again; coverage never shrinks in any frame.
3. Attack 19 to 23: right upper arm up to 44 mm through the breast piece. Correct arm or cloth in these frames without moving the blade path or the hit.
4. Hidden backs of the shield removed (about 655 triangles).
Then end the turn. High and Medium of the merged list and the far levels follow in one last round (`leade_shorter_20261227.md`).

## Claude round, final candidate (27 December 2026, new lead E): accepted, FINISHED

`ready/` with body `3cbfe09f...` (blade `dd7c8f90...`). Checksums, `check_glb` (no FAIL), forearm turn (at most 19.2 degrees), gait gate and the dry run of the rows patch are fine; I opened before/after, five views, attack film, hit beside the sprite, day picture and level board. `stride_alias` fails only for `Walking`/`Running`, which the rows do not bind; `Walk2`, `Jog`, `Sprint` pass (`stride.txt`). Coverage: accepted (at most 0.7 % less visible cloth in single frames of the fall, legs in front of the pelt). Not installed; install only after the user's word, by `ready/INSTALL.md`.

**Installed 28 December 2026** on the user's word (body `3cbfe09f...`).
