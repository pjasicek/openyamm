# mm6_mfp, MM6 cutpurse woman in a sari: messages of the lead

## Task (2026-12-24, lead D)

Brief: `astra_prompts/mm6/B04_mm6_mfp.md`. Project: `mm6_mfp_opus/`. Work up to STOP A. `../BATCH4_NOTES.md` is binding.
I looked at the native bitmaps enlarged (`mm6_mfp_opus/review/lead_native/`). Where this task contradicts the brief, this task wins.

1. **Face:** a proud, handsome Indian woman: long oval, high cheekbones, straight nose, full **violet lips**, dark almond eyes, strong arched brows, small gold ring at the nose. Women's faces were the most common fault of the wave (`BRIEF.md`, last section; `ASTRA_TIPS.md`): check beside the
   master in the same views before STOP A.
2. **Hair:** black, close to the skull, middle parting, drawn behind the ears into **one long braid to the hips, tied with gold rings at even distances**, pointed end. Own bone chain; it swings out in the attack and flies up in the fall. Not through back, sari or arm.
3. **Jewellery:** chain of beads round the hairline with a second one up the parting and a pendant on the forehead; long earrings; pale bead necklace; four or five thin gold bangles on each wrist, as many rings at each ankle. Geometry where it breaks the outline, else in the normal map. No solid tube
   instead of bangles.
4. **Blouse:** tight, sage green, round neck, sleeves to just above the elbow, ends under the breast with a **row of round gold coins**. Belly and waist are bare.
5. **Sari, the main work:** wrapped tight round hips and legs down to the calf, one free edge at the front with a hanging corner, twisted waistband. From **her right hip** a sash runs up across the belly and over **her LEFT shoulder**, and on the back down again to the right hip. Real gathered folds in
   the sash and round the hip, tension folds at the thighs, the wrap's edge as a layer of its own. Narrow, but she has to walk and run: chains or cloth driver, no leg through it, no stretching like rubber.
6. **Pattern:** columns of gold-yellow discs with a pale centre on violet, between orange-red bands with white dots. It follows cloth and folds, continues over UV seams and shrinks to its mean colour on LOD2 and LOD3 without shimmer. It is what makes her recognisable. Tier colours per native palettes 792-794.
7. Black strap sandals, visible toes.
8. **Knife (look at `zoom.png`):** in Standing and walk it is **tucked in the waistband at the front of her right side**, wooden handle with a pale pommel up beside the belly, the point showing at the hip behind. In the attack she draws it. Short curved blade, wide before the tip. Today it is scaled to
   nothing outside the attack. Better: the same attachment node sits at the waist and moves into the fist as the hand closes, constant scale, no jump that one can see, and back at the end. Attack must start and end in the standing pose. New file `mm6_mfp_knife_opus.glb`.
9. **Attack.** The user asked for a dagger attack and later missed the knife in the hand (`mm6_mfp_reduce_claude/README.md`, `mm6_mfp_attacks_claude/README.md`). Sprite: hand to the waist, knife up beside the head, quick slash from her upper right down across the front, body turning, braid flying. The slash has to pass
   through the victim's place, blade out in front. A quick thief, not a soldier.
10. Stand upright, relaxed, arms hanging a little away from the hips. Walk with a narrow step, arms loose. Death: arms thrown up, sinks backwards on her knees, lies on her back or side, one arm out.
11. Regression case `mm6_peasant_f3_actor_model_tiers_share_the_native_height`: read what it checks. Finished relatives: `mm6_pfem_astra`, `mm6_fmp_astra`, `mm8_m464_opus`, `mm8_m416_opus`.

## Review of STOP A (2026-12-24, lead D): one fix round, then a short STOP A2

I read all pictures in `review/stopA/` except the path and the small sizes, at full size beside the raw sprite.

**Accepted, do not rework:** height, stance, braid with its rings and motion, coins, bangles, anklets, sandals, the pattern's layout, the knife at the waist and its way into the fist and back, Standing, Walk2, both runs as movements.
**Your questions:** 1. Yes, she may lie facing the viewer. 2. Yes, open to the knee, not higher, with an under layer that closes the dark hole. 3. No UVs yet: this round first.

**Fix before the UV freeze**
1. **Sari, the main point.** The old model's fault was "a flat tube with a stamped pattern", and the clay picture still shows exactly that: no fold anywhere. Needed in the detailed mesh, the large ones in the game mesh:
   gathered pleats running from the right hip across the thighs, tension folds between the legs, soft vertical folds at the free edge, a heavy hem. The pattern bends with them. It is also about 15 % **too wide**: on the sprite the skirt is as wide as the hips and does not widen to the hem.
2. **Sash and waistband.** The sash is a flat ribbon that stands off the hip like the strap of a bag, the waistband a tyre. In the sprite the sash is gathered cloth: narrow and folded lengthwise at the shoulder, wider at the hip, where it runs into the flat, folded wrap round the waist. Both lie on the body; only the knife lifts the cloth a little.
3. **Hair.** A short-cut cap with a pointed sideburn, a torn front edge and corners in the outline. In the sprite and the master: a clean oval hairline, a visible middle parting, the hair combed back over the upper edge of the ears into the braid. Round outline of the skull, fine combing lines in the detailed mesh. Close the open gap behind the ears (magenta at every head turn).
4. **Face.** Close to good. Mouth about 15 % smaller and less pushed forward, a natural plum violet instead of paint; cheeks fuller, without the hard diagonal; jaw a little broader, as in the master; brows thicker and softer, lids a little lower over the iris: now she stares. The chain of beads as in the sprite: larger drops.
5. **Blouse and shoulders:** the shoulders run down like a cone and the arms stand out. Round shoulder cap, arms closer to the body as in the sprite. The bust fuller and softer in one natural curve, folds from the armpit and under it.
6. **Attack, the hit.** From the victim's eye the knife hangs beside her own shoulder at the blow, elbow bent. Reach out: at the hit the arm is nearly stretched, hand 15 to 20 cm further forward, blade within about 25 degrees of straight ahead, crossing the middle line, trunk and front foot going with it. The blow is the frame in which that is true (probably 14, not 13).
   Then the slash runs on down to the left hip, as you have it. Give the numbers of the present clip, not of an earlier run.
7. **Knife:** now a long thin sickle. In the sprite short, curved, broad before the point, about as long as her head is high.
8. **Hit:** 0.8 s of waving arms, twice in front of the face. One short jolt of about 0.5 s, hands below the chin.
9. **Fidget:** the elbow at shoulder height and the hand at her nose look odd, and at a head turn the hand cuts the chin. Something small and natural: she looks aside, a hand to the hip or to the braid.
10. **Death:** in f8-12 she hangs on her toes like on a string. Feet flat until the knees give way. The kneeling in f17-33 can be shorter. In `Dead` the skirt is a board with a stiff corner standing up: let it fall over the legs. Your points on skirt, braid and blouse stretch there: to zero, or as far as one can see them.
11. **Head turn:** at nod 35 the chin goes into neck and blouse. Limit to about 45 / 20 and show all corners again, with zero contact of hand, knife and face.
12. **Knees in the walk:** the skirt makes a sharp cone over the knee (side view, f10-17): round it. **Fingertips** rounded, not cut off.

**STOP A2, short:** clay and coloured turnaround beside the sprite, detailed mesh front and side, head as before, attack from the victim's eye f11-16 with numbers, Hit, Fidget, Death, `Dead`, head corners. Prepare UV and paint scripts meanwhile, freeze nothing.

## Review of STOP A2 (2026-12-24, lead D): three mesh corrections, then UVs and textures

I read all boards but the path, the small sizes and the raised arms, at full size. Accepted: width and folds of the sari, waistband, sash as gathered cloth, hairline, knife, Standing, Walk2, both runs (no leg through the cloth, the opening is right), Hit, Fidget, head turns.
**Your questions:** 1. The bent elbow is accepted: from the victim's eye the blade comes straight at them. 2. Yes, freeze after points 1 to 3, without a new stop.

**Before the freeze (they change the mesh)**
1. **Sash off the body:** in the right profile one sees daylight between it and the waist, in front and behind. Lay it on: at most 1 cm at bust and shoulder blade, at the hip only what the knife needs. Then solve its cloth again.
2. **Face:** she looks bitter. Corners of the mouth up to level, the hard shadow lines beside nose and under the lower lip softer, jaw a little broader as in the master. The bust a round curve in profile, not a point.
3. **Back of the head:** corners in the outline at the crown and above the braid, in profile. Move vertices, you have 76 triangles.
Then check_glb, see_through, one look at Standing in four views, Walk2 f6 and the blow, and freeze.

**Alongside, clips only, before STOP B**
4. **Wrist at the blow:** the hand hangs down from the forearm. Forearm, hand and knife closer to one line, at most about 30 degrees. The 47 degrees while sheathing below 40, the hand not inside the body while drawing.
5. **Death:** at f13 the back hem flies up and bares the thighs, at f34 to f36 and in `Dead` the skirt opens at the side up to the hip. The hem stays at the knee or below from every side, in every frame, and moves without jumps. Feet slide under 5 cm at the landing. Braid and forearm: nothing visible.
6. The small hole at the inner elbow closed.

**Textures**
7. The pattern as in the raw sprite: orange-gold rosettes with pale centres on violet-pink, orange stripes with white dots, rosettes round and not smeared into bands. The pattern follows the folds. Your preview is too olive and too dark.
8. Skin warm brown with real shading, not flat; combing lines in hair and braid; coins, beads and bangles as metal; blouse in light sea green with its folds. Face with the plum lips, green forehead stone and nose ring.
Paint through Codex; Meshy only as the fallback, up to 60 credits. Next stop: STOP B, textured candidate in the game from a private copy (`mm7_m174_opus` shows how, read only; look at the free disk space first, delete the copy afterwards). **Nothing into `assets_dev`.** Write the needs of the regression case into README.

## Review of STOP B (2026-12-24, lead D): accepted, with one finishing round

Shape, face, hands, braid, jewellery, cloth pattern, corpse: accepted, clearly better than today's model and close to the sprite. **She is not installed: the user wants her kept out of `assets_dev` until they say so.** Fix, in this order:

1. **Blow (your question 2):** 28 degrees is too much; the user has sent back attacks whose blade points aside. At the hit at most about 18 degrees off the line to the victim, with the wrist at most about 35. Take the turn from the shoulder, the upper-arm roll and the trunk, not from the wrist. Show it from the victim's eye.
2. **Death, feet (your question 1):** yes, fix it, one attempt. While she pitches forward the knees are the pivot: they and the toes stay where they are on the ground, drag under about 6 cm. Do not make the fall jump and do not lift the hem above the knee. If the cloth gets worse, keep today's clip and write that down.
3. **Neck and cheek:** dark smudges on both sides of the neck, shaped like the earrings. If they are baked into the texture (compare with the earrings hidden), take them out: the game casts that shadow itself. Remove the seam on the left cheek.
4. **Cloth colour at a distance:** in the game the skirt turns olive-brown, most of all in LOD2 and LOD3. In the sprite it stays orange-gold on violet-pink. Take the grey-brown shadow out of the rosettes and compare at game distance beside the sprite.
5. **LOD2 and LOD3:** cuffs and waistband closed, the black slits in LOD3's skirt closed, necklace an even ring. **LOD1** to about 5,000 triangles (now 5,799), if it looks the same.
6. Skirt through the sash edge in the runs and in Hit: only if it is a small change.

**Then make her ready to install, as the cleric did** (`mm7_m174_opus/README.md`, "Ready to install", and its `ready/` folder; read only): final files in `ready/`, exact commands, rows as a patch, sockets, attack timing, the knife under its new name, the needs of the regression case. Do not run any of it.
Pictures at the end: blow from the victim's eye, death as a strip from the side, faces, `game_near`, `game_lods`. Server first; one private game copy, deleted afterwards. Then end your turn with a short report.

## Finishing round accepted (2026-12-24, lead D), one last small fix

Blow, Death, faces, cloth colour and LODs: accepted (seen in `review/stopC/`). NOT installed: waits for the user's word.
**Last fix:** Attack around frame 30, the upper arm turns 40 degrees in one frame while she puts the knife away. The user has sent back clips for such an arm jerk. Spread the turn over the frames before and after (about 26 to 36), below about 15 degrees a frame, without touching frames 0 to 20 and without the knife or hand going through body, sash or skirt; if the clip needs two or three frames more at its end, take them and correct the row. Then renew `ready/` (GLB, checksum, patch) and the README, run the gates that read the clip, and show the frames 24 to 38 as a strip from the front and from her right side. The game is not needed again.

## Finished (2026-12-24, lead D): ready to install, NOT installed

The arm jerk at Attack 30 is gone (13 degrees a frame at most). Waits for the user's word; steps in `mm6_mfp_opus/README.md`, "Ready to install". The end of Attack was changed after the last game run: look at it in the game right after the install.
Known and left: drawing the knife, frames 5 to 7, the upper arm turns 31 to 37 degrees a frame (a fast draw); if the user objects, the method of the sheathing fix works there too. Not tested: a co-op player with this body.

## User's review in the viewer (25 Dec): back to work, the skirt

The user's words: "attack - trace the skirt how it moves ... like 'on its own needlessly' lots of times, in walk anim its
clipping". The lead's trace confirms it.

1. **Skirt in Attack.** At 0.067 to 0.133 s knees and hips move 2 to 7 mm per frame, the skirt up to 48 mm. From 0.367 to 0.500 s half to
   three quarters of its points turn back from frame to frame. From 0.500 to 0.700 s and at 0.867 single points (the free corner) go on
   at 53 to 80 mm per frame while the body hardly moves. Wanted: the wrapped sari lies close and moves only when hip or leg
   moves it, with a small lag and one soft settle; the free corner damped, nothing starts by itself. Start and end of the
   clip equal to Standing, without a start of the simulation that is visible.
2. **Skirt in Walk2.** The two layers of the wrap at the front pass through each other (edge and shards visible from the front at 0 and
   0.133 s, a dark gap at 0.533 s; `motion_trace/user_20261225/t_mfp.png`), and the knee pushes into the cloth. Wanted: outer layer always in
   front of the inner one, no leg and no lining through the cloth, seen from front, side and back at every frame. Then
   the same for Jog and Sprint, Hit, Fidget.

Common rules: clips (and joint weights of the cloth, if really needed) only; UVs, textures and LOD meshes stay as they
are. Measure before and after with `opus_wave/motion_trace/` (copy a script into your project before changing it):
`cloth_motion.py` (speed of the visible cloth per 1/30 s against the body), `arm_spin.py` (spin of the upper arm about
its own axis), `energy.py` (hand speed, hips, chest against other attacks). Check ALL clips for the same fault, not only
the one the user named. Then film the clip from the front and the side at every frame and look at it yourself at normal
speed in the viewer (`viewer/index.html?set=leadd`, reads your `ready/`). Gates as before (`check_glb`, gait, see_through),
new files into `ready/`, new sha256 in the README, film strips before/after into `review/user1/`. Nothing into
`assets_dev`, no commit. Heavy jobs only through `heavy3.sh`, small ones first through `on_server.sh`.

## Skirt repair accepted (lead D, 25 Dec)

Measured by the lead on the finished GLB (sha256 43be10b7...): fastest skirt point in Attack 36 mm per frame (was 80), at most 4 %
of the points turn back (was 42 to 75 %), still 0.1 s after the body. Seen in the viewer from two sides (Walk2, Attack) and in the strips of the
other clips. Left in: wrap opens to the knee in Jog, Sprint and while she kneels in Death; layers cross in a small place in
Death 21 to 30. Waits for the user's second look.
