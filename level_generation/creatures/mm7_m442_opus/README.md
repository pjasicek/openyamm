# mm7_m442: goblin woman with a sickle (Opus wave)

Contract: `../opus_wave/BRIEF.md`. State 2026-12-23: **installed** (model, sickle, 18 rows), waits for the user's verdict. Picture old | new: `review/installed_old_new.png`. Start with `HANDOFF.md`; its numbers are the latest.

## Far levels and shadows reduced, 2026-12-23 (installed, accepted by the lead)
- Triangles: LOD0 11,585 kept byte for byte; LOD1 5,863 -> **4,784**, LOD2 3,000 -> **2,473**, LOD3 1,800 -> **1,640**; shadows 11,585 / 5,863 / 3,000 / 1,800 -> **3,800 / 2,400 / 1,610 / 869** (20,228 -> 5,920 vertices, doubles joined); sickle 384 kept, 200 / 100 / 60 -> **160 / 72 / 48**. Older numbers further down are from before.
- Installed: `export/mm7_m442.glb` (sha256 ce7cea51...) and `export/mm7_m442_sickle.glb` (89630ba7...); no `actors.yml` change. **Way back:** `bash ../mm7_m246_opus/scripts/reduce/install_any.sh mm7_m442_opus back mm7_m442 mm7_m442_sickle` installs the sources of `work/reduce/before/` (`SHA256SUMS`; cooked files and textures in its `assets_dev/`).
- **Rebuilding with the project's own scripts (`run6.sh`, `low.py`, `far_geo.py`) brings the heavier levels back.** The recipe is `work/reduce/r9.sh`, `r10.sh`, `r12.sh`: LOD1 from LOD0's own vertices over all poses (`work/reduce/near2.npz`, 4,800), LOD2 and LOD3 by `scripts/reduce/far.sh` with the budgets in `work/reduce/e/lods.json` and `f/lods.json`, lining twins where light came through (`leaks.py 2:.42 3:.32`), then `last.sh`. Tools: `../mm7_m246_opus/scripts/reduce/` with `REDUCE_PROJECT` set to this folder.
- Measured on the game's pictures against the level above (new, and the limit of 10 % over the old): LOD1 7.75 (8.58), LOD2 15.67 (15.74), LOD3 10.49 (11.40). There is no room left: LOD1 with 4,600 and LOD2 with 2,300 went over; at LOD3 lighter sleeves, hair and sash went over and thinner boots showed holes.
- LOD0 stays: 0.9 % of its triangles can go within 1 mm, 6.4 % within 2 mm.
- Sheets old | new: `work/reduce/film/p_f/LOD1.png` to `LOD3.png`, `p_c/overview.png`; the installed files as living actors: `work/reduce/film/after_install.png` (death and running; the peasants flee, so no strike in it).

## Commands
Every Blender run goes through `scripts/b.sh` (it calls `../opus_wave/heavy3.sh`); `sb.sh` tries the second machine first; `seq.py` runs several scripts in one queue slot.

    scripts/b.sh "seq.py body.py + suit.py"                      # suit only when the body below the neck changes
    scripts/b.sh "suit.py legs"                                  # tighter skin for the trousers (work/suit_legs.blend)
    scripts/b.sh "seq.py trousers.py + boots.py + sickle.py" "seq.py sleeves.py L" "seq.py sleeves.py R"
    FROM=body bash scripts/run6.sh                               # everything from the body to the rigged game mesh (FROM=parts PARTS="torso head" | FROM=low)
    bash scripts/round.sh "torso head"                           # run6 for these parts ("" = game mesh only), clay pictures, close-ups
    bash scripts/close.sh; bash scripts/round2.sh                # close-ups in work/tmp/y.png; the report pictures review/round2_*.png
    ../claude_shared/gltf_venv/bin/python scripts/donor.py       # once
    bash scripts/motion.sh                                       # clips, work/clay.glb, strips, films, see_through, hand_gate
    bash scripts/all.sh "torso head"                             # round.sh, motion.sh and gait.sh; short result on the terminal
    bash scripts/gait.sh                                         # shared gait gate with strides 1.29 / 1.47
    scripts/b.sh "hands.py <out.png>"; python3 scripts/sheet.py  # hand close-ups; clay next to the masters

Temporary files go to `work/tmp/` (the shell scripts set TMPDIR); nothing in /tmp or the shared scratchpad.

## Decisions
- MPFB body, garments cut along exact curves from an even skin round it; sleeves are cloth simulated on a regular grid; trouser creases by hand (the simulated ones crumpled).
- Ears: only vertices moved by the ear-only morph targets are drawn out, the root on the skull stays.
- Laces, studs, tapes and eyelets exist only on the detailed model and are baked.
- Region mask: R = purple cloth, G = hair; skin, linen, ribbon and leather stay fixed. Nine looks: palettes 139, 141, 145, 146, 147, 148, 149, 390, 391.
- Donors: LoMM GOBLIN (attack, kick, hit, death), MM9 KIRA (stand, walk, run, idle). Clip names Standing, Walking, Jog, Hit, Death, Dead, Fidget stay, so the existing rows keep working.
- `low.py`: a density weight of 0 stops Blender's collapse, so weights have a floor of .08.

- Face: stern as in the master (brows down to the nose, fuller lips); settings in `scripts/face_targets.json`.
- `low.py`: density follows the visible folds (`work/rims.npz`), `beneath()` keeps the cloth layers apart on points inside the triangles, both ways; the blouse is cut away where the vest hides it round the neck.
- Clips: Standing, Attack (LoMM goblin, re-timed so that the tip speeds up and slows down once per part, blow at frame 27 = 0.900 s of 1.733), Kick, Hit, Death/Dead (arms laid on the floor), Fidget, Walking, Jog (MM9 KIRA). The run is shortened (step .50, lift .62) to the speed she really chases at. The donors' clip names are kept in `work/source_clips.json`, out of git.

- Trousers are cut from their own tighter skin (pushed out 9 mm, not 30): the crotch is at .72 m, before it was webbed down to .60 m.

## Second round (after the lead's STOP A review)
- Face: new morph targets (narrow jaw, cheekbones, small straight nose, shaped lips, small ears near the head). Lids, fold, brow and frown are sculpted on the dense skin round the real eyeball (`head.py`); the inside of the lids is cut out and the open edge gets a small rim that runs back onto the ball.
- Hair: one cap with fringe, sideburns and broad grooves, no single strands; full pony tail with a rounded end. The hairline has a rim that runs inwards (no view under the cap).
- Sleeves: the simulated bell is low-passed and gets seven long folds with a smooth hem; the game mesh has its columns on crest, flank and valley (`work/sleeve_cols_*.npy`). In `high.py` the first rows are set into the armholes of the blouse: one clean seam instead of two nearly equal surfaces.
- Vest border and the hem of the blouse opening are swept bands (`work/bands.npz`, `band_v.npz`; `sweep()` in `torso.py`, `trim()` in `low.py`). The cloth ends under the band.
- Sash: three wraps; its lower edge is weighted to the hips, the waistband under it takes the same weights, both rims run inwards.
- Clips: `lift_off()` in `clips.py` turns what hangs (pony tail, ribbon, sleeves) about its root until the real mesh clears the real clothes and the floor, smooth over time.
- The engine takes one clip per role (`game/maps/ActorModelManifest.cpp`), so Attack is bound and Kick stays in the GLB unbound. Contact of Kick, should it ever be used: frame 14 = 0.467 s of 1.300 s, toe 0.79 m in front at 0.94 m height (`scripts/kick_contact.py`).

## After the three Astra reviews (2026-12-22, `../opus_wave/ASTRA_TIPS.md`)
- Face: broad again (`face_targets.json`: head width up, cheekbones, square jaw), fuller lips with a dense mouth in the reduction, larger eyes, stronger brow. Ears a little longer, their tips stand clear of the hair on every side.
- Fringe: three locks (`Lock_a/b/c`) over the cap, one falls across her right eyebrow.
- Sleeve at the shoulder: `rig_mesh.py` spreads the change from trunk to arm along the cloth (75 mm on top, about 180 mm under the arm), hem lip and lining share weights. `scripts/stretch.py` lists the longest edges of every clip.
- Pony tail: a rule for the part above the skull also caught the lower end and tied it to the head; fixed (that was the crossing at frames 31-33 of Attack).
- Attack: `stepping()` in `clips.py`: left foot steps 170 mm ahead and lands before the blow, right heel rises, pelvis 125 mm forward, then both go back. Native action of these rows (walk sprite, 16 raw = 128 ticks) is 1.0 s; blow at 0.900 s, ratio 0.90, so nothing had to be shortened.
- Death: the back, the pelvis and the heels lie on the floor (`scripts/floor.py`); before, the corpse rested on hand and sleeve, 33-60 mm too high.
- The sash keeps its purple and white stripes in the paint (native; the purple belongs to region R).
- `scripts/full.sh` = everything from the body on with all gates; `poke.py` = what shows through the vest; `holes.py` = openings by part.

## Third pass (2026-12-23, second agent; before the second look at STOP A)
- `scripts/relax.py`, called at the end of `rig_mesh.py`: finds the edges that the clips in `work/clips.npz` pull longer than twice their rest length and spreads the weights round them. It needs the clips of an earlier run, so after a change of the mesh: game mesh and rig, clips, rig again, clips again.
- `scripts/finish.sh [low]` does exactly that with all gates and report pictures (`review/round3_*.png`); short result in `work/logs/_finish.txt`.
- Shoulder seam (`low.py`): the sleeve really starts inside the blouse and the blouse reaches under the sleeve; before, the right sleeve began up to 8 mm outside it and the raised arm showed the ground through the gap.
- Collar (`collar_line()` in `low.py`): its outer wall ends on the vest with an even lower edge (before, a saw-toothed line). Vest faces seen inside the collar are linen. The hairline at the nape is even too.
- Sleeve: the change from the forearm to the hanging cloth is wider (`HP` in `rig_mesh.py`), fewer crumpled folds at the hem.
- Pony tail in Death: its lower half swung 30 mm into nape and hair at frames 10-11 (already so before this pass). `lift_off()` in `clips.py` now keeps its free length clear of nape and hair as well; no contact is left in any clip.
- Silhouette judged at 200 and 96 pixels (`review/round3_silhouette.png`, native sprite in the last row): pony tail, bell sleeves, waist, boots and the sickle read in the run and at the blow from all three sides. Weak: Standing from three-quarter, where the blade lies in front of the body (as in the sprite), and the wind-up from the right, where the blade rings the pony tail.
- Head turns: chin meets the collar at the full pitch of -30 with a turned head; **accepted by the lead: `max_pitch_degrees: 20` instead of 35 in all 18 rows.**
- `scripts/silhouette.py`: 200 and 96 pixels, clay and black; `scripts/rows.py`: every actors.yml row with her model (reads only).

## Fourth pass (2026-12-23, after the lead's second look; head and sleeves only)
- Hair (`head.py`): the three fringe bars are gone. One cap; its edge is a line of 40 nodes (azimuth, height, point or groove): six shallow points on the forehead, a lock before each ear down to the jaw. `low.py` makes every node a column of the game mesh, and the edge lies 1.6 mm on the thinned skin.
- Face: new targets in `face_targets.json` (oval head, narrow chin, high cheekbones, eyes at full scale, fuller parted lips) and a small sculpt in `body.py` driven by `scripts/face_sculpt.json` (cheekbone out, hollow below, chin 25 % narrower at its end). Body scale is fixed at .98999, so the clothes still fit every face. Mouth: a shallow recess with a back wall; in the game mesh a small strip behind the lips closes the slit.
- Masks for the paint sit on the detailed head as attributes: `brow` (brows and lid line), `lip`, `mouth`. `scripts/heads.py` renders any head with them as a tint.
- Pony tail: 20 % slimmer, six strands that end at different heights, slight spiral, blunt end; the game mesh has its columns on crest and groove (18 columns).
- Sleeves (`sleeves.py`): the simulation is kept in `work/sleeve_raw_<side>.npy` (`sleeves.py L raw` skips it, 5 s instead of 60). The hem is lengthened along the forearm to the wrist on top, five folds instead of seven, six columns to a fold; the cloth stays 7.5 mm off the arm. Cloth and lining split their quads along the same diagonal, and `scripts/lining.py` (called at the end of `rig_mesh.py`) gives the lining exactly the weights of the cloth above it: before, its upper end came through the cloth in a pose as thin dark slits. `slit_eye.py <clip> <frame>` counts such pixels as the game draws them (backs culled).
- Skin under the vest lies deeper beside the opening; border ends at the collar are cut square and turned in; the creased triangles in both rear armpits are flat. A last pass (`skin_in` in `low.py`) keeps whole skin triangles inside the vest: a filled hole had bridged over it under the collar.
- Ears: both keep their point (full density within 12 mm of the tip). The hair is lifted off the thinned head without its ears (`no_ears`), and hair points that came out of the front of an ear go back behind it. `skin_hair.py` lists skin seen through hair; what it still counts are the open notches of the hairline.
- `low.py` is not exactly repeatable (it loops over Python sets of mesh elements): look at the head and collar after every run, and keep a good `low.blend`. `finish.sh` without `low` leaves it alone.
- `relax.py`: single edges whose two ends keep different sets of four joints are brought together at the end.

## Paint plan (carried out)
- Sets: Body 2K, Head 1K (face, ears, neck above z 1.355, eyes; no ramps), Sickle 512. `scripts/uv.py <Head|Body|Sickle>` makes a trial in `work/uv_try/`; only with the word `freeze` it writes the real layout, and then never again.
- Regions (`scripts/looks_plan.py`, read from the native palettes): **R** coloured cloth = palette 144-223 (vest, trousers, sash stripes, purple band of the sleeves, side strip of the trousers), **G** hair = palette 120-142 (cap, side locks, pony tail). Everything else is the same in all nine palettes: skin, lips, brows, eyes, linen, light borders, ribbon, leather, brass, steel. B and A stay empty.
- Ramps: `work/looks.json`, 16 stops per look and region, taken at the brightness quantiles .12 to .90 of the native pixels (order: skins aa ab ac ba bb bc ca cb cc = palettes 139 141 145 146 147 148 149 390 391). The black cloth of 390 is lifted to sRGB 16-30 so that folds stay visible; the white cloth of 149 must stay below the light borders. Review sheet: `work/tmp/looks_native.png`, `work/tmp/looks_ramps.png`.
- In the paint: lips, line between them and lid line very dark green, brows black (fixed, not hair coloured: so in all nine native looks); two purple sash stripes in front, one behind; lattice in the purple sleeve band; white lacing on the trouser sides; vest tapes; inside of the collar linen (the vest shows there as a small purple corner in the clay).
- Base colour of R and G is painted neutral and light, so that one ramp range serves all looks.

## Fifth pass (2026-12-23, after "freeze"): bake, paint, looks, LODs
    bash scripts/bake.sh Head Body Sickle          # normals and AO per part from work/high.blend (NX=1 for Body, else half an hour)
    bash scripts/views.sh; bash scripts/paint_queue.sh face hair ...      # own straight renders -> Codex paints over them (references_repaint/, 12 sets, 46 pictures)
    python3 -B scripts/project.py Head|Body|Sickle # painted pictures onto the frozen UVs (work/repaint/paint_*.npz); needs the marks of the face (marks.py)
    bash scripts/build.sh [nomaps]                 # compose.py -> far_maps.py -> export.py -> region_variants.py -> export/mm7_m442.glb, export/mm7_m442_sickle.glb
    bash scripts/far.sh [maps]                     # new far geometry and far UVs first (SKIP=1: keep the geometry), then build.sh
    bash scripts/candidate.sh; bash scripts/shoot.sh <run> near b c grass dark lod2 lod3 baa ...; python3 scripts/stopb.py <run>
    bash scripts/gates.sh [LOD2 LOD3]              # check_glb, gait gate, see_through per LOD on export/
    bash scripts/nine.sh; python3 scripts/wax.py   # all nine looks outside the game; waxy-skin numbers
- Frozen UVs: `work/geo_Head.npz` (1K), `geo_Body.npz` (2K), `geo_Sickle.npz` (512), write protected. Never run `uv.py ... freeze` again.
- `project.py`: the outline of a painted picture is found by the neutral background that hangs together with the border; a plain brightness test took the linen for background.
- `compose.py`: sash stripes, chest skin and the vest beside the collar are cleaned by rule (`clean_body`), brows darker, frown weaker, blush calmer (`clean_face`), pores and slow warm patches against wax (`pores`), eyes drawn by formula. Settings in `scripts/tune.json`.
- Regions: R from the violet of the paint, G the hair. Brows and lips lie on the head set, which has no ramps: they are the same in all nine looks, as in the native palettes.
- Far models (`far_geo.py`, `lods.json`): own rows and columns for sleeve, hair, pony tail, sash and cuffs, the rest collapsed with held borders. Sleeve lining keeps the rows, columns and diagonals of the cloth, so the two cannot cross. `twins()` shoots rays over the clips and gives the triangles one looks through most a reversed copy. The border of the vest is in the texture (texels under it read the border). Boots get a lid, the lips a wall behind them.
- Blender shows black shards on the coarse sleeves (Cycles shadows of the lining); the game does not. `view.py ... emit` shows the plain texture.

| Part | LOD0 | LOD2 | LOD3 |
|---|---|---|---|
| sum with twins | 11585 (LOD1 5863) | 3000 (315 twins) | 1800 (151 twins) |
| Skin, eyes | 2530 | 528 | 283 |
| Hair, tail, ribbon | 1782 | 470 | 312 |
| Sleeves | 1620 | 334 | 246 |
| Hands | 1059 | 222 | 102 |
| Sickle (own GLB) | 384 (LOD1 200) | 100 | 60 (97 % of the flat side drawn) |

## Sixth pass (2026-12-23, after STOP B): short list and install
    bash scripts/install.sh                        # backup check, both GLBs, 18 rows through shared.sh, parsed comparison
    python3 -B scripts/backup.py verify            # the backup in work/before_install/ and what differs from it now
    ../opus_wave/shared.sh python3 -B scripts/bind_live.py restore    # the old rows back (install the two old GLBs of work/before_install/assets_source first)
    bash scripts/shoot.sh inst wasnear oldnear     # was* = the backup, old* = the installed files; then installed_sheet.py
- Face (`even_face` in `compose.py`, `even` in `tune.json`): the slow shadows, blurred over a map round the head, go most of the way back to the skin's green, the face is 11 % lighter; lips, lids, brows and eyes stay. `scripts/face_dist.py` compares at play distance (`review/face_before_after.png`).
- Ribbon gain 1.32 / .86 / .86, linen luma .60 -> .65, border and cuffs .62 -> .67.
- LOD2 and LOD3: the vest's turned-in edge (2 cm) is taken off before the collapse and the open edge is laid on the border's outer line, so vest and border are one sheet; the trouser legs are sewn to the top ring of the cuffs (`skirt()`). `trim_sizes` in `lods.json` had the three border pieces in the wrong order (right: 50 open, 20, 20 closed).

## State of the checks at STOP A
- At STOP A (old state; current numbers in `HANDOFF.md`): see_through on every clip: 315 of 1,582,181 rays. hand_gate: sickle and both hands 0 in every clip; left over: sleeve L 38 mm (Jog) and 32 mm (Walking), sleeve R 13 mm (Kick), pony tail 57 mm (Death f4) and 24 mm (Attack), hair 12 mm under the floor for one frame of Death.
- Gait gate passed. Head turns: review/look_check.png.
- To do after the answer: small faults named in the STOP A report, then UVs, bakes, paint, nine looks, LODs, candidate in the game (look into every opening there).

## Slips
- 2026-12-22, 16:48-16:50: seven short debug runs of Blender were started directly instead of through `heavy3.sh` (no queue slot, no memory cap). All ended normally; none since.
- 2026-12-22, about 17:13: the session scratchpad is shared between the agents. My patch files there were called `e1.py` to `e6.py`, the same names as those of the `mm8_m464_opus` agent; I ran that agent's `e6.py` once. It stopped at its first assertion, before its only write, so nothing of that project was changed by it, but my files may have replaced some of that agent's files of the same name for a while. Patches now live in `work/patch/`.

## For the lead
- **Rows that use her model, counted 2026-12-23 with `scripts/rows.py`: 18.** Nine in `assets_dev/worlds/mm7/models/actors.yml` (Peasant Goblin female A, B, C, each A, B, C; `attack_melee: Walking`, no events) and nine in `assets_dev/engine/layers/rise_of_baa/actors.yml` (BaaInfected25, 26, 27, each A, B, C; skins m442_aa to m442_cc; `attack_melee: Jog`, impact 0.29; `infected: true` stays). Needed in each of the 18: `max_pitch_degrees` 35 -> 20, `stride_length` 1.571 -> 1.29, `run_stride_length` 1.5766 -> 1.47, `attack_melee` -> `Attack`, `events: attack_melee: impact: 0.900` (new in the MM7 rows, replaces 0.29 in Rise of Baa). Without the change the Rise of Baa rows would strike with the run. Nothing changed there yet.
- Rows at install, nine in `worlds/mm7/models/actors.yml` and nine in `engine/layers/rise_of_baa/actors.yml` (BaaInfected25, 26 and 27, each A, B, C): `stride_length: 1.29`, `run_stride_length: 1.47`, `attack_melee: Attack` with `events: attack_melee: impact: 0.900`. The Rise of Baa rows have `attack_melee: Jog` with impact 0.29 today: both must change. All other names (`Standing`, `Walking`, `Jog`, `Hit`, `Death`, `Dead`, `Fidget`, nodes `Sword`, `B_Spine`, `B_Neck`, `B_Head`, skins `m442_aa` to `m442_cc`, attachment `mm7_m442_sickle.glb`) stay as they are. Their action is the same 1.0 s.
- Kick stays in the GLB unbound (one clip per role); contact frame 14 = 0.467 s of 1.300 s.
- Regression case: node `M442` (attachment node `Sword`); clips Standing 4.00 s, Walking 1.10, Jog 0.63, Attack 1.73 (blow 0.900), Kick 1.30 (contact 0.467), Hit 0.80, Fidget 3.00, Death 1.50, Dead 1.00; strides 1.29 and 1.47.

### The 18 rows (installed 2026-12-23 by `scripts/bind_live.py`)
| File | Descriptors | Skin | scale | stride / run | attack_melee, impact | max_pitch |
|---|---|---|---|---|---|---|
| `worlds/mm7/models/actors.yml` | Peasant Goblin female A A, A B, A C | m442_aa, ab, ac | 118.8 | 1.29 / 1.47 | Attack, 0.900 (events are new) | 20 |
| same | Peasant Goblin female B A, B B, B C | m442_ba, bb, bc | 118.8 | 1.29 / 1.47 | Attack, 0.900 | 20 |
| same | Peasant Goblin female C A, C B, C C | m442_ca, cb, cc | 118.8 | 1.29 / 1.47 | Attack, 0.900 | 20 |
| `engine/layers/rise_of_baa/actors.yml` | BaaInfected25 A, B, C | m442_aa, ab, ac | 118.8 | 1.29 / 1.47 | Attack, 0.900 (was Jog, 0.29) | 20 |
| same | BaaInfected26 A, B, C | m442_ba, bb, bc | 118.8 | 1.29 / 1.47 | Attack, 0.900 | 20 |
| same | BaaInfected27 A, B, C | m442_ca, cb, cc | 118.8 | 1.29 / 1.47 | Attack, 0.900 | 20 |

`attack_ranged: Walking` stays in all of them (she has no shot); everything else in the rows stays too.
