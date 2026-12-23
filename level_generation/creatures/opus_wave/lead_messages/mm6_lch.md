# mm6_lch: the task and every message from the lead, oldest first (UTC)

Copied word for word from the session of 2026-12-22. A later message overrides an earlier one.

## 2026-12-22T14:55 TASK Rebuild MM6 lich

Repository: /home/pjasicek/github/OpenYAMM. First read level_generation/creatures/opus_wave/BRIEF.md completely and follow it; it is your contract (rules, order of work, attack and motion check, paint, two stops where you report to me and end your turn).

Your character: the MM6 LICH `mm6_lch`. Prompt file: level_generation/creatures/astra_prompts/mm6/D01_mm6_lch.md (ids there). Your project folder: level_generation/creatures/mm6_lch_opus/.

Why him: four spawn maps, and one of the most feared monsters of MM6. Weak today: thin bones in oversized red boots; he looks clownish. Goal: a menacing crowned undead sorcerer that is still clearly the MM6 sprite: real skull and bones with volume and dried sinew, torn robe or tabard remains, breastplate and bracers of old metal, boots in proportion and darker leather. Read what the sprite really shows before you decide; keep its design and colours, only make it frightening instead of funny. Related work to study: mm6_ske (how the skeleton's separate bones were rigged) and mm7_m270 (the MM7 lich).

Rig and clips: LoMM LICH, whole set (claude_shared/anim_library/donors/lomm/LICH.yml), empty-handed like him: left-hand throw, claw swipe, two-handed smash, two deaths; lomm/LICHKING taunt and (a death clip) beside it. The melee attacks are complete in LoMM and cut short in MM9, so take the LoMM ones. Rigid bones: no bending bone meshes. Full trajectory check for both claws and for the casting hand; torn cloth against the legs on every frame.

Go on until STOP A, then report.

## 2026-12-22T14:56 message

Eight heavy jobs may now run at once (opus_wave/heavy3.sh is updated), so work in parallel wherever parts are independent.
Memory is what is short: ask for 6 GB for renders and modelling, 8 to 12 for cloth and bakes, at most 6 threads per Blender. The user wants as much finished today as possible; quality gates stay the same. No reply needed.

## 2026-12-22T15:57 message

New rule before you freeze UVs: close every opening behind its lining (boot tops, breastplate edges, bracers, torn robe, eye sockets and jaw); the user saw the ground through the pirate's cuff.
The game draws front faces only; Blender pictures hide the fault. See "Look into every opening" in opus_wave/BRIEF.md. Test: mm8_m412_opus/scripts/see_through.py on any GLB; ring example: plug.py there. If your UVs are already frozen, add the ring on a free atlas spot as plug.py does. Report the numbers at your next stop. No reply needed.

## 2026-12-22T16:04 message

A second machine now takes Blender renders and bakes: opus_wave/server_blender.sh (read its header, and "Second machine" in BRIEF.md).
It has one slot for all agents and was about three times faster than here under load. Try it first; exit code 75 means busy, then use heavy3.sh. Not for MPFB, LOD builds or the game. No reply needed.

## 2026-12-22T18:45 message

STOP A, lich: passed. Skull, claws, donor clips and the smash are good, and the proportions agree with the sprite (belt, knee and boot top sit within about 1-2 % of body height). Do the repairs below, check them against your own pictures, then freeze the UVs and go on to bake and paint without another round. Next stop is STOP B.

Before the freeze (geometry, the bake will not hide it):
1. Skull in profile and three-quarter, game mesh: the jaw branch and the cheek arch are torn into splinters with gaps, and the back of the jaw is too thin. Rebuild these two pieces by hand as clean closed bars; take triangles from belt, bracers or sleeves. The skull base should reach the neck vertebrae, now they float behind it.
2. Shoulder wings: in the sprite they are broad, nearly square and rise to a point well outside the arm; yours are small and droop. With the narrow waist they make his outline. Widen and lift them, then rerun the arm contacts for Attack and Death.
3. Cuirass: the game mesh is a smooth barrel. Give chest muscles, waist and the V shape real form in the mesh; the stomach relief can stay in the normal map.
4. Armhole: with an arm raised (Swipe, Attack and Death from the side) a black hole with a jagged edge opens in the plate under the arm. One clean round edge with thickness, and behind it something to see: dark ribs or torn cloth, no empty black.
5. Boots: the feet look like socks. Sole edge, toe cap and ragged turned cuff in the outline, as in the sprite; dark chocolate, not red ("clownish red boots" is why he was picked).
6. Loincloth: in the clips it spreads over both thighs like an apron. Keep it narrow and let it swing between the legs, so that the bare thigh bones stay visible; ragged ends of unequal length. That should also cure the 15.5 mm in Running.
7. Tines: thinner towards the tip, a smooth curve without the kink in the inner pair.
8. Shins inside the boot tops: close the 54 rays, and look into boots, bracers and collar in the game at STOP B.

Can wait for the clips pass: the joints over 35 degrees per frame. 36-40 on a fast claw is acceptable if the film shows no snap; look at Hit.

Your questions:
- Gash at the ribs: keep it, with a bent metal edge and bone behind it, so that it does not read as a hole in the mesh.
- Swipe as second melee attack: only if the binding already offers a second clip for one slot. No engine change. Otherwise leave it out of the GLB.
- attack_ranged plays the melee clip today; bind Cast for it if the release at 0.733 s and the palm socket fit, and list it for the regression case. Keep the engine burn at death as it is; check that it still fits the new Death clip.

Paint: aged bone with brown in every recess, not cream plastic; lilac-grey steel with rust and the copper bat front and back; near-black wings; worn gold; embers brightest of all and visible in profile through the socket. Tiers as in your README (steel, green, red only on bracers, rims and gems).

At STOP B show: in-game shots of all three tiers beside the installed model, on grass and in a dark place; skull from four sides and hands close up; Attack, Cast and Death strips from the final GLB; see_through.py on every LOD; gait_gate.py.

## 2026-12-22T18:51 message

Lich: points from three Astra reviews, in addition to my repair list. Read opus_wave/ASTRA_TIPS.md (binding).
1. The wind-up plays 1.53 times faster in the game (tip 8): shorten the preparation of the smash a little, the raised arms must still read.
2. Cast: check the visible palm and the release socket together at the release frame.
3. A dark patch in the lower cuirass: is that only the gash, or also turned faces? opus_wave/check_glb.py and a culled close-up will tell.
4. The copper-red bat front and back must come back clearly in the paint.

## 2026-12-22T19:59 message

The user pauses the whole wave: stop work and write your handoff now. Read /home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/PAUSE.md and follow it, then end your turn.

## 2026-12-23T01:29 message

Lich, STOP B: approved, you may install after the short list. He is the biggest step of the wave: a real skull with embers that carry in the dark, square wings, a muscled rusty cuirass with the bat, claws, boots that nobody will call clownish. Paint, tiers, LOD0, LOD1, Attack, Cast and binding are final apart from the points below. Good find with the unmirrored sleeve.

Short list, no further round needed:
1. LOD2 and LOD3, skull (B_lods_game.png, lower row): the teeth are gone and the jaw hangs on black bars with the background showing through; LOD2 is still seen at a size where the face reads. Close the mouth on both: one strip of teeth above and below with the texture of LOD0's teeth, behind it a dark closed face; jaw branch as one closed bar. Head gets its own budget; LOD2 may grow to 3,000, LOD3 to 1,800.
2. LOD3: hips and thighs become threads and the shins break into pieces. Two closed bars per leg, thicker than the real bone.
3. Death, about frames 4 to 9 of the strip: he hangs in the air on the toe tips, then the hips come down before the knees and the boots fly up high; in the game it looks like a dive. Lower the root so that knees or boots carry him until the chest lands, and damp the kick of the legs by about half. Corpse as it is.
4. Release of the Cast: one looks through the raised sleeve into nothing. Give the armhole and the sleeve top a closed dark inner face (the plug idea, no new texture needed if a dark spot of the atlas serves).
5. Leg sinews: let the thin ends run into the bone instead of ending as free spikes, if it takes only vertex moves.
Then check_glb.py, see_through.py on every LOD of the final file, gait_gate.py, stretch in the Death.

Install:
- Back up the installed mm6_lch.glb (assets_source and the cooked copies with their textures), your three rows in MM6 and three in Xeen and the lines in assets_dev/worlds/xeen/source/monsters.yml to work/before_install/, and verify the copies before anything is replaced.
- mm6_lch.glb through tools/install_model.py (heavy3.sh 8). Never copy into assets_dev.
- Bindings through opus_wave/shared.sh: read fresh, only your rows, temp file and rename, diff against the backup. Another agent changes two other Xeen rows (Nathan and Sky) tonight: never write back an older copy. The Xeen source file must say the same as its actors.yml; if a generator writes the rows, run it and look at the diff instead of editing by hand.
- build/game/openyamm --headless-validate-actor-models --all-worlds.
- One game run on the installed files, HUD off: close, back, attack, cast, dead, all three tiers, and one lich in Xeen. One picture old | new from the same places and light: review/installed_old_new.png.
- Your row in astra_prompts/README.md, README.md, HANDOFF.md, two or three lessons under "From the wave" in ASTRA_TIPS.md (the unmirrored sculpt is one), shared files through shared.sh. No source clip names in tracked files.
- No git add or commit, no C++ build.

Accepted as they are: dark niche in the armhole of the cuirass, knees and chest of the corpse, gem spot from LOD1, weak texels on top.
Report what was installed, triangles and see-through per LOD, validation, backup, pictures, and what is still not good.

## 2026-12-23T05:32 message

You are accepted as installed. One last check, because three robed characters of the wave had a fault that nobody saw before the install.

The shared LOD builder reduces cloth, lining and what lies below separately and only in the rest pose. As soon as the cloth bends, the layers drift apart: dark dashes and tears on LOD1 to LOD3 while LOD0 is clean. Pictures: mm7_m274_opus/review/lod_fix_before_after.png.
1. Read the lessons on it at the end of "From the wave" in ASTRA_TIPS.md (Cleric of the Moon, sorcerer, dark elf man).
2. Film a frozen frame of the fastest gait you bind, of Attack and of Death in the game with forced LOD0 to LOD3, front and side, HUD off. Put them in one picture: review/lod_bend_check.png.
3. Clean, or only specks that nobody sees at the distance of that LOD: report the picture, nothing else to do.
4. Torn: rebuild the parts concerned on LOD1 to LOD3 the way mm7_m274_opus did (read only, never write in that folder). LOD0, textures, clips and bindings do not change. Budgets LOD1 6,600 (or what you have, if more), LOD2 3,500, LOD3 1,800. Then check_glb.py, see_through.py on every LOD, gait_gate.py.
5. Better than before: verified backup of the now installed file into work/before_install_2/ (work/before_install/ stays untouched, it holds the original), install the model through tools/install_model.py (heavy3.sh 8), validation of all worlds, one game run, picture review/lod_fix_before_after.png. No actors.yml is touched.
No git add or commit, no C++ build. Report in a few lines.


---

HEAD MOVEMENT (user, 2026-12-23). Read opus_wave/HEAD_BOB.md (limits, method, report). Your numbers: Walking: up 8.0 (about 13 cm), side 6.7, tilt 7, uneven left and right. A limp or a drag is welcome for a lich, but at most 4.5 up and 4.5 sideways. Running is fine.


---

Head movement accepted 23 Dec. Knees too bent: lift the toe of the swinging boot instead of the hips, hips up about 3 cm, standing leg at most 45-50 degrees; then install (approved, model only) if all gates pass.
