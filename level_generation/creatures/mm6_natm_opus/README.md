# MM6 cannibal with spear and shield `mm6_natm`, Opus wave rebuild (batch 4, lead D)

Contract: `../opus_wave/BRIEF.md`, `ASTRA_TIPS.md`, `BATCH2..4_NOTES.md`. Task: `../opus_wave/lead_messages/mm6_natm.md`. How to rebuild: `HANDOFF.md`. Pictures: `review/stopB/`, cloth `review/user1/`.

## State
**INSTALLED 25 Dec 2026** by the lead, with the user's leave: body, spear, buckler and the three rows of `actors.yml` (`scripts/bind.py`). `cooked_check` clean, the regression case passes unchanged, gait gate fits, seen standing and fighting in the game. Not committed by this project.
Triangles 11,990 / 3,841 / 1,609 / 898, shadows 1,199 / 999 / 600 / 350; spear 336 / 162 / 80 / 56, buckler 352 / 184 / 112 / 64. Meshy credits used: 0. Codex: 9 sets (32 pictures).
Pictures: `review/reduce/` (lighter levels, old beside new), `review/user1/` (cloth, before above after), `review/stopB/`; earlier passes `review/stopA/`, `review/stopA2/`.

`ready/` and `export/` hold the installed files:

| file | sha256 |
|---|---|
| `mm6_natm.glb` | `bb9ae4ed55c775b4fc3ca1587663b11eb981e42ccd2b36369ec624d51d00d07f` |
| `mm6_natm_spear_opus.glb` | `8143d913f881a248cbde6d3668dc86bb241778070f32256855f9ee639658853d` |
| `mm6_natm_buckler_opus.glb` | `40500cac3935c477943e75efc8a2bdc8b28441f85cd3d826f19f347bc03cf960` |
| `actors_rows.yml` | `3af078d2be535cf2372750113a24c514c81ec125b82bef93b0d9ac412c08bbe5` |

The body has two second clip names, Walking (plays Walk2) and Running (plays Jog), for content mods that bind the old names.

**Way back to the model before:** `tools/install_model.py` on `work/before_install/source_mm6_natm.glb` with `--world mm6 --name mm6_natm.glb`, then the three old rows from `work/before_install/actors.yml`. Never copy the runtime file back (`runtime_mm6_natm.glb`): game builds prune its cooked textures.

The model of STOP B (`e170bc500efa54671ac39744eba47958c1e8012e65b78f3e308de8f5ede01fdc`) is kept as `work/calm/before.glb`.

## Cloth motion (correction of 2026-12-25)
Measured on the exported file the lead's way: 95 % of the points stay under this speed in the fastest frame (mm in 1/30 s, against the bone the piece hangs on), and the most points that turn back in one frame. Before -> after.

| clip | cape | loin cloth | cords |
|---|---|---|---|
| Walk2 | 24, 7 % -> 5, 0 % | 86, 37 % -> 31, 0 % | 51, 50 % -> 4, 0 % |
| Jog | 15, 7 % -> 4, 0 % | 66, 52 % -> 43, 4 % | 93, 42 % -> 15, 0 % |
| Sprint | 28, 11 % -> 5, 0 % | 82, 38 % -> 37, 4 % | 126, 33 % -> 11, 0 % |
| Attack | 55, 22 % -> 23, 0 % | 28, 5 % -> 15, 0 % | 51, 31 % -> 7, 0 % |
| Cast | 57, 14 % -> 25, 0 % | 36, 8 % -> 11, 0 % | 42, 8 % -> 7, 0 % |
| Hit | 45, 64 % -> 16, 1 % | 17, 3 % -> 9, 0 % | 20, 18 % -> 1, 0 % |
| Fidget | 4, 0 % -> 3, 0 % | 13, 0 % -> 6, 0 % | 3, 0 % -> 0, 0 % |
| Death | 37, 11 % -> 11, 0 % | 64, 16 % -> 55, 1 % | 75, 18 % -> 54, 0 % |
| Standing, Dead | 0 | 0 | 0 |

(The cords were measured against the calves before and against their own thigh now.)

- The fast points were the lowest links of the outer strips: of the cape on his right in Attack, Hit and Death, on his left in Cast; of the loin cloth both edges of the back flap in the gaits, one edge of the front flap in Cast, Hit and Fidget.
- Death: the front flap now falls between the legs at once instead of over the thigh and off it later. Loin cloth 31 mm at .83 s, 15 at .97, 6 at 1.03, 1 at 1.10; hips still at .83, the right calf slides until about 1.1 s. Right upper arm 11.0 degrees about its axis at most (was 15.5); the hand and spear stay where they were.
- In the Jog and Sprint the back flap is carried further back (16 and 30 degrees), otherwise the heels squeeze it together.
- Clearance, visible part of the loin cloth in the legs, true depth, before -> after: Walk2 16 -> 15 mm, Jog 33 -> 21, Sprint 29 -> 25, Death 1 -> 0. Cape in the body 0, layers through each other 2 mm at most, nothing under the floor. Under the hip fur, unseen, the top edge sits deeper: Jog 52 -> 60, Sprint 45 -> 54. Stretch at most 2.49 (Jog; limit 2.5).
- Only 443 tracks changed: the hanging parts in eight clips, and in Death the right arm; every other byte is that of STOP B (`swap_clips.py` checks it).

## Lighter levels (25 Dec, installed)
How they are made: `HANDOFF.md`, step 17. The files before them: `work/before_reduce/`.

| | LOD0 | LOD1 | LOD2 | LOD3 | shadows |
|---|---|---|---|---|---|
| body, old | 11,990 | 4,895 | 2,242 | 1,189 | 1,600 / 1,250 / 849 / 499 |
| body, new | 11,990 | 3,841 | 1,609 | 898 | 1,199 / 999 / 600 / 350 |
| spear, new | 336 | 162 | 80 | 56 | none |
| buckler, new | 352 | 184 | 112 | 64 | none |

- LOD0 stays: only 165 of its triangles are seen from nowhere (1.4 %).
- Numbers and weights per part: `scripts/reduce/final.json`. Face, eyes and cape hold LOD1 at 3,841: at 3,690 one eye closed to a slit and a dark patch opened in the cape.
- LOD2 and LOD3 carry the cape as one closed sheet; its inner side runs through the points nearest the back, so no daylight shows between cape and back from the side.
- Spear and buckler levels are laid by hand from fewer rings of the same grids (`scripts/reduce/gear_lods.py`).
- See-through pixels over all frames of all clips, old -> new, in millionths: LOD1 500 -> 1,284, LOD2 2,037 -> 812, LOD3 3,603 -> 1,121. `see_through` holes: 1,100 -> 2,585, 4,502 -> 1,640, 7,074 -> 2,007.

## Numbers of STOP B (levels since replaced, see above)
- Triangles LOD0 11,990 (1,228 of them turned copies that close holes; limit 12,000), LOD1 4,895, LOD2 2,242, LOD3 1,189; shadow 1,600 / 1,250 / 849 / 499; spear 336, buckler 352. 109 joints.
- Exported file against the clips: 0.008 mm at most, all clip lengths right (`verify_glb.py`). `check_glb` no FAIL. Both gait gates pass.
- `see_through`, hole rays of about 5 million: LOD0 102, LOD1 1,100, LOD2 4,502, LOD3 7,074 (of 4.5 million; between feathers and at the cloth's edge).
- Attack: hand 6.0 heights/s at 0.40 s, spear tip 6.0, hips travel 32 % and drop 14 % of his height, hips turn 27, chest 57 degrees, step 37 %. In turn: hips 0.33, chest 0.37 to 0.40, arm 0.40, hit 0.433 s. The arm never enters the chest; elbow outside the shoulder all the time.
- Cast: left hand 4.8 heights/s at 0.43 s, hips travel 19 %, step 15 %, chest turns 57 degrees. The upper arm presses up to 4.3 cm into the skin at the armpit in the wind-up (2.7 cm already in Standing).
- Upper arm turning about its own axis, most in one frame: Attack 8.4 right / 11.2 left, Cast 5.6, Hit 4.9, gaits 3.4, Death 11.0 right / 9.8 left.
- Loin cloth stretch 2.49, hip fur 2.39, skin 2.30 (limit 2.5).
- Textures: body 2048 (69 % used), head 1024 (75.6 %), gear 1024 (71 %). LOD2 and LOD3 have their own small sets (1024 and 512; head 256 and 128).
- Skin tone in the texture: body 112,63,36; head 113,64,37 (medians). The accepted texture had 131,84,52; darker because the sprite is.

- LOD2 and LOD3 have no necklace geometry, LOD3 no arm bands either: both are painted on the skin. The cape of LOD3 is one closed sheet through the feather points (56 triangles a side), because so few triangles left gaps and black patches.
- Colour measured in the game: forehead 138,96,74, shoulder 138,95,73, the same in all three tiers.

## Decisions
- **Face**: the head of the installed model, measured and refitted, with round ears. It is scaled by 1.07 about the crown, because the sprite's head is larger against the body (accepted by the lead). Mouth, nose, brows and eyes get the most triangles; the weights in `low.py` were searched with `low_try.py` and picked by eye against the accepted head.
- **Attack**: underhand thrust of 1.0 s, blow at frame 13 (0.433 s). The spear is on its line from frame 5 on and moves along its own length.
- **Shield**: tan hide, green edge, black inside, two yellow straps round the left forearm that end on the shield. Domed, 28 % of his height, a 12 mm shell.
- **Cords at the hips** hang from the thighs, not from the pelvis: in the wide stance the thighs swing out and would swallow them.
- **Loin cloth**: in the upright clips fairly stiff (`SOFT`, `DRAG` in `sim.py`); softer cloth whipped up to the horizontal in the walk. In `Death` it is a hundred times softer. There the flap drifts over the thigh that rises under it and sinks to the ground between the legs, as in the last sprite frames.
- Donor clips are named by short keys only (`work/donor_clips.json`, git-ignored).

## Binding (rows 616, 617, 618; installed)
Scale 105.2, yaw_offset -1.5708, look limits 45/25, socket `palm_left` and the glow of the cast stay as they are.

| clip | length s | value |
|---|---|---|
| Walk2 | .800 | stride_length 1.8430 |
| Jog | .667 | run_stride_length 3.3008 |
| Sprint | .533 | sprint_stride_length 4.4705 |
| Attack | 1.000 | impact .433 |
| Cast | 1.133 | impact .500 |
| Hit / Fidget / Standing | .500 / 2.667 / 3.000 | |
| Death / Dead | 1.467 / 1.000 | |

The strides are the values the gait gate measured. New attachments: `mm6_natm_spear_opus.glb` on node `Spear`, `mm6_natm_buckler_opus.glb` on node `Buckler` (in `ready/`).

## For the lead: regression case
`mm6_peasant_m4_actor_model_tiers_share_the_native_height` **passes with this model**, unchanged (suite `actors`, 2026-12-25, candidate swapped into the private copy). The suite: 191 passed, 2 failed (`friendly_actor_3_draws_an_animated_model`: glow effect of the MM8 Earth Elemental B; `hostile_actor_uses_long_party_acquisition_despite_short_relation`). Both fail with today's installed model too; there `out05_event_clearance_completes_from_monster_killed_hook` failed as well, so that one comes and goes.
The regression suite ignores `--extra-mount`: a candidate has to be put into the private copy itself (unlink first, then a new file, because the old one shares its inode with `assets_dev`).

## Paint
- Painted by Codex over pictures of the model, projected and merged; the map colours come from the sprite. The image service refused the set `legs` (its safety system); it was not reworked. The thighs take colour and grain from the painted upper arms, with soft blotches and darker knees (`merge.py`).
- One skin tone over neck, shoulders and hips: `compose.py` levels the painted sets against each other in space and takes out what is left at the borders (`borders`, `heal`).
- Only edge of the cloth, arm bands, windings, shield edge and shield hide change with the tier: A mauve grey, B olive green (hide tan with a green cast), C red.

## Open
- LOD1 has more pinholes than the heavier one had, mostly between the feather layers under the collar; in walk and run on a bright ground the largest is 17 pixels at 550.
- The mean difference to the level above rose at LOD1 (6.9 -> 11.9) and LOD2 (12.4 -> 16.9), over the +10 % warning; no jump seen in `review/reduce/switches.png`.
- LOD2 from behind: two small dark spots of lining under the collar.
- LOD3 from the side: a narrow slit between cape and back (78 pixels at 330, was 130).
- The shadow mesh of LOD0 has 34 loose fragments (24 before); nothing shows in the shadow pictures.
- The cloth motion was not traced on the lighter levels on their own: their points carry LOD0's weights.
- Tassels on the spear still move fast, because the spear does: against it 87 mm in Attack, 66 in Cast, 87 in Death, 97 in Hit (93 before), 19 in Fidget (10 before). Single frames turn back: Attack 50 % at .10 s, Cast 21 %, Sprint 21 %, Death 18 %.
- Death: at .80 s the loin cloth still moves at 34 mm while the hips are almost still; the right cord moves at 54 mm at .73 s.
- Loin cloth in the runs: its edge goes 21 to 25 mm behind the passing thigh for a frame or two a step. The front flap is narrow there, on average about half its width at the top in the Jog.
- Sprint: the back flap streams behind him, about 60 degrees from hanging, and hardly swings.
- The skull keeps a slight corner at the temple when seen from close by.
- LOD3 seen from close by: the painted necklace is a soft grey shade, the cape is blurred. At its own distance neither shows.
