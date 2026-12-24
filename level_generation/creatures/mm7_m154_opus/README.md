# mm7_m154: MM7 archer with horned helmet, hand-modelled rebuild (Claude worker, lead session)

Contract: `../opus_wave/BRIEF.md`, `../opus_wave/ASTRA_TIPS.md`, `../opus_wave/BATCH2_NOTES.md`, `../opus_wave/lead_messages/mm7_m154.md`.
INSTALLED 2026-12-24, accepted by the user and committed the same day. Meshy credits used: 0.

## State
- [x] looked: before shots `review/ingame/before*`, native sheets `review/native_*.png`
- [x] body and face fit, parts (high and game mesh), bow and arrow, rig, clips, gates of STOP A
- [x] STOP A; Review 1 of the lead (form instead of smooth plastic, armpit gusset) worked in, STOP A2 reported 2026-12-24
- [x] Review 2 and Review 3 (head accepted); UVs frozen (`work/frozen/`), baked, painted, tiers, LODs, candidate in the game: STOP B, 2026-12-24
- [x] STOP B accepted; head-turn check, limits lowered, INSTALLED 2026-12-24 (section "Installed")
- [x] far levels and shadow meshes reduced, INSTALLED 2026-12-24 on the lead's word (section "Reduction of the far levels")
- [ ] left for the lead: `cooked_check.py`, `build_ledger.py`, the regression case below, the commit

`work/before_a2/` holds the state of STOP A, `work/before_b/` that of STOP A2.

## Decisions (the sprite wins over the masters)
- Right hand (bow) bare, skin of the face, mail to the wrist; left hand (draws) ochre gauntlet.
- Strap: from under the gorget at his LEFT shoulder to his RIGHT hip in front; the quiver's mouth stands behind the left shoulder. The front master shows it mirrored.
- Emblem: white tree with crown and roots, z .994 to 1.226.
- Gorget: gold cowl with a V at the neck, a near rectangular bib in front, a rounded plate behind. Pauldrons with raised dark knobs and a gold rim.
- Helmet: brass band with one pale stud in front, dark studded rim, slim pale horns, brass spike.
- A strip of bare thigh between hem and boot top, pale linen briefs under the tunic: nothing is open.
- Model 1.70 m from the soles to the tip of the spike, runtime scale 103.0 stays (drop-in).

- Knees bent and weight low in the stand, bow slanting low at the right hip. Fidget: legs still, bow up across the body, the left hand plucks the string.
- Death: thrown back, lands on his back, one knee up, arms spread, bow stays in the fist and lies flat; the quiver (own bone `B_Quiver`) slides to his left side so that he does not lie propped on it.
- Blow (release) at .80 s of 1.5 s; the native contact frame is 5 x 125 ms = .625 s, so 1.28 x native (the installed model: 1.167 s, 1.87 x).
- New bow and arrow; `mm7_m154_bow.glb` and `mm7_m154_arrow.glb` belong to `rob_corrupted_elf` too and are not touched. Ours become `mm7_m154_bow_opus.glb`, `mm7_m154_arrow_opus.glb`.

## How to run
`bash scripts/bl.sh "script.py args" ... -- "independent chain"` (prefix `py:` = venv python), logs in `work/logs/`. It runs on the server or locally by itself; environment variables do not reach the job.
1. `cage_ids.py` once (face loop numbers), `neutral.py`, `py:facefit.py`, `body.py`.
2. `parts.sh [tunic|folds]`: `kit.py`, `tunic.py`, `py:folds.py` (cloth folds and the armpit gusset), `head.py`, `armour.py`, `limbs.py`, then `low.py` -> `work/high.blend`, `work/low.blend` (each part `<Name>` high, `<Name>.low` game mesh).
3. `py:bow.py` -> `work/bow.npz` (524 triangles), `work/arrow.npz` (110). `py:grip.py` -> `scripts/grip.json` (fist on the bow; git ignores json, add it with -f).
4. `rig_mesh.py` -> `work/rig.npz`, `work/rigged.blend` (object `M154`, 64 joints, at most 4 influences). It also cuts skin that is always hidden and closes every opening (`cap`, `lining`, welt of the soles).
5. `py:donors.py` once -> `work/donors/*.npz` (keys and sources in `work/donors.txt`, not for git), `py:clips.py` -> `work/clips.npz`, `py:clay.py` -> `work/clay.glb`.
6. `stop_a.sh`: steps 4 and 5, every gate, every picture in `review/a_*.png`; read `work/logs/stop_a.txt`. Then `stop_a2.sh`: `high_rig.py` (the detailed mesh with the game mesh's weights, for pictures only) and `review/a2_*.png`; then `py:compare.py` (`a_master.png`, `a2_master.png`). Never run the two scripts at the same time.
7. (done, frozen) `uv.py Head` (1K) and `uv.py Body` (2K), `quick` for a trial: `work/uv_<set>.*`, `work/geo_<set>.npz`. Frozen: Head 11 charts, 71.7 % of the atlas, face skin 3,234 px per metre; Body 115 charts, 73.4 %; no fallback.
8. `bake.py [Head|Body]`, `py:normals.py`, `py:fix_normal.py`, `py:flat.py` -> `work/<set>_{normal,flat,...}.png`.
9. Paint: `sets.py` (ten sets of parts, four views each), `repaint_views.py` -> `work/repaint/<set>_<view>.png`, `paint_sets.sh <set ...>` (Codex paints over our own renders, brief `references_repaint/CODEX_BRIEF.md`) -> `references_repaint/<set>_<view>.png`, `project.sh <set ...>` (every painting is fitted to the render it was painted over, not to the present mesh, then goes by position onto the frozen UVs).
10. `build.sh [project <set ...>|compose|far|join]`: `mail.py` (computed rings), `compose.py` with `tune.json` (grade, tree `tree2.png`, wool tiers, armpit relief, shadow of the mail on the cheek) -> `work/maps/`; `export.py`, `lods.py`, `assemble.py` -> `export/mm7_m154.glb`. `props.py` (lod_repair_claude venv) -> bow and arrow GLB.
11. `final.sh <name>`: `candidate.sh` (cooks into `work/cand/cooked`, rows by `bind.py`), `shoot.sh` (game shots, every LOD forced), `sheet.py`, `gates.sh`, `stop_b.sh` -> `review/stop_b/`. `farview.sh <png>`: LOD1 to LOD3 large and unlit.
Change of the head's game mesh after the freeze: `rehead.sh` (new Head UVs, bake, projection; the body stays), then `build.sh compose`.
Change of a part: `HERE=1 bash scripts/bl.sh "armour.py" "low.py"`, then step 6.

`motion.py` solves all clips in the MIRROR (bow in the left hand); `put()` turns them back when it stores them. `stretch.py` sets `MIR=0` itself. A tool that reads `work/clips.npz` must not import `motion.py` mirrored.
Search helpers: `tune_carry.py` (string against the bow arm in the stand), `tune_shot.py seed n` (draw), `tune_fidget.py seed n` (idle), `audition.py` (try donors).

## Clips and donors (keys from `work/donors.txt`)
| clip | s | donor | why |
|---|---|---|---|
| Standing | 2.4 | w_stand, posed | quiet breathing, feet planted |
| Walking | 1.1 | w_walk | armed man's easy walk, steps evened; stride 1.411 m |
| Running | .7 | w_run | real run, trunk sway halved for the gait gate; stride 2.151 m |
| Attack | 1.5 | m_draw + m_rec | body of an archer; arms, string and arrow solved |
| Hit | .6 | c_w1 laid over the stand | thrown back, feet hold |
| Fidget | 2.8 | own arm solve on the stand | no donor plucks a bow string |
| Death | 1.2 | c_d2, end pose solved | falls straight back as the sprite does |

## What holds the cloth together (rig_mesh.py, clips.py)
- Armpit: `folds.py` hangs spare cloth under the sleeve; the weights there are relaxed by length, so no short edge takes the pull alone.
- The short sleeve hangs on `B_*_UpperArmTwist` only. His arm rolls up to 150 degrees in the reach; with the full roll the sleeve wrung itself inside out and the mail showed.
- Front and top of the sleeve carry no spine weight; the collar holds down the cloth and the strap it covers.
- Shoulder plates (`plates`, `plate_out`, `plate=` in `put`): share of the arm's swing, more when the arm goes forward or up, a small lift at .27 to .32 s.
- `shoulder_on`: the drawing shoulder comes forward round .63 s; `AWAY` keeps the free arm off the quiver in the fall.

## Gates at STOP A2 (2026-12-24, `work/logs/stop_a.txt`)
- 11,789 triangles, 64 joints, at most 4 influences; bow 524, arrow 110. `check_glb.py`: no FAIL. `winding.py`: ok.
- Both gait gates pass; strides 1.411 and 2.151 m, blow .80 s, unchanged.
- `see_through.py`: 2,129 of 4.2 M rays (.05 %).
- `stretch.py`: worst 2.5 x (tunic, 20 -> 51 mm, frame 18 of Attack); in the reach 2.4 x or less; was 8.2 x.
- `cover.py` (new: what is hidden at rest stays hidden): mail and strap never come out; cloth 1.1 mm through the collar, the dark sleeve cap 1.5 mm, 1 to 3 frames of Attack.
- `gate.py`: left sleeve in the quiver 4.2 mm in the fall (was 26), sleeve in the coif none (was 12), gauntlet in the tunic 3.4 mm for one idle frame.
- Known: at .67 s of Attack a corner of the left plate shows through the sleeve hem (about 1 cm, from one side).

## Far levels (lods.py)
- LOD1 5,479 (LOD0's maps), LOD2 2,291 and LOD3 1,292 (own maps, one material). Budget per part in `BUDGET`.
- `over`: belt, buckle and strap move out until the coarser tunic no longer cuts through (at most 4, 12 and 16 mm); the strap stays under the collar.
- Hem and slits weigh much more in the collapse, or outer cloth and lining part and the hem looks torn. Feathers keep both sides at LOD3 (3,200 see-through rays otherwise).

## What went wrong once
- After the head mesh was repaired, `project.py` fitted the painted face to the new outline: eyes and brows sat 4 mm too high, skin lay over half the eyeball. Always fit a painting to its own render.
- Pure black patches on feathers, armpit and skirt in Cycles only: thin doubled sheets shadow themselves. `view.py` takes the body out of shadow and bounce rays; the game never showed it.
- Bones without a track keep the pose of the clip before in Blender (quiver 6 cm off the back): both viewers reset the pose first.
- Green speck between coif and collar (Review 3): only the detailed picture mesh had it; the game mesh has a dark cap there.

## Gates at STOP B
2026-12-24, `gates.sh` on `export/mm7_m154.glb`, `work/logs/gates.txt`:
- `check_glb.py` no FAIL; 11,661 / 5,479 / 2,291 / 1,292 triangles; both gait gates pass; clip lengths and joints match (worst .8 mm); winding ok.
- `see_through.py` holes of about 4.2 M rays: LOD0 1,789, LOD1 1,958, LOD2 3,076, LOD3 4,899 (.04, .05, .07, .12 %).
- `stretch.py`: tunic 2.5 x in Attack; coif 2.6 x at frame 29 behind the turned head (over the 2.5 limit, looks like twisted mail). `cover.py`: cloth 1.1 mm through the collar, sleeve cap 1.2 mm.
- `gate.py`: bow in the fist 3.6 mm, left sleeve in the quiver 5.6 mm (Death 27 and 28), plate in the coif 1.5 mm, gauntlet in the tunic 3.6 mm (Fidget 40), floor -3 to 1 mm.
- Texture: body 73.4 %, head 71.7 % of the atlas. Face skin: luma 81, sd 11.7, fine detail 3.1 (mm7_m422: 137, 23.7, 3.8): darker and calmer.
- LOD1: 136 triangles read slightly outside their chart, 5 of them with a visible colour error (17 of 255 at most).

## Rows (Archer A, B, C), as installed
impact .80 for melee, ranged and cast; stride_length 1.411; run_stride_length 2.151; attachments `mm7_m154_bow_opus.glb`, `mm7_m154_arrow_opus.glb`; head turn 40 / +5 / 0 (section "Head turn"); all other values stay.

## For the lead: regression case
Archer A, B, C: hit, arrow and cast effects start at .80 s of Attack (1.167 s before). The three `rob_corrupted_elf` rows keep the old bow and arrow files.
- Triangles per level for the diagnostics: 11,661 / 5,479 / 2,291 / 1,292.
- `scripts/verify_glb.py`: clip lengths and joint positions of the GLB against the solved clips (worst .8 mm).
- `scripts/cover.py` would serve other clothed figures: what is hidden at rest must stay hidden in every clip.

## Head turn (`look_gate.py`, logs `work/logs/look_sweep.txt`, `look_box.txt`)
The old limits, yaw 60 and pitch +-35, are not clear on this mesh. The rows now say `max_yaw_degrees: 40`, `max_pitch_degrees: 5`, `min_pitch_degrees: 0`.
- Pitch up: from +7 (yaw 40) a horn goes into the quiver's arrows in Attack, frames 16-18, up to 18 mm at +30; also in Running at +30.
- Pitch down: at -5 the chin goes 4.7-7.3 mm into the drawing hand (Attack f24) and 5 mm into the collar (Fidget, yaw -40); at -35 with yaw 60 up to 20 mm into the collar.
- Yaw: from -45 the jaw goes up to 7 mm into the collar in Fidget.
- Left inside the new limits: chin and drawing hand touch by at most 3.5 mm for 2-3 frames (f23-25; .5 mm without any turn), jaw and collar 1.9 mm (Fidget f48, yaw -40), mail and plate .5 mm (one frame). The mail stretches up to 3.3x at yaw -40 in Attack (2.6x without a turn): it looks like twisted mail.
- "skin out of coif" (up to 12 mm in Attack) is not a hole: pictures at yaw 0 to -40 show only the throat in front of the mail, the same at every turn. The ray meets the mail's open front edge. The count of skin islands in `work/tmp/mask.py` did not react to its own test fault, so it proves nothing.

## Installed (2026-12-24)
`scripts/backup.py`, then `scripts/install.sh LEAD_SAID_INSTALL` (`install_model.py` x3, `rows.py` with `bind.py`, `validate.sh`). Old | new: `review/stop_b/installed_old_new.png`; the shot: `installed_shot.png`.
- Back: `../opus_wave/shared.sh python3 -B scripts/backup.py restore`, then `../opus_wave/shared.sh python3 -B scripts/rows.py restore`. The two new files `*_opus.glb` can stay.
- Validation: 1,382 descriptors on 420 models, 0 refused. Checksums: `work/installed_sha256.txt`; row diff: `work/installed_diff.txt`.
- The old `mm7_m154_bow.glb` and `mm7_m154_arrow.glb` are byte for byte unchanged (three Rise of Baa rows use them).
- The arrow in flight is the game's shared projectile with green feathers, not `mm7_m154_arrow_opus.glb`.
- For the commit: `scripts/grip.json` and `scripts/tune.json` are ignored by git and need `git add -f`.

## Reduction of the far levels (INSTALLED 2026-12-24)
Installed from `work/reduce/cand/final/{mm7_m154,mm7_m154_bow_opus,mm7_m154_arrow_opus}.glb`. Triangles, installed -> candidate:

| | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---|---|---|---|
| body | 11,661 same | 5,479 -> 4,998 | 2,291 -> 2,295 | 1,292 -> 1,298 |
| shadow | 11,661 -> 2,370 | 5,479 -> 1,743 | 2,291 -> 923 | 1,292 -> 559 |
| bow | 524 same | 260 -> 200 | 120 same | 60 same |
| arrow | 110 same | 74 -> 51 | 39 same | 19 same |

- **Build:** `bash scripts/reduce/make_final.sh` (budgets inside; needs `work/reduce/build/s1/shadow0..3.npz` from `scripts/shadows.py`). Plain `lods.py` + `assemble.py` bring the older, heavier levels back, with the torn bowstring.
- **Installed** with `../opus_wave/shared.sh bash scripts/reduce/install_reduced.sh mm7_m154 mm7 mm7_m154 mm7_m154_bow_opus mm7_m154_arrow_opus`; `actors.yml` untouched. Validation: 1,382 descriptors on 420 models, 0 refused. Checksums: `work/reduce/installed_reduced_sha256.txt` (the ones under "Installed" are those before the reduction).
- **Back to before the reduction:** `work/before_reduce/` holds source, cooked file, textures and export of all three with `sha256.json`; put `source_*.glb` in again with `tools/install_model.py`. `work/before_install/` stays the way back to the old model.
- **Proof on the installed files:** `python3 scripts/reduce/live.py 96 71` (running game, moving clips, no test mount): `work/reduce/sheets/live_string.png`, `live_motion.png`, `live_lod1_shadow.png`.
- **Lesson, string:** a bowstring needs its ring of vertices at the nock at EVERY level, 12 triangles as in LOD1. A collapse judged by surface error drops that ring, because the string is straight in most poses. Never put the string into the collapse, copy LOD1's; then film every level at full draw FROM THE SIDE: from front and back (the views of STOP B) the sheet stands edge on and cannot be seen. `mm6_arc1` was checked on 2026-12-24 and is sound.
- **Found on the way:** the installed LOD2 lost the string's ring at the fingers, so at full draw the string is a grey sheet of 0.45 m2 (LOD3: it stays straight). `scripts/string_far.py` gives both the string of LOD1: that is the +4 and +6. `scripts/uv_inside.py` moves the texture triangles of 45 LOD1 faces that read a neighbouring map piece (a blue spot on the shin); the face is left out.
- **LOD1:** boots, tunic, thighs, mail, cuff, pauldrons only; `FEET=12` keeps the toe. A tunic of 480 opened gaps at hem and sleeve (2,643 see-through rays), 580 has 2,244 (installed 1,958).
- **LOD2 and LOD3 kept:** at 2,105 the toe got short and a bow limb broke up, at 1,185 the shins got thin and the bow tip short.
- **Checks:** `scripts/reduce/final_checks.sh`, `shadow_films.sh`, `shadow_mask.py`, `light.py`; sheets in `work/reduce/sheets/`. `work/` is not in git.
- Films, test mounts and candidates a to d were deleted after the install; kept: `cand/final`, `build/s1`, `build/final`, `before/`, `sheets/`. `films.sh old` makes `before/plain` again.
