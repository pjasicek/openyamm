# mm8_lizardman_peasant: the task and every message from the lead, oldest first (UTC)

Copied word for word from the session of 2026-12-22. A later message overrides an earlier one.

## 2026-12-22T14:54 TASK Rebuild MM8 lizardman villager

Repository: /home/pjasicek/github/OpenYAMM. First read level_generation/creatures/opus_wave/BRIEF.md completely and follow it; it is your contract (rules, order of work, attack and motion check, paint, two stops where you report to me and end your turn).

Your character: the MM8 LIZARDMAN VILLAGER `mm8_lizardman_peasant`. Prompt file: level_generation/creatures/astra_prompts/mm8/D01_mm8_lizardman_peasant.md (ids there). Your project folder: level_generation/creatures/mm8_lizardman_peasant_opus/.

Why him: 51 placed by hand in the first town, the first people a player sees in MM8. Weak today: simple body, rough cloth edges, and his attack is bound to the walk. Goal: a believable reptile (scales that follow the body, head crest or fins, eyes, claws, tail if the sprite has one) in good clothes.

Rig and clips: LoMM LIZARDWARRIOR, whole set (claude_shared/anim_library/donors/lomm/LIZARDWARRIOR.yml), (an attack clip) or (an attack clip) as the missing blow; compare mm9/LIZARDORC. He is not a human: take the proportions from the sprite and masters, and audition the clips on a proxy of his body first. If he holds nothing in the sprite, the blow must work as a claw or fist strike.

Go on until STOP A, then report.

## 2026-12-22T14:56 message

Eight heavy jobs may now run at once (opus_wave/heavy3.sh is updated), so work in parallel wherever parts are independent.
Memory is what is short: ask for 6 GB for renders and modelling, 8 to 12 for cloth and bakes, at most 6 threads per Blender. The user wants as much finished today as possible; quality gates stay the same. No reply needed.

## 2026-12-22T15:57 message

New rule before you freeze UVs: close every opening behind its lining (sleeves, collar, hem, torn cloth edges); the user saw the ground through the pirate's cuff.
The game draws front faces only; Blender pictures hide the fault. See "Look into every opening" in opus_wave/BRIEF.md. Test: mm8_m412_opus/scripts/see_through.py on any GLB; ring example: plug.py there. If your UVs are already frozen, add the ring on a free atlas spot as plug.py does. Report the numbers at your next stop. No reply needed.

## 2026-12-22T16:04 message

A second machine now takes Blender renders and bakes: opus_wave/server_blender.sh (read its header, and "Second machine" in BRIEF.md).
It has one slot for all agents and was about three times faster than here under load. Try it first; exit code 75 means busy, then use heavy3.sh. Not for MPFB, LOD builds or the game. No reply needed.

## 2026-12-22T17:30 message

/tmp is at its quota: keep temporary files in your project's work/tmp/ from now on, not in /tmp or the shared scratchpad, and set TMPDIR there in your scripts. "Disk quota exceeded" is that, not your work; check that your last outputs are complete. Delete nothing in /tmp that you did not create. No answer needed, go on.

## 2026-12-22T17:35 message

STOP A review of the lizardman villager: passed, the best clay so far. Do the small fixes below, look at them yourself at full size, then freeze the UVs and go on to the paint without another stop. Next stop is STOP B.

I read turnaround, head, hands, Attack, Death and gaits beside the native views.

Your questions:
1. Yes, after the fixes.
2. The GOBLIN claw rake is accepted: clear arc, open mouth, good reach. Keeping the installed gaits is right, the user asked for them.
3. Feather tips 22 mm under the floor at rest are fine. The skirt hem may dip for the few frames of the fall, but at rest hem and apron lie on the floor, not in it, and the leg does not cut the skirt.

Shape fixes BEFORE the freeze:
1. Head. The game mesh is lumpy round the eye and has no brow. The sprite has a heavy brow ridge running from the nostril over the eye to the fin, a deep-set small eye under it, and full cheeks behind the mouth. Model ridge and socket cleanly; no dents.
2. Fins. Slightly larger and swept further back, as in the sprite, with 3-4 clear ribs that carry the outline; now the membrane looks crumpled.
3. Scarf. One smooth ring in the game mesh; the sprite shows several wound strands. Give it 3-4 rolls in the outline.
4. Finger ends: the claw sits in a square-cut stump. Round the fingertip and let the claw grow out of it. Same on the toes; in the sprite the toe claws are big and pale.
5. Feather cuffs on the legs: a few more, overlapping, of uneven length, with some dark ones; no gaps to the leg seen from above.

Clip fixes, may run in parallel with the paint (mesh and weights no longer change then):
6. Apron. In Run and Sprint it stands out in front like a board, and in Death it sticks up in the air. It is cloth: let it bend over the thigh with at least three bones in length, fall back, and lie on the body or the floor when he is dead.
7. Run and Sprint: the thigh through skirt and apron; the left fin off the scarf.

Paint: wet, living scales with small and large plates, paler belly and throat, darker back, worn weave on tunic and scarf, real feathers with a quill, scratched brass rings. The user's word for the old one was rough: keep it crisp, no noise. All tiers from the native palettes (green, violet and so on), skin colour as in each sprite.

At STOP B show: in-game shots of all tiers beside the installed model, head close up, hand close up, Attack strip and Run strip from the final GLB, see_through.py on every LOD, gait_gate.py.

## 2026-12-22T18:46 message

Lizardman: your colour mask can come out empty, check it before you build the tiers. compose.py keeps the mask as RGBA with alpha 0 and downsamples it; an Astra reviewer reproduced that Pillow then wipes both dye channels, because it weights colour by alpha when it resizes. Write it with claude_shared/region_variants.py write_mask() (or resize each channel on its own), refill the gutters at the final size, reopen the saved file and print the coverage of each channel. The skin must not be in the mask, garment and trim must stay separate, and all three tiers must differ in the exported GLB. The sorcerer's agent hit the same bug and solved it, see mm7_m274_opus/scripts/compose.py. Second point from the same review: 13 of the 16 % scattered chart area of your body comes from the fringe; look at the fringe at a distance in the game (small texture levels) before you freeze anything final. More review tips come later in one message.

## 2026-12-22T18:51 message

Lizardman: rest of the Astra reviews; scales and membranes are praised. Read opus_wave/ASTRA_TIPS.md (binding).
1. The amber eyes are tiny and dark: brighten them, they must be found at game distance.
2. Separate the pale feathers clearly from the checked apron in brightness.
3. The sprite is hunched with the neck pushed forward, yours stands upright: compare once more side by side and lower the neck in the stand if it is so.
4. Running: fin against the scarf; Death: the skirt.
5. After every export opus_wave/check_glb.py; use opus_wave/see_through.py instead of your copy.

## 2026-12-22T19:59 message

The user pauses the whole wave: stop work and write your handoff now. Read /home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/PAUSE.md and follow it, then end your turn.

## 2026-12-23T00:02 message

Lizardman villager, STOP B: approved, you may install. He is clearly better than the installed model: real scales, a head with brow and amber eyes, wound scarf, woven tunic, and the claw rake reads from the front. LOD0 and LOD1, paint, tiers and all clips are final; do not touch them.

Fix first on LOD2 and LOD3 only, no further round needed (b_ingame_lods.png):
1. The rope belt breaks into pale scraps and the white trim of the tunic disappears. Give the belt its own small budget as one closed band with the belt colour read only from the belt; the trim may live in the texture of the tunic.
2. The ends of the fingers are dark stumps. Give each hand three or four cone claws (3 triangles each) in the pale claw colour, as you have on the feet.
3. LOD3 see-through .9 % is too much, whatever its place: full lining twins for the leg fringes, or make each fringe a closed cone. Target under .1 % on LOD2 and LOD3.
LOD2 may go to 3,500 triangles, LOD3 to 2,000. Then check_glb.py, see_through.py, and look at both LODs enlarged in the game, all parts, not only the ones you changed. If one of the three cannot be reached without making something else worse, stop and tell me instead of installing.

Install:
- Back up the installed GLB (assets_source and the cooked copies with their textures) and the rows of every actors.yml that uses the model (MM8, and Xeen if it does; also check assets_dev/engine/layers) to work/before_install/, and verify the copies before anything is replaced.
- Accepted GLB through tools/install_model.py (heavy3.sh 8). Never copy into assets_dev.
- actors.yml through opus_wave/shared.sh: read fresh, change only your own rows, temp file and rename, then diff against the backup; other agents edit the same files.
- build/game/openyamm --headless-validate-actor-models --all-worlds, then one game run on the installed files, not the candidate mount, HUD off (`render hud off`): close, attack, dead, all three tiers. One picture old | new from the same places and light: review/installed_old_new.png.
- Your row in astra_prompts/README.md (through shared.sh), README.md, HANDOFF.md, and two or three lessons for others under "From the wave" in ASTRA_TIPS.md.
- No git add or commit, no C++ build.

Accepted as they are: fin edges resting on the scarf, calves touching in one Run frame, 17 mm under the floor in the fall, the slightly arched apron of the corpse, weak paint on heels and armholes.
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

HEAD MOVEMENT (user, 2026-12-23). Read opus_wave/HEAD_BOB.md (limits, method, report). Your numbers: Walk: up 5.4, side 6.8, FOUR rises per cycle with a jerk of 4.5 % (about 7 cm) within 1/16 of the cycle; the user named this one. Sprint: up 6.9, side 14.4, jerky (1.4). Run: tilt 9, four small rises. The old model has the same jerk in Walk, so look at the donor clip and at foot/floor corrections. Head against chest moves 4.2 cm sideways.


---

Head movement accepted 23 Dec, install approved (model only, actors.yml untouched), then cooked_check.py.
