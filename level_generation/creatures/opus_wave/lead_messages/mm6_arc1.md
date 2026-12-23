# mm6_arc1: the task and every message from the lead, oldest first (UTC)

Copied word for word from the session of 2026-12-22. A later message overrides an earlier one.

## 2026-12-22T16:39 TASK Rebuild MM6 archer woman arc1 on server

Repository: /home/pjasicek/github/OpenYAMM. First read level_generation/creatures/opus_wave/BRIEF.md completely and follow it; it is your contract (rules, order of work, attack and motion check, paint, two stops where you report to me and end your turn). Twelve other agents work under the same brief on other characters.

WHERE YOU WORK: you are one of two agents whose heavy work belongs on the user's second machine. Run Blender, bakes, gates and longer Python through `opus_wave/on_server.sh <command...>` (read its header): it runs there on this same live repository with the same absolute paths. Put chains of steps into one script and one call, and run independent chains side by side, up to three at a time. Fall back to `heavy3.sh` here only on exit code 75. Codex pictures, Meshy, game runs and installs stay on this PC. If something does not work there (a missing module, a slow file access), write it into your README and your report; do not change anything on the server.

Your character: the MM6 ARCHER WOMAN `mm6_arc1`. Prompt file: level_generation/creatures/astra_prompts/mm6/B03_mm6_arc1.md (ids 475, 476, 477). Your project folder: level_generation/creatures/mm6_arc1_opus/.

Why her: weak today with very thin legs, a doll-like outline and flat hair. Goal: an adult, athletic archer with believable legs and hips, a real face (planes, eyelids, lips), hair as one well-shaped mass with locks, puffed sleeves, a laced bodice, boots, a quiver with arrows, and separate fingers that really hold bow, string and arrow. Keep the clothing and colours of the native sprite and the masters. Read the history folders first for what the user already said about her. Finished relatives to study: mm6_pfem_astra (sleeves, bodice) and the bow holders among the MM9 and MM7 archers in the repository.

Rig and clips: no Legends of Might and Magic rig has a usable bow draw (lomm/ARCHER and lomm/BASE notes say why). So by our order: look at the MM9 rigs and clips for an archer first, then the local RPG set and Mixamo, which have proper bow sets (draw, aim, release); compare with the installed Attack, whose contact and release times are bound, and keep what is best. One rig for all clips. Stand, walk and run with the bow in the left hand must not look like a man's walk or a stiff doll.

The attack is the heart of this character. Check on every frame, with film strips from the front, both sides and above: the left hand holds the grip and the bow stays vertical or slightly canted; the right hand takes an arrow, nocks it, draws to the jaw and lets go; the string runs straight from tip to fingers to tip while drawn and returns at once at the release (say how the installed model does the string and whether you need bones for it); the arrow lies on the bow hand and points at the target until the release and is gone after it; the release time and launch point are the ones the game binds (`actors.yml` sockets and attack times; read how ranged attacks launch). String hand, forearm and bow never pass through face, hair, bodice or sleeve. She also plays the same clip in melee: say at STOP A what you suggest there.

Everything open (sleeves, neckline, skirt or tunic hem, quiver, boot tops) closed behind its lining.

Go on until STOP A, then report.

## 2026-12-22T17:30 message

/tmp is at its quota: keep temporary files in your project's work/tmp/ from now on, not in /tmp or the shared scratchpad, and set TMPDIR there in your scripts. "Disk quota exceeded" is that, not your work; check that your last outputs are complete. Delete nothing in /tmp that you did not create. No answer needed, go on.

## 2026-12-22T18:11 message

Archer woman: a tip before your STOP A, no answer needed. Three other women just went back for the same fault, so check yours first.

- Face: in clay all three read as gaunt, hard-faced men although they overlaid the master well. Compare head master and clay side by side in the same views: upper lip with a real bow and a narrower mouth, almond eyes with upper lid thickness and a lid crease, arched brows without weight over the inner eye, soft cheeks without a hard diagonal crease, narrow jaw, small rounded chin, slimmer neck. Iris and pupil in every render, blank eyes cannot be judged. Spend triangles around mouth and cheeks on the game mesh.
- Hair: no fringe of equal saw teeth, no torn edge behind the ear, no loose flakes on the crown.
- Sleeve and armhole: with the arm raised or drawing the bow, no inner cloth or jagged edge may show between sleeve and bodice; film the bow draw from the front and side for that.
- Fingertips rounded, not cut off square.

## 2026-12-22T18:51 message

Archer woman: three Astra reviewers measured your work; fix these before STOP A and do not freeze the UVs. Read opus_wave/ASTRA_TIPS.md first (binding).
1. Attack frame 12: the half-sized arrow crosses strap, bodice and skin; frame 19: the shaft passes through 23.5 mm of the bow. Your gate skips scale 0.5 (scripts/gate.py:35-38): test every scale above 0, in Cast too. Lift the arrow along the quiver, bring the wrist clear of the shoulder, then swing the shaft round the stave. Keep the nock alignment of frames 20-30, it is excellent.
2. Right shoulder gusset (Shirt.R, frame 10): visible edges stretch from 5.5 to 60 mm. Spread the weights over several rings, add an armpit fold.
3. Keep the rounded bob, quiver, thigh boots, the shot and the bow drop; bring the fuller lips of the detailed mesh into the game mesh and interrupt the pointed fringe.
Details: opus_wave/astra_reviews/motion/REPORT.md and work/measurements.txt.

## 2026-12-22T20:00 message

The user pauses the whole wave: stop work and write your handoff now. Read /home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/PAUSE.md and follow it, then end your turn. Make sure none of your jobs keeps running on the server.

## 2026-12-23T00:56 message

Archer woman, STOP A: body, rig and clips are accepted, and the shot is excellent: draw from the quiver, nocking, straight string, release and the bow drop all read at once. Walking is a woman's walk. Open before the freeze: bow hand, eyes, hair outline. Fix them, send me ONE picture, freeze at my word. Bake setup, regions, ramps, paint prompts and LOD budgets can go on meanwhile.

Your questions:
1. Face: nearly. She is a woman now, but a shop-window doll beside the master. See points 2 and 3.
2. Melee keeps the shot. Drop the kick; leave it out of the GLB.
3. 11,912 is accepted, limit 12,000. The freeze comes after the picture. For the bow hand you may take triangles from Hair back and Boot.

Before the freeze:
1. Bow hand, the most important one: she is seen with it all the time. In Standing (a_hands.png, top row) the fingers stand off the grip like a rake; at the draw the thumb stands beside it. A closed fist round the grip in every clip: each finger joint to the surface, thumb over the first two fingers, no gap between palm and grip. The arrow must lie ON the hand: now it runs about a hand's width above the fist. Move the fist up the grip, or say what in the shared bow prevents it. The bow file must not change.
2. Eyes. Small, round and wide open: a stare. Almond shape, about 15 % wider, upper lid down onto the iris with thickness and a crease, outer corner slightly higher than the inner; the rim is rough now (light specks at the outer corners in a_head_low.png), one clean loop.
3. Brow, cheeks, mouth: a light brow ridge with an arch as shape, higher cheekbones with a softer lower cheek as in the master, corners of the mouth clear, lips a little fuller in the middle. The calm, slightly severe look of the master is the aim.
4. Hair. The master's bob gets WIDER to the hem and its fringe is made of loose locks. Ours is a helmet, narrower below, with a straight fringe that has one notch. Widen the lower third by about 15 %, break the fringe into 4 or 5 uneven locks parted slightly off centre, 5 to 7 broad locks in the outline of sides and hem; close the slot at the left ear and the small creases at the back.
5. Neck through the choker at .67 s and when she looks up: let the choker follow the neck's weights exactly.
6. Jagged colour borders at trim and boot cuffs: make them real edge loops, because the region mask follows them.

Clips, in parallel:
7. Run: uneven feet. Even out the contact speed of both feet and pass gait_gate.py; if PEASANTHOFEMALE cannot do it, take another woman's run from the library.
8. Left arm 35 mm short at full draw: a nearly straight, not locked elbow (5 to 10 degrees) is right. If the 35 mm are that, leave it.

Accepted as they are: hand and sleeve in the hair up to 10 mm, soles 5 mm, stretch at the crotch, see-through, release 1.0 s with strides 1.35 and 2.29 (strides again after point 7).

Picture: master, detailed and game mesh of the head from front, three-quarter and side; bow hand in Standing, Running and at full draw, from the front and from the thumb side.

After my word: freeze, bake, paint, three tiers, LOD0-3, STOP B in the game. Leather tooled as in the master, jeans-like weave on the trousers, skin alive (waxy-skin check), hair with depth between the strands. Far LODs: read "From the wave" in ASTRA_TIPS.md first.

## 2026-12-23T02:26 message

Archer woman: STOP A passed. Do points 1 to 3, then freeze the UVs without another picture and go on to bake, paint, tiers, LODs. Next stop is STOP B in the game.

The full draw is right now: closed fist, arrow on the hand. Almond eyes, wider bob and choker are accepted, the run too.

Before the freeze:
1. Thumb in Standing and Running (and Walking, Hit, Fidget, everything that is not the shot): it points straight away from the bow like a hitch-hiker's, in the front and in the thumb-side picture. Your report says it lies over the first two fingers; that is only so at full draw. Take the thumb pose of the full draw into all clips that hold the bow, blended over 3 to 4 frames where a clip changes it. Check with a picture of each clip from the thumb side.
2. Fringe on the game mesh: a saw blade with one tall gap over her left brow. Pull that gap down by about half and let the locks end in slanted points of different length, not in straight cuts. Loose ends then come from the paint.
3. Side of the hair: the game mesh loses the broad locks of the detailed mesh and is a smooth helmet from the side. Four or five shallow ridges as real loops, starting at the crown and running into the hem; take the triangles from Hair back and the boots. If the limit of 12,000 does not allow it, leave the shape and make sure the normal map carries the locks.

Paint:
- Face: the master decides. Dark upper lash line and soft lower one, brows with the master's arch, eye shadow in the crease, freckled warm skin, mouth muted rose. The lids look heavy in clay; dark lashes and a bright iris must open the look, no white stare. Pass the waxy-skin check.
- Hair: strands with dark depth between the locks and lighter tips, no even orange. Fringe throws a soft shadow on the forehead (paint it lightly).
- Bodice tooled leather as in the master with worn edges; blue sleeves linen with folds; trousers a coarse blue weave; the bow hand's palm darker at the grip, which also hides the 4 to 6 mm gap.
- Region mask from the game mesh is fine.
- Tiers from the native palettes; skin and leather stay, unless the palettes say otherwise.

Far LODs: read "From the wave" in ASTRA_TIPS.md first. Budget per part, LOD2 up to 3,000 and LOD3 up to 1,800; the head, the bow hand and the outline of the hair get theirs first.

Accepted as they are: gap at the finger base, notches at the bodice tips, sleeve in the hair for two frames, soles 5 mm, stretch 2.7 at the crotch.

At STOP B show: in the game all tiers beside the installed model, on grass and in a dark place; head from four sides and both hands close up; the shot and Cast as strips; Death; LOD2 and LOD3 enlarged; see_through.py on every LOD, gait_gate.py, check_glb.py. State the binding you intend (rows, scale, strides, release time).

## 2026-12-23T05:33 message

Archer woman, STOP B: body, clothes, bow hand, shot, cast, tiers and binding approved. The head goes back once; then one picture to me, then the install.

The tooled bodice, the puffed sleeves with their ruffles, the boots and the bow hand are far better than the installed ones. But in b_ingame_day_grass_dark.png the installed face is the more attractive one: open, light, clear. Ours looks out gloomily from under a helmet. A player looks at the face first, so it must win there too.

Head, UVs stay frozen, move vertices and paint only:
1. Fringe. In the master both brows and a hand's breadth of forehead between the locks are free; ours covers the brows and shades the eyes. Raise the tips by about 20 to 25 mm, so that both brows are free along their whole length, two or three locks may reach down between them. The points thinner and of uneven length, no saw. Forehead texels that come free must be properly painted (check weak_texels.png there).
2. Outline of the hair: too wide and too closed, she wears a helmet. Take the crown down by about 10 mm and the sides at eye height in by 10 to 15 mm, the hem may keep its width. Three or four locks at hem and cheeks stand off with thin tips. Paint more light on the upper side of the locks, the master's hair is brighter and more orange in the light.
3. Face: about 12 % lighter and warmer so that it matches the chest; the dark round the eyes is make-up in the master, a thin lash line and a soft shadow in the crease; ours reads as a dark mask at play distance. Halve the shading below the cheekbones and at the sides of the face. Iris a little brighter, small highlight. The pale specks at the corners of the mouth away.
4. Head carriage: in Standing she looks down at the ground, which puts her eyes in the shadow of the fringe. Raise head and neck by 5 to 7 degrees in Standing, Walking and Fidget, constant over the clip (no new jitter); the arrow and quiver must stay clear of the hair.

Small things at the same time, only if cheap:
5. LOD2 and LOD3: gaps at the armholes, crease between the eyes. LOD outlines must follow the new hair. Film Running, Attack and Death with forced LOD1 to LOD3 and look for tears where sleeves and bodice bend (last lessons of "From the wave" in ASTRA_TIPS.md).
6. Chest skin a little less smooth.

Picture for me: review/b2_head.png with installed | new side by side in the game from the same places: play distance (as in b_ingame_day_grass_dark.png), close from the front, three-quarter and side, tier A and B; below it master and model from the front. Then wait for my word.

Answers:
- Binding approved as proposed: run Running, strides 1.35 / 2.25, impact 1.0 for all three, glow_scale 0.4, scale and sockets as they are. mm6_arc1_bow.glb and mm6_arc1_arrow.glb stay byte for byte unchanged, a Xeen row uses them.
- Flaws you listed under clothes, and all those accepted at STOP A, stay accepted.
- Server and task outputs: noted, thank you for saying so. Only on_server.sh from now on.

## 2026-12-23T06:37 message

Archer woman: head accepted. INSTALL, after one last touch of paint.

The helmet is gone, the hair glows, the face is free and light. Close up the installed one with her torn chest and blurred collar has no chance any more.

The one touch, paint only, no picture to me before the install: at play distance she now looks angry, not severe. The brows fall steeply to the nose and are heavy; in the master they are thin, nearly level and rise only gently outward.
- Brows: inner ends about 2 to 3 mm higher, a third thinner, the arch over the outer third; no frown shadow between them.
- Outer corners of the eyes: the rest of the shade lighter, lash line thin.
- Mouth: lips a little fuller and rosier, corners not drawn down. Cheeks a breath of warmth.
Compare before and after at play distance and close up, tiers A and B. If the result is not clearly better, keep the present paint and say so. LODs follow.

Install:
- Back up the installed mm6_arc1.glb (assets_source and the cooked copies with their textures) and your three rows to work/before_install/, and verify the copies before anything is replaced.
- mm6_arc1.glb through tools/install_model.py (heavy3.sh 8). Never copy into assets_dev. mm6_arc1_bow.glb and mm6_arc1_arrow.glb stay byte for byte unchanged.
- Rows BArcher A, B, C in MM6's actors.yml with the approved binding (Running, 1.35 / 2.25, impact 1.0, glow_scale 0.4) through opus_wave/shared.sh: read fresh, only your rows, temp file and rename. Then compare the PARSED rows with the backup (mm6_lch_opus/scripts/alias_check.py shows how), Xeen included.
- build/game/openyamm --headless-validate-actor-models --all-worlds.
- One game run on the installed files, HUD off: close, back, walk, one real shot at the party with the arrow leaving the bow, death, all three tiers, one dark place; also Running and Attack from the SIDE with forced LOD2 and LOD3, your films show only the front. One picture old | new from the same places and light: review/installed_old_new.png.
- The comment above the rows names the old Codex project; let it name yours.
- Your row in astra_prompts/README.md, README.md, HANDOFF.md, two or three lessons under "From the wave" in ASTRA_TIPS.md, shared files through shared.sh. No source clip names in tracked files.
- No git add or commit, no C++ build.

Accepted as they are: see-through of LOD2 and LOD3, broad locks, hair contact in shot and corpse, smooth new forehead, spiky fingers on the far LODs.
Report what was installed, triangles and see-through per LOD, validation, backup, pictures, and what is still not good.

## 2026-12-23T07:07 message

Archer woman: installed state accepted, with one repair. Thank you for the side films: the holes under the raised arm on LOD2 and LOD3 are not the scattered rays I had accepted. She raises that arm at every shot, and one sees the landscape through her shoulder.

1. LOD2 and LOD3, both shoulders: armhole, sleeve, frill and upper arm as one connected piece, closed in every frame of Attack and Cast (arm to the quiver, draw, release). LOD0 is closed there: take its rings and columns, or LOD1's parts, instead of the builder's collapse; close the arm inside the frill with a cap. LOD2 may go to 3,500 triangles, LOD3 to 2,000. `mm8_m428_opus/scripts/build_far.py` and the last lessons in ASTRA_TIPS.md show the way.
2. Brows about 20 % darker, same shape: at play distance they are now too faint. No other change of the face.
3. The bluish line at the lower edge of the armhole on LOD0 only if it is a matter of texels.
4. Gates (check_glb.py, see_through.py on every LOD, gait_gate.py). Backup of the now installed file to work/before_install_2/ (work/before_install/ stays untouched), tools/install_model.py through heavy3.sh 8, cooked_check.py, validation of all worlds, cooked_check.py again. No actors.yml is touched.
5. One picture: Attack from the side and from obliquely behind, LOD1, LOD2, LOD3 before | after, four frames each, and once at the real size of LOD2 and LOD3: review/lod_fix_before_after.png.
No git add or commit, no C++ build. Report in a few lines.


---

USER FEEDBACK on the archer woman's head (2026-12-23): he finds the previous head prettier although it was simpler. Finish the running arm repair as a candidate, but do not install it yet: the head comes into the same install.

His words: "archer woman the previous head was prettier even tho it was simpler?" Picture: mm6_arc1_opus/feedback/user_20261223_head_old_new.png. I put both side by side and agree. Why, with references_hd/01_front.png as the measure:
- Brows thin and pale; the old ones are dark, fuller and gently arched. The old eyes have a dark lash line and shadow; ours are pale, wide open and look startled.
- Fringe: a short straight saw edge high on the forehead, like cut paper. The old one is a soft centre part with a smooth curve; the master has long, uneven, soft strands falling to the brows and thinning out.
- Hair is flat at the crown and orange; old and master are fuller and a deeper red. The face is long, with a hard jaw and a tired mouth; the old one is a softer oval with fuller lips.
- She looks down in Standing; the old one looks straight ahead.

Wanted: a pretty, confident young woman, as in the master and at least as pretty as the old head.
1. Face shape: softer jaw and chin, slightly shorter lower face, fuller lips with a calm mouth, eyes a little less open with a clear upper lid. Move vertices, keep the UVs if you can.
2. Paint: brows dark auburn and arched, dark upper lash line and soft eye shadow, a little colour on lips and cheeks; no baked frown. Native tier colours stay valid.
3. Hair: more volume at crown and sides, deeper red after the native palette, and a new fringe: longer soft strands of uneven length to just above the brows, or the old soft centre part, whichever looks better. No saw teeth from any side.
4. Head level: gaze straight ahead in Standing, Walking and Running.
5. LOD1-3 get the same face; then hair against sleeve, arrows and bow string on every frame again.
You may use Codex pictures for the face, and Meshy within what is left of your 60 credits. Show me an untextured and a painted head early (front, three-quarter, side, beside old head and master, same size and light) BEFORE you redo the far versions; I want the face right first. Include one picture at play distance.

Compare in the viewer page, old left and new right: http://127.0.0.1:8912/level_generation/creatures/opus_wave/viewer/index.html#mm6_arc1 (pictures of your own: `node opus_wave/viewer/shots.mjs <out> mm6_arc1 1100x900 <json>`; it reads the installed source GLB, so for a candidate use your own tools). Measure with opus_wave/sway.py (sideways travel and feet) and opus_wave/arms.py (hands).
Work as before: opus_wave/ASTRA_TIPS.md binds, on_server.sh / heavy3.sh, no commits, no git add, never clean work/, source clip names only in git-ignored files. Back up the installed files first. Do NOT install: report with picture paths and numbers, and wait for my answer.


---

HEAD MOVEMENT (user, 2026-12-23). Read opus_wave/HEAD_BOB.md (limits, method, report). Your numbers: ADDED to your running order, after the face: Running has a head tilt of 14 degrees (limit 7). Walking is fine.


---

User, 23 Dec: "the hair could stay similar to the original one, doesnt need to be detailed mesh imo - but up to you." Lead: old hairstyle (smooth rounded bob, middle parting, no fringe, deep red) as one simple closed shell; strands in texture and normal map. Head pictures old / installed / candidate to the lead first.


---

Lead, 23 Dec, on head_c2: HAIR ACCEPTED (shape, colour, parting). FACE: one softening round before LOD1-3, UVs stay.
She reads as 40 and stern; the old head reads as 25 and pretty. Wanted, in this order:
1. Paint: remove the folds from nose to mouth, the shadows under the cheekbones, at the jowls and under the eyes, and the
   mottling on the chin. Even, smooth young skin with a light blush (keep fine skin detail, no wax).
2. Eyes: smoky dark liner and lashes all round as on the old head, slightly larger eyes, irises darker grey-green, upper
   lid touching the iris. Remove the dark ticks on the lids.
3. Shape: fuller cheeks, narrower and softer jaw and chin, nose a little shorter and narrower at the tip.
4. Mouth: even lip line, corners very slightly up, rose colour as now.
5. Brows: keep the colour, thinner at the outer end, a little higher and less straight.
6. Hair paint only: thinner, less contrasting strands (no wood grain), parting line softer and not black.
Judge it in the game at conversation distance beside the old head, front and three-quarter. If she is as pretty as the old
one or prettier there, go on by yourself: LOD1-3, all open gates (hair against sleeve, arrows, string, choker on every
frame; see-through; gait), then stop with the pictures before the install. If not after two tries, stop and show me.
actors.yml has changed today (glow_effect rows): keep those keys, edit only your own values on the live file.


---

Lead, 23 Dec: head_c5 ACCEPTED, install approved (model only).
