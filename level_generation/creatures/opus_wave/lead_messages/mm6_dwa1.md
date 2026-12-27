# mm6_dwa1, MM6 dwarf: messages of the lead

## Task (2026-12-24, lead D)

Brief: `astra_prompts/mm6/B09_mm6_dwa1.md`. Project: `mm6_dwa1_opus/`. Work up to STOP A. `../BATCH4_NOTES.md` is binding.
I looked at the native bitmaps enlarged (`mm6_dwa1_opus/review/lead_native/`). Where this task contradicts the brief, this task wins.

1. **Dwarf, not a shrunken man:** broad barrel trunk, thick upper arms and forearms, large hands, short sturdy legs, large head. Finished relatives to stand beside: `mm7_m190_opus` (dwarven soldier), `mm7_m312_opus`.
2. **Face:** heavy black slanting brows, small angry eyes in deep sockets, broad nose, full cheeks. Only the middle of the face is bare.
3. **Beard:** black, long, starts at the temples, covers mouth and jaw and **tapers to a point on the upper chest**. Side view: it stands well forward of the chest. A mass of its own with strands and an uneven end, moustache over it. No block, no bib. It follows the
   head and must stay out of chest, collar and the raised arm at all corners of the look limits.
4. **Hair behind:** a thick black tail tied at the nape with **two or three brass rings**, falling over the collar to between the shoulder blades. Ears free.
5. **Helmet:** round polished steel cap, thin spike on a small brass knob, broad brass band with rivets round the forehead, slightly slanting to the back.
6. **Clothes:** broad red-brown leather collar with studs over the shoulders; green tunic, chest lacing with two dark crosses, short wide sleeves; **sleeve hems and tunic hem are ragged with a light and dark checked trim**; red-brown belt with a square brass buckle; blue-green
   trousers; red-brown bracers with brass rims; red-brown boots, laced at the front, with wide tan turned-down cuffs. Tiers: tunic green / blue / red, trousers teal / purple / brown.
7. **Axe:** haft of light wood with brass bands and a knob at the end, one broad crescent blade, a long spike on the back and one on top. Right hand, near the lower part of the haft, blade forward and low in Standing and walk. `mm6_dwa1_axe.glb` hangs on five Xeen rows too: new file
   `mm6_dwa1_axe_opus.glb`.
8. **The user, binding:** he saw the right arm look detached at the sleeve in the wind-up, a torn triceps with half the back pulled along, and jagged thumb and fingers on the haft (`mm6_dwa1_reduce_claude/README.md`, review rounds 1 and 2). Film sleeve, armpit and shoulder blade
   from the front, the side and behind through the whole attack.
9. **Attack (sprite ATa-ATf):** step, axe up beside the head, swung back over the shoulder, then a chop from above down to the front. It must come down on the victim. He is short and the victim is taller: aim at the victim's chest or belly, not at the floor.
10. **Fidget (sprite):** he takes the haft up in front of the belly, tips the blade to the shoulder and lets it down again. Death: reels, falls to his knees and forward on his face, axe flat beside or under his hand.
11. Tiers B and C also have a second, stronger physical attack: does the binding play the same clip? Leave it so unless a second blow comes cheaply.

## Review of STOP A (2026-12-24, lead D): one fix round, then a short STOP A2

I read turnaround, head, face, line-up, attack strip, blow, sleeve film, both hand sheets, death, hit, fidget and gaits at full size.

**Accepted, do not rework:** body and proportions, face shape, belt, bracers, axe and grip, Standing, Walking, the path and timing of the Attack (it comes down on the victim's chest), sleeve, armpit and shoulder blade in the wind-up: the user's old complaint is solved.
**Your questions:** 1. 46 degrees at the blow is accepted, for that one frame. Hit and Death have no reason for it: below 35. 2. Yes, the same clip. 3. You were right, the server's disk is full: **use only `heavy3.sh` on this PC until I tell you otherwise.** Rebuild nothing that is already checked, but open every file that the server wrote
   in its last hour and make sure that it is complete.

**Fix before the UV freeze**
1. **Collar, too small.** In the sprite it is a broad leather yoke that lies over the inner half of both shoulders, deep in front and behind, with studs along the edge. Yours is a scarf round the neck.
2. **Ragged checked hems.** Sleeves and tunic end in a smooth edge; the sprite has uneven square tabs there. Cut them into the mesh, about 10 to 14 tabs round the skirt, 6 to 8 per sleeve, uneven, with thickness. You have about 1,000 triangles free. The check itself is paint.
3. **Tunic like a balloon.** Folds: over the belt where the cloth bags, from armpit to chest, at the sleeve root, down the skirt; lacing with two crosses on the chest. In the detailed mesh, the largest ones in the game mesh too. Show me the detailed mesh.
4. **Beard:** seen from the side it is a slab that stands off the neck, with open air behind it, torn strips at its back edge and the black spur. Fill it: it grows from jaw and cheek, is thick at the chin, its back lies against throat and collar, closed all round. Strand masses of different width instead of a smooth plastic surface, the end one
   uneven point, not three spikes. In the look corners and in Fidget: collision with collar and tunic to zero with its own bones, or lower limits; tell me the numbers.
5. **Hair behind:** bare skin between ear, neck and hair. In the sprite the black hair comes out all along under the helmet behind the ears, covers the nape and is gathered in the tail. The tail stays out of the tunic in the Attack.
6. **Helmet band:** a wide hoop standing off like a hat brim, with a shadow gap. Lay it on the dome and the brow, narrower, slightly slanting; studs. The dome sits lower at the back.
7. **Brows:** two blocks with cut ends. Tapering, bushy, grown into the brow ridge. **Open hand:** the fingertips are cut off square; rounded. **Soles:** a flat plate sticking out all round; two or three millimetres are enough.
8. **Death, frames 3 to 5:** he jumps: both knees fold while the hips stay up, the boots leave the floor and he falls on his knees from the air. The feet stay planted, the hips sink, then the knees meet the floor. In `Dead` the toes lie on the floor (now the shins stand up), beard above the floor in every frame.
9. **Hit:** the left hand goes to his mouth and stays there, it looks like coughing. Keep it below the chest or let it swing out; short jolt and back.
10. **Skirt:** in Running and Sprint the front edge stands out like a board. Heavier, damped, and thighs inside it at all frames, also after the blow (your point 2).
11. **see_through:** trace the 1,721 rays by opening and close beard, helmet and belt; report what is left and where.
12. Compare with the **raw sprite**, not only with the master: the turnaround of STOP A2 shows sprite and model in the same five views, the attack strip sprite frames above ours.

**STOP A2, short:** that turnaround, head in four views beside the raw head, detailed mesh front and back, look corners with numbers, Death and `Dead`, Hit, Running, hands. Prepare UV and paint scripts meanwhile, freeze nothing.

## Review of STOP A2 (2026-12-24, lead D): four mesh corrections, then UVs and textures

I read turn, head, attack, hit, death, the detailed mesh (full, torso, head), the culled GLB, `Dead`, run, tail and sleeve at full size. Accepted: face, brows, hems with tabs, folds and lacing of the detailed mesh, helmet, hair cap, axe, Hit, Running, Sprint, path and timing of the Attack, the fall.
**Your questions:** 1. Look limits yaw 25, up 6, down 2: yes. Measure +2 once. 2. Yes, freeze after points 1 to 4, without a new stop.

**Before the freeze (they change the mesh)**
1. **Yoke:** still a V with two corners that stand up beside the neck like wings. In the sprite it is a round leather cape: outer edge about 3 to 4 cm further out on the shoulders, lying flat on them, round in front and behind.
2. **Beard, back edge:** in profile a hole with skin showing through below the temple, and behind the jaw one sees the bare inside (light grey in the detailed mesh, three-quarter view). Close it from the ear to the throat. This also covers your ragged edge.
3. **Boot cuffs:** about a quarter lower. In the sprite more of the blue trousers is visible, and the cuff flares and is slightly uneven.
4. **Left sleeve:** trace and close the gap at the hem tab.
Move vertices rather than add them, 72 triangles are free. Then check_glb, see_through, winding, one look at Standing, head in profile and the blow, and freeze.

**Alongside, clips and weights only, before STOP B**
5. **Tail in the Attack:** after the blow it rolls up into a ball on the yoke and its root sinks in. It should lie along the back, root outside the leather. Nape: nothing visible.
6. **Left armpit in the wind-up** (sleeve film, back view, frames 4 to 6): the tunic spans like a bat's wing from elbow to belt. Halve it; the right side must stay as good as it is.
7. **Standing:** both arms closer to the body, as in the sprite.
8. **`Dead`:** the crumpled skirt at the hip smoothed, beard out of the yoke where one can see it. The other contacts and the stretch you list may stay if nothing shows.

**Textures**
9. The checks on the tabs, the lacing on boots and chest, and strands in beard and hair are what makes him: crisp at game distance. Beard black with grey-brown lights, not plastic. Skin lighter and rosier than the preview. Tunic matt wool with darker patches. Helmet polished steel, band and buckle gold.
Paint through Codex; Meshy only as the fallback, up to 60 credits. Next stop: STOP B, textured candidate in the game from a private copy (see how `mm7_m174_opus` does it, read only; delete the copy after STOP B, the disk is nearly full). **Nothing into `assets_dev`.**

## Review of STOP B (2026-12-24, lead D): accepted, with one finishing round

Face, beard, helmet, yoke, tunic folds, hem, hands, axe, Attack, corpse: accepted, clearly better than today's model and close to the sprite. **He is not installed: the user wants him kept out of `assets_dev` until they say so.** Fix, in this order:

1. **Belt:** light gaps between tunic and belt at both flanks (front and back view): close them, the tunic goes in under the belt. The painted wavy double line along the belt's edges does not follow its real edge: a plain straight edge.
2. **Boots:** the sole lies under the boot like a separate wavy board with a dark slit above it (`cloth.png`, lower right). Sole flat, joined to the boot, sticking out only a little.
3. **Beard:** black ragged bits at the lower edge and behind the jaw: gone, tips in beard colour.
4. **Paint:** light threads and curls on chest and back, the half-moon on the axe's end cap, dark fingertips, the red scratch lines on the left hand: gone.
5. **LOD3:** the cuffs are broken and dark, the notch in the yoke, the axe's back spike looks hollow, the hem is a grey smear. LOD2: cuffs closed. `see_through` for LOD2 and LOD3 nearer to the others (the cleric reached 3,985 and 1,981 with closed shapes and the same triangle numbers).
6. **Attack:** nape 33 mm into the yoke after the blow: bring it under about 15 mm by bending the neck less or letting the yoke's back edge give way. The blow itself stays as it is. Beard in the fall: only if it is a small change.
7. Because the old `z_cull` pictures did not hide back faces: run the winding check on the final GLB, all LODs and the axe, and write the result into README.

Clips, UVs and the rest stay. **Then make him ready to install, as the cleric did** (`mm7_m174_opus/README.md`, "Ready to install", and its `ready/` folder; read only): final files in `ready/`, exact commands, rows as a patch, attack timing, the axe under its new name, the needs of a regression case. Do not run any of it.
Pictures at the end: `cloth`, `faces`, `game_close`, `game_lods`, the frames after the blow from behind. Server first; one private game copy, deleted afterwards. Then end your turn with a short report.

## Finished (2026-12-24, lead D): ready to install, NOT installed

Finishing round accepted from the pictures: belt, boots, beard edge, paint and the far LODs are clean, and the nape stays out of the yoke after the blow. Waits for the user's word; steps in `mm6_dwa1_opus/README.md`, "Ready to install".
Known and left: LOD3 still lets 10,471 rays through (not visible in the game pictures); in Death the sole dips up to 14 mm into the ground and the beard sinks up to 52 mm into the yoke; with the head turned fully aside the nape can go about 31 mm into the yoke in Attack.
Not run yet: the install commands and the two regression cases, because both work on `assets_dev`.

## User's review in the viewer (25 Dec): back to work, right arm in Attack

The user's words: "trace his right hand elbow rotation in attack anim from 0.55s - 0.59s - imo it just twists?" Yes: the
upper arm spins about its OWN axis by 14, 38 and 22 degrees in the frames 0.533, 0.567 and 0.600 s (74 degrees in 0.1 s), while
the arm itself swings only 2, 13 and 18 degrees; the hinge of the elbow jumps round with it, and the forearm spins 24 degrees back.

Wanted: the elbow leads the blow. Spread the turn of the upper arm over the whole swing from the top of the lift to after the hit (about
0.40 to 0.70 s), at most about 12 to 15 degrees of spin per frame and never more spin than swing in the fast frames; the
elbow points out and forward and comes down in front of the hand, no flip of the hinge while the arm is nearly straight.
Hand, axe path, blow at 0.633 s, direction at the victim and the power of the blow stay (top hand speed now 6.6 body heights
per second: keep). Sleeve and bracer without a twist fold. Look at the same in Hit, Fidget, Run2, Sprint, Death, both arms.

Common rules: clips (and joint weights of the cloth, if really needed) only; UVs, textures and LOD meshes stay as they
are. Measure before and after with `opus_wave/motion_trace/` (copy a script into your project before changing it):
`cloth_motion.py` (speed of the visible cloth per 1/30 s against the body), `arm_spin.py` (spin of the upper arm about
its own axis), `energy.py` (hand speed, hips, chest against other attacks). Check ALL clips for the same fault, not only
the one the user named. Then film the clip from the front and the side at every frame and look at it yourself at normal
speed in the viewer (`viewer/index.html?set=leadd`, reads your `ready/`). Gates as before (`check_glb`, gait, see_through),
new files into `ready/`, new sha256 in the README, film strips before/after into `review/user1/`. Nothing into
`assets_dev`, no commit. Heavy jobs only through `heavy3.sh`, small ones first through `on_server.sh`.

## Arm repair accepted (lead D, 25 Dec)

Measured by the lead on the finished GLB (sha256 84ac1cd1...): spin of the right upper arm in Attack 7, 13, 11, 11, 14, 8 degrees
per frame from .533 to .700 s against a swing of 7, 14, 21, 21, 17, 9 (before 14, 38, 22). Seen frame by frame in the viewer from
two sides. Left in: more bend of the right wrist at the blow, hem settling after the fall. Waits for the user's second look.
