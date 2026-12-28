# mm7_7m452, rebuilt by Astra under lead E (started 2026-12-26)

Brief [astra_prompts/mm7/B06_mm7_7m452.md](../astra_prompts/mm7/B06_mm7_7m452.md). Task and reviews [lead_messages/mm7_7m452.md](../opus_wave/lead_messages/mm7_7m452.md). Rules [BATCH5_NOTES.md](../opus_wave/BATCH5_NOTES.md).

| | |
|---|---|
| Codex session | `01a2b070-bc0e-76d1-a81e-fd09b227748e` (gpt-6.3-astra, xhigh), also in `work/session_id` |
| Rounds | `lead_briefs/s<n>.md` -> `astra_run_s<n>.log`, `astra_last_message_s<n>.md`. Started with `bash level_generation/creatures/opus_wave/astra_round.sh mm7_7m452 <n> <prompt file>` |
| State | INSTALLED 28 Dec 2026 on the user's word: body 5c0ea84f with far levels, shadows and rows; old weapon files removed where new ones replace them; back-up in work/before_install |
| Last round | done 27 Dec: final candidate in `ready/` with LOD1 to LOD3, shadows, rows patch and [INSTALL.md](ready/INSTALL.md); numbers and remaining flaws in [HANDOFF.md](HANDOFF.md) |
| Installed | no. Nothing goes into `assets_dev` or `assets_source` until the user says so |
| Round | Codex rounds ended with 5, [STOP B](review/STOP_B.md). Since then Claude; `ready/` holds the Claude candidate |

Preserve Goblin, Sword, B_Spine, B_Neck, B_Head, 30°/15° (approved 27 Dec) and all seven old roles. Add Attack for both sets of nine. IDs 439–447 have physical melee only. Handedness is resolved by the native gait and hit. The left stays on the butt, the right supports the shaft in the guard. Use 7m452xa0 for the corpse. Keep the pointed ears small, the neck thick and the native chest and back exposed. The bitmap shows pale studs. The master made them brass. History calls for particular attention to heel strike, head bob and shaft against thigh on the fall.

The earlier game pictures are in `review/ingame/before*/` and the enlarged bitmaps in `review/lead_native/`. The report lists each review image, the checks and the exceptions. The upper arms overlap the garment at the armpits. The full arm test still flags that overlap. Both exported hands and the blade pass the separate mesh check on every key.

## Claude round, STOP A2 (27 December 2026)

The lead's eleven corrections to the grey model, F22 to F33 in [CLAUDE_FIXES.md](CLAUDE_FIXES.md). Pictures and films: `review/claude/stop_a2/`; STOP A beside STOP A2: `review/claude/fixes/a2_*`. Where the section on STOP A below gives other numbers, these are right. No UVs, no paint, no far levels yet.

| Check (files in `work/claude/gates/`) | STOP A | STOP A2 |
|---|---|---|
| Triangles LOD0 with the billhook (limit 12,000) | 11,992 | 11,951 |
| Gate scripts (`all.txt`) | none failed | none failed, gait gate passed |
| Wrist turn per frame in Attack (limit 35°) | 49° / 48° | 29° left, 30° right |
| Upper-arm turn, largest (limit 35°) | 32° | 32° Attack, 34° Death |
| Hand speed in Attack (good blows 5.5 to 6.6 H/s) | 7.3 / 6.8 | 6.4 / 5.9 |
| Slowest tip 0.80 to 1.20 s | 0.6 H/s | 1.5 H/s |
| Hands on the wood, Attack | 0 mm | 0 left, 5 mm right |
| Shaft in the body, Attack | 5 mm in the scalp | 4 mm in the skirt |
| Arms in body or each other, all clips | 1 mm (Attack, Hit measured) | 3 mm |
| Face the victim sees at 0.70 / 0.73 / 0.77 / 0.80 s (`face_seen.py`, aim 80 %) | 94 / 98 / 100 / 89 % | **64** / 98 / 100 / 99 % |
| Head turn 45°/25°, Attack | 35 mm | 46 mm topknot in the right arm |
| Head turn **30°/15°** (proposed for this model) | not measured | 1 mm in the fleece, else 0 |
| Thigh through the cloth | 5.7 mm | 0 |
| See-through rays of 3.46 million | 7 | 9, single rays |
| Toe drag (limit 15 cm) | not measured | Walking 1 cm, Jog 2 cm |
| Lowest point of the sole | -4.1 mm | Walking -4.2, Jog -4.4 mm |

Limb widths in centimetres against the native bitmap (`limbs.py table scripts/claude/sections.json`; a reading is good to one pixel = 0.9 cm = 6 to 8 % on an arm):

| Section | View | Native bitmap | Model | Difference |
| --- | --- | --- | --- | --- |
| Neck | front | 13.9 | 14.3 | +2 % |
| Neck, nape to throat * | side | 15.1 | 14.3 | -5 % |
| Upper arm, middle | front | 13.4 | 14.5 | +9 % |
| Upper arm, lower third | front | 13.6 | 13.0 | -5 % |
| Upper arm, middle | side | 14.3 | 15.8 | +10 % |
| Upper arm, lower third | side | 14.1 | 15.4 | +9 % |
| Forearm, before the bracer | side | 11.2 | 10.9 | -3 % |
| Bracer, middle | front | 13.1 | 12.0 | -9 % |
| Thigh, upper | side | 30.2 | 28.2 | -7 % |
| Thigh, upper | front | 20.3 | 18.6 | -8 % |
| Thigh, middle | front | 17.5 | 17.5 | +0 % |
| Knee | front | 12.9 | 13.2 | +2 % |
| Below the knee | front | 11.1 | 11.2 | +1 % |
| Calf (boot) | front | 14.7 | 14.8 | +1 % |
| Calf (boot) | side | 15.6 | 16.5 | +6 % |
| Ankle (boot) | front | 8.3 | 7.8 | -6 % |
| Ankle (boot) | side | 12.0 | 10.8 | -10 % |

\* The automatic cut ends where the skin weights change, not at the outline, and gave 12.7 to 15.0 cm for the same neck. Measured by hand from nape to throat below the jaw.

Lengths below the crown, Walking frame 17 against native `wc2` (`lengths.py`, limit 2.5 cm): elbow 60.5 / 60, upper edge of the bracer 67.0 / 67, lower edge 81.2 / 81, fingertips 99.3 / 97.7.

## Claude round, STOP A (26 December 2026)

Attack, all clips and the grey shape are redone by `scripts/claude/`; UVs and paint are not touched yet. Every fault with cause, fix and rule: [CLAUDE_FIXES.md](CLAUDE_FIXES.md). How to go on: [HANDOFF.md](HANDOFF.md). The sections below this one are the history of the Codex rounds; where they disagree with this section, this one is right.

- Attack: 1.60 s, hit 0.80 s (unchanged). Two-handed axe hew from the motion library, solved on this body. Two other donors were tried on the same body: a second two-handed axe blow and a long sword.
- LOD0 11,992 triangles with the billhook (limit 12,000). No far levels in this round.
- Pictures: `review/claude/films/` (films), `review/claude/fixes/` (before and after), `review/claude/grey/` (shape beside the sprite).

### Gates of this state (`work/claude/gates/`)

| Check | Result |
|---|---|
| Triangles LOD0 | 11,992 (body 11,252, billhook 740) |
| Gait, structure, cloth, wobble, sway | no script failed, gait gate passed |
| Upper-arm turn per frame | Attack 30° left, 27° right, Death 32° (limit 35°) |
| Hand speed in Attack | 7.3 and 6.8 body heights a second (motion-trace tool; its range for good blows is 5.5 to 6.6) |
| Wrist turn per frame | **49° left, 48° right at 0.77 s, limit 35°: not met** |
| Hands on the wood | 0 mm in Attack, Standing, Fidget; left hand 0 mm in Walking, Jog, Hit |
| Contact, mesh against mesh | shaft 4.1 mm in the scalp at 0.40 s, everything else below 1 mm |
| Game's head turn of 45°/25° | 0 in Standing, Walking, Jog, Hit; Fidget 4 mm in the fleece; **Attack wind-up up to 35 mm** |
| Thigh through the cloth | 0 mm, Attack 5.7 mm at 0.47 s |
| See-through rays | **7** of 3.47 million (first model: 0) |
| Soles | -4.1 mm Walking, -4.0 mm Jog, 0 elsewhere; corpse 3.0 mm above the floor |

### Limb table against the native bitmap

Centimetres, 1 pixel of the bitmap = 0.917 cm, body height 1.697 m. Mean of left and right where both are visible. A reading is good to about one pixel.

| Place (height) | Sprite front | Before | Now | Sprite side | Now |
|---|---|---|---|---|---|
| Neck (1.48 / 1.46 m) | 14.1 | | 13.1 (-7 %) | 12.9 | 12.1 (-6 %) |
| Upper arm (1.20 m) | 13.7 | | 13.5 (-1 %) | 13.9 | 14.1 (+1 %) |
| Upper arm above the elbow (1.14 m) | 13.4 | | 12.9 (-4 %) | | |
| Elbow, across the hanging arm (1.08 m) | | | | 11.2 | 10.5 (-6 %) |
| Forearm below the elbow, across | | | | 11.4 | 12.4 (+9 %) |
| Wrist with bracer | 10.5 | | 9.9 (-6 %) | | |
| Thigh (0.68 m) | 19.8 | 19.4 | 18.8 (-5 %) | 28.3 | 27.6 (-2 %) |
| Thigh (0.62 m) | 17.8 | 19.7 (+11 %) | 18.2 (+2 %) | 29.1 | 28.5 (-2 %) |
| Above the knee (0.56 m) | 16.8 | 16.8 | 16.5 (-2 %) | | |
| Knee (0.50 m) | 13.7 | 14.3 | 14.1 (+3 %) | 29.1 | 27.3 (-6 %) |
| Below the knee (0.44 m) | 11.5 | 12.3 | 11.9 (+3 %) | 14.6 | 14.7 (+1 %) |
| Calf, top of the boot (0.32 m) | 14.4 | 16.1 (+11 %) | 15.2 (+5 %) | | |
| Boot shaft (0.26 m) | 15.0 | 13.4 (-11 %) | 14.6 (-3 %) | 16.4 | 15.8 (-4 %) |
| Boot shaft (0.20 m) | 12.0 | 9.8 (-19 %) | 12.0 | 12.3 | 12.9 (+5 %) |
| Ankle (0.14 m) | 8.6 | 8.9 | 8.4 (-2 %) | 11.4 | 11.0 (-4 %) |

In the side view both legs overlap at thigh and knee, so those rows are the width of both together (at 0.44 m half of both).

### Lengths against the native bitmap

Centimetres below the crown, walk phase with the hanging arm (`wc2` against Walking frame 17). Tolerance 1.5 % of body height = 2.5 cm.

| | Sprite | Before | Now |
|---|---|---|---|
| Elbow | 60 | 66.8 | 60.6 |
| Wrist (lower edge of the bracer) | 81 | 92.5 | 82.1 |
| Fingertips | 97.7 | 106.5 (closed fist) | 99.6 |
| Upper edge of the bracer | 67 | 76.4 | 67.9 |

Knee and ankle were within 2 cm before and are unchanged.

## History: STOP B rebuild (Codex)

The report in review/STOP_B.md lists the current checks and pictures. Use ready/ for the textured GLBs and export/ for the plain mesh. The earlier review sections below describe how the decisions evolved. Round 5 supersedes their counts, binding, hand pose, topknot and surface notes.

1. Before freezing I ran `bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/scripts/run.sh sh:precheck`. The inputs are the A4 cage, sculpt, hand and donor sources described below. Keep the 343 surviving A3 checks. The removed Binding and the reshaped Doublet are outside that comparison. I inspected the plain export against the native head outlines and full figure, the gait fist frames and both relief surfaces. The raised edge and tunic now share vertices. The skull widens above the ears. Walking and Jog bring the last index joint to 87° and the thumb across it. The relief on the doublet is about 0.63 mm. Hide has falling clumps and short creases at the ankle, with a separate sole. The lock ends in three points. I adjusted their swing after finding contact with the skull in travel.
2. The one-time layout jobs were `bl:atlas quality`. The local uv_atlas.py uses PartUV, the seam pass and sparrow. Two extra cuts along the shaft raised occupancy from 47.6% to 76.1%. Keep work/frozen.blend, work/{head,body,bill}_uv.npz and review/stop_b/checks/frozen.json together. The freeze job verifies each UV array against the bind mesh, weights and recorded digest. It refuses incompatible inputs. A motion edit needs fresh GLBs and tests. It does not need a new UV layout.
3. bake.py uses corresponding subdivided faces for tangent detail, with AO from 32 views of each high part. The face and curved lock use painted strokes in face.svg and locks.svg. brush.py renders them with system librsvg. portrait.py places them over the underlying skin and grey lock. paint.py evaluates the other detail in local coordinates at 4× per axis, filters once and extends the borders. Each material has its own colours, scale, normal and roughness. The shaft alone gets grain. The blade, ferrules, buckle and studs use the ORM blue channel with metallicFactor 1.
4. rows.py checks the native hashes, descriptors, sprite names and palette IDs. It builds the private actor lists and checks that only nine entries per list change. Red in the mask is the tunic, green the hose, blue the lock. I checked the first seven occupied rows in the five indexed standing views. Use palette slots 182–200 for hair, 151–181 for hose and 201–255 for the tunic. In particular 442 wears green hair, 443 very dark hair and 444 rust. Keep textures/7m452_ramps.json as the nine calibrated ramps. tier_ramps.py derives initial stops from the neutral maps and indexed art. Recalibrating after a brush edit can shift the midtones.
5. levels.py reduces shells individually. The panels and far knees use new closed sections. The last hands use a curved grip. The LOD3 tie merges into the lock, whose roots enter the head. transfer.py uses the same paint on the reduced surface and transfers normals. It paints in the lost eyes, studs, buckle, hem and bands at the levels where they leave the mesh. runtime.py exports variants using shared images, plus the four shadow levels of each model. FINAL selects the ready/ files for measurements and review. EXPORT selects the corresponding writer.
6. Run from this directory. The script wrappers take a lane E place when invoked alone. Use 16 GB for the bake and texture transfer, 4 GB for Blender and the final checks, local 6 GB for the game. System Python only rasterises the two small SVGs. Check each gate log even if the wrapper succeeds.

```sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/lane_e.sh server 16 bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/scripts/run.sh freeze bake
env TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/work/tmp /usr/bin/python3 -B /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/scripts/brush.py
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/lane_e.sh server 16 bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/scripts/run.sh paint rows
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/scripts/run.sh bl:levels
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/lane_e.sh server 16 env FINAL=1 EXPORT=final bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/scripts/run.sh transfer export
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/lane_e.sh server 4 env FINAL=1 EXPORT=final bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/scripts/run.sh studio colours details switch play sh:finish
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/scripts/private_game.sh old oldref new newref far day dungeon shade ai baa
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/scripts/run.sh compare game_plates
env FINAL=1 OPENBLAS_NUM_THREADS=1 /home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python -B /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/scripts/verify.py game
```

The game captures use private directory entries, replaced atomically because the other files are hard links. The actor remains stationary for the controlled clip tour. The two combat arenas leave monster animation and damage to the AI. Only in the isolated 446 fight, change Wimp to Normal to obtain pursuit. Row 14252 already fights in Rise of Baa. Neither the patch nor either GLB changes temperament. The party steps toward the stroke after it begins. Watch the traces for a hit and check the crop registration after every repeat. The tour can vary by one or more frames. Compare both GLB digests in each tour to ready/sha256.txt. Keep work/film as the one scratch directory and remove numbered captures that have been assembled into sheets.

## Plain export and motion history

All commands use the lane E wrapper. Run from this project. The rig and blade are authored in metres, Blender Z up, facing -Y. The authoring mesh has a closed upper-body cage and separate eye, garment, hair and grip sections. Material values are flat part IDs for inspection. The attachment is authored in the moving Sword frame. Its X axis goes from the left palm to the blade, Y towards the edge.

```sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/scripts/run.sh probe study bl:cage bl:palm_cage bl:sculpt shape test_hand motion export
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/scripts/run.sh settled contract bl:assemble mesh palms measure space sections corners sleeves trim skull
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/scripts/run.sh plates stance round4 cradle detail heads bl:detail_blend
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/scripts/run.sh sh:inspect
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/scripts/run.sh sh:gates
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/scripts/glance.sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/scripts/run.sh first
```

Keep the current project as the working directory. The first command rebuilds donor extracts, MPFB cage, sculpt, mesh, motion and GLBs. The second reads the GLBs for checks and work/rigged.blend. The third builds the A4 sheets and detailed surfaces. The next two rerun the visibility tests, corner pictures and motion checks. The final pair captures the private game comparison at two angles and assembles the first glance strip. Check crown and chin registration after capture because the idle phase can vary. Check the individual logs because gates.sh continues after a failure. The optional jobs testpose, film and play reproduce the earlier, longer review package. Run these before the third command if needed, since film writes the full clip sheets. Use the single job `play` to render the fixed-camera film and decode all 49 frames for inspection. Use the single job `look` to rerender head turns after the visibility check. Keep the donor keys in work/sources.json. The local rebuild also uses scripts/shape.json for MPFB and scripts/fast.c for software rendering and triangle tests. These three inputs are ignored by the level_generation Git rules. Keep them with this workspace. The script testpose reproduces the two overhead donor trials and the authored cut on the current mesh. Each hand uses one retopologised shell from the left MPFB wrist sections and metacarpal heads. The opposite hand mirrors the same shape. The thumb and four webbed roots are part of the palm. The tests check edge pairing, Euler characteristic and finger crossings. The high surface in work/detail.blend uses the bind orientation of each part. Clear the billhook object offsets for its local frame. Both plain exports in export/ are flat-colour and have no UVs. Optional seams and focus jobs give enlarged views in work/tmp for diagnosis. Sections measures 11 cross sections per arm over every exported frame and asserts they keep at least 80% of their rest width. Run shape motion export after clothes or hand edits and motion export after key edits. Re-run all checks after either. The lane sets a 4 GB ceiling and tries the bench server first. Paths in the copied scripts point here.

## Review 3 decisions

- The nape runs continuously into the vault. The corner of the jaw is below the ear. The mouth is level and the lower lip carries the volume. The broad V sits over smaller eyes. The tie, bend and uneven end of the lock follow the five outlines. `heads.py` overlays the low outline on the native bitmap and tests four widths at native resolution. Keep `detail.py` pores on the face only.
- I measured the ankle, knee, hip and shoulder pairs on sa0–4. In `motion.py` the new guard sets the left foot 190 mm forward and both knees flex. I kept the old body dimensions. The lower overall height of 1.75766 m in Standing comes from the pose. `stance.py` measures flat contacts and switches to the heel pivot as the toes lift in Death. I opened the right knee during the fall to keep the knee inside the hem. All 49 Sword matrices in Attack match A3, including the first step and return. The right foot now travels 653 mm from the new starting position.
- The right metacarpal control `B_R_FingerBase` rolls the free knuckles separately from the wrist in Walking and Jog. In the other clips it follows the hand. The wrist positions, rotations, bracers and both arm paths in the gaits match the saved A3 transforms. `round4.py` checks the thumb against the first two fingers and tests the front projection at every gait key. The whole bend in `measure.py` includes the palm after this roll, 13.02° Walking and 17.71° Jog on the right. The hand test finds no background showing through the fist in 56 front views. `round4.py` also draws the first and last thirds of Attack, Hit and Death in profile.
- The tunic pattern and soft paired muscle planes are on the detailed surface. The narrow upright loops continue down the panels. The base tunic, fleece, hems, trousers, cuffs, fingertips and weapon retain their A3 geometry.
- Keep `work/a3_signatures.json` for `settled.py`. The 344 comparisons cover all timings, Attack's Sword track, the existing hand-relative finger poses outside the gaits, unaffected world transforms in gait and Dead, garment, leg, palm and gear vertices and the separate weapon. The free fingers during travel and lock tip are excluded. The A2 record and older plates are history.
- The first glance strip uses the installed 439 and a private copy of row 440 pointing to the flat export. Both are in the same HUD-free tour with VSync. The two rows of the strip use 189 px crown to chin. For the later nine looks retain 439–447 in order, 7m452_a1 through c3, palettes 453, 454, 455, 393, 493, 494, 495, 497 and 498. Keep cloth and skin nonmetallic and reserve the metal map for metal.

## Review 2 decisions at A3

- Keep the A2 baseline in `work/a2_signatures.json`. At A3 the settled job compared the rounded joint transforms, clip times, leg and gear vertices and the exact billhook file. Only the single lock tip, Fidget arm and weapon solution, right finger releases and gait front panel tracks are outside that comparison. All 439 comparisons matched at A3. The shoulder span was 610.82 mm and standing height 1.78270 m.
- The replacement head joins the old neck at a 20-edge loop. The cheek, nasolabial fold, closed lips and low brow are in the game mesh. The lock has a small tan tie and a single end. A3 uses 11,948 triangles including both hands and hair. The separate billhook has 704. In `head.png` the rows are sa0–4, Standing 0, detailed surface, then the low silhouette on the native pixels. The projection preserves width and uses 300 px for crown to chin. The colouring identifies parts.
- Keep the tunic shallow at the chest and smooth to the belt. The dense scrolls belong to the detail surface, along with straight trouser ribs over soft folds, wavy boot tooling and the hair grooves. The front panel tilts across its width. The five earlier hem samples in outline.txt refer to A3.
- The tapered deltoid and fuller elbow share the old joints. The thumb tip lies on the index side of the loose fist. The fingers uncurl separately as the shaft exits. Fidget keeps the grip slide, brings the shaft and elbows in and cups the opposite arm. The right reach is limited throughout the fold. Review the four angles in cradle.png with cradle.txt.
- Review 2 accepts contact inside the fleece rings. The earlier A4 images are listed in review/STOP_A.md. The A2 and A3 strips, donor trials and attack film in the same folder show earlier meshes and serve as motion history.

## Motion selection

The upper two pairs of rows in `review/stop_a/auditions.png` use the LoMM warrior overhead and local RPG two-hand axe tracks respectively. They drive hand positions, separation, blade angle and shoulder turn in a common approach and exit. The LoMM take keeps the hands too close and stops short. The RPG motion delays the drop and takes the blade between his feet. The bottom pair is the accepted stroke. I keyed the grip centre, spacing, hook path, weight shift and step, then solved both elbows and wrists. The camera fits each cell to its pose. The attack GIF uses a fixed eye point and the nominal native time to contact.

| Role | Source | Decision |
|---|---|---|
| Standing | LoMM goblin | Head displacement and shoulder turn give a small shift without moving either shoe |
| Walking | LoMM goblin | Ankle swing and shoulder counterturn fit the alternating low carry |
| Jog | LoMM goblin | Faster kick, 20° forward pitch and a high pumping free arm, timed to measured travel |
| Fidget | LoMM goblin and hand keys | Keep the small head accent and keep the haft near vertical between the folded arms with the butt at the belt and fingers against the opposite upper arm |
| Attack | Authored after LoMM and local RPG two-hand trials | Keep the high right elbow and back-loaded stroke, land the hook straight ahead with a long step and a low exit |
| Hit | LoMM goblin and hand keys | Head and shoulder recoil, knee drop, bend right and back then forward |
| Death | LoMM goblin and hand keys | Keep the backwards head drop. Key the left arm lift, short throw, left kick and twisted landing |
| Dead | Held final Death pose | Same floor, hair and billhook transforms |

The 68-joint rig includes a hinge and twist joint per forearm. The skin ends under the cuff. The wrist follows the bracer into the palm. In guard, the left hand grips the butt and the right palm supports the shaft. Only the free hand curls during travel. The closed grip test compares the left finger vertices in hand space against Standing. It also checks for opposite hand and foot leads in both gaits. The lateral target for the carrying elbow is 305 mm from centre with an 11 mm swing. The landing test checks both hands, a stud, the sole, hair and billhook within 1 mm of the floor. The four split panels have four extra joints at the corners, so the two sides over each thigh can lift independently. The topknot sweeps aside on landing.

## Review 1 decisions

The reduced mesh carries the chest, belly, spine, neck, elbow and calf forms. The separate detail surface adds narrow loops, folds, ribs, wool, boot tooling and face lines. Fleece follows the clavicle and part of the upper arm. Lower armpit skin stays with the ribs through the high lift. At Review 1 the binding and buckle had separate geometry. Round 5 joined the lip to the tunic. The two bands span the blade root and the shaft tapers from an 86 mm butt to 64 mm across both grips. The plain export keeps the untextured mesh for comparison.

I kept the high right elbow and low left finish requested in Review 1. In Attack the older world X check measures inward travel of 9.96 cm left and 5.32 cm right. The right elbow stays outside its joint along the line of the turning shoulders. The left comes inside on the return. scripts/measure.py checks both axes in motion.txt. Both hands grip the billhook throughout the stroke.

The two weapon hands are solved in the same frame and slide along its X axis. No donor wrist is used. Gaits loop in stride and both feet have a flight phase in Jog. Standing, Attack, Hit and Fidget share the guard. Death lands in Dead. The weapon and corpse share the floor on the left. The arm test flags contact at the fitted sleeve openings. Check the actual edges in `socket.txt` alongside the shoulder and armhole pictures. See `cradle.txt` for the two fold gaps, `head.txt` for head scale and normals in Death, `clearance.txt` for the strike and `turns.txt` for all look corners. Keep the 45°/25° limits while these tests pass.

## Regression case for the lead

The MM6 to MM8 binding sweep covers the installed binding. The local offline regression check is scripts/contract.py. It reads both tables without editing them. Both lists use Goblin, B_Spine, B_Neck, B_Head, two look limits of 45° yaw and 25° pitch, Sword, scale 107.79 and z offset 0. Body file mm7_7m452.glb. Change the attachment path to mm7_7m452_billhook_astra.glb only for these rows. The old hook is shared.

| Clip | Seconds | Event |
|---|---:|---|
| Standing | 3.2 | Guard with both hands |
| Walking | 1.1 | 1.49 m stride |
| Jog | 0.7 | 2.10 m stride |
| Attack | 1.6 | attack_melee impact 0.80 s at frame 24 of 0–48 |
| Hit | 0.8 | Right hand releases and returns |
| Fidget | 3.8 | Arms folded across the upright billhook |
| Death | 1.333333 | 40 intervals into the supine corpse |
| Dead | 1.0 | Static |

The 439–447 descriptors and Rise of Baa 14245–14253 all refer to the walking sequence in the native melee column. Each has 16 time units, multiplied by 8 ticks at 128 ticks/s. Ratio 0.80 / 1.00 = 0.80. That ratio describes the nominal action. In the two live tests the AI reported impact at 0.797 s. Both hit rolls succeeded with 3 and 2 damage. See the traces listed in review/STOP_B.md. See game/tables/SpriteTables.cpp, OutdoorWorldRuntime.cpp and game/fx/WorldFxSystem.cpp. The row check joins descriptor, monster, sprite length and binding for each ID in scripts/contract.py. All use physical melee and all four spell fields are zero. Replace Standing or Jog in melee only. Preserve the remaining roles, including the cast fallback. The combined patch is in ready/actors_rows.patch.

## Bitmap decisions

The tunic neckline follows the straight edge in the original frames. The fleece stays at the armholes and the four lower edges. Keep pale studs, yellow soles and a square brass buckle. Follow the raw small ears and high curved topknot. Preserve the original carry and release even though the installed guard has the wrong hand. There is no separate native strike to copy. The back-first fall ends on 7m452xa0. Ignore the heap m452xa0.
