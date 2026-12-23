# MM8 vampire townswoman, rebuilt by Claude (`mm8_m464_opus`)

Ids 49, 50, 51 (skins `m464_a/b/c`), one of the Opus wave under `../opus_wave/BRIEF.md`; prompt
`../astra_prompts/mm8/B02_mm8_m464.md`. State: **2026-12-23, textured, with LODs, tested in the game as a candidate; STOP B reported, waiting for the lead**; go on from
`HANDOFF.md`. Not installed. No Meshy credits used.

## Design

The accepted masters of `../mm8_m464_claude/references_hd/` and `references_head/` (user, 2026-10-18), not the sari of the
first reading. Details of the native sprite that the masters do not have, left out: larger puffed shoulder caps, a trouser
cuff over the boot top, thin side locks, a dagger at the right hip.

Tiers: A (49) green, B (50) blue-violet, C (51) crimson; hair A auburn, B blonde, C black, as in the native palettes (lead, STOP B). Two masks: the body mask covers green
cloth only, the head mask the hair, and brows and lashes weakly. Leather, embroidery and skin stay in neither.

## How it is made (numpy, no Blender for modelling)

`./py <script.py>` runs one step with the shared environment (`T=` threads); `scripts/all.sh <steps>` runs several, logs in
`work/logs/`.

1. `dump_body.py`, `face_fit.py`, `body.py` (`tune.json`), `head.py` (`face.json`): MPFB body, face fitted to the head masters
   and sculpted. `face.json`: `wrap` moves lid, fold, brow and lip curves to the pixels of the front master, `profile`, `depth`
   and `lips` give the depth (mm behind the nose tip, read off the left master), `lidfold` lays the upper lid on the eyeball,
   `fringe` is the outline of the hair over the forehead. Compare: `headlook.py out.png mesh=head views=master,front,left`.
2. `suit.py`, `garments.py`, `boots.py`, `hair.py`: detailed clothes, boots, locks (source of the normal and AO bakes).
3. `low.py`: game mesh `work/low.npz`; every opening is lined and closed. Class `loops` builds eyelids (6 rings of 20) and
   lips (5 rings of 36) as closed loops on the detailed face and zips them to the reduced skin; the hair is one closed skin
   whose columns start at the lock tips. `scripts/remake.sh [first step]` runs body to rig in order.
4. `rig_mesh.py`: 45 joints on 3ds Max Biped axes, weights -> `work/rig.npz`.
5. `clips.py`, `clips_set.py`, helpers in `anim.py`: `scripts/clipall.sh`; `HIP=hip` solves the hip hand again after a change
   of the body, else `work/hip.json` is reused.
6. `scripts/redo.sh [first step]`: shapes, rig, clips, gates, stretch in one call for `../opus_wave/on_server.sh`.
   `scripts/look2.sh`: numbers and all pictures of the second look in `review/look2/` (`look2_boards.sh`, on the server).
   `scripts/stopa.sh`: rig, clips, numbers (`gates.py`), clay GLB (`export_clay.py`, scaled to the installed 1.651358 m),
   `see_through.py` on the server, `gait_gate.py`, the first boards in `review/stopA/`. `scripts/stopa.sh export` skips the clips.

## Clips and donors

| Clip | Donor | Why |
| --- | --- | --- |
| Standing 3 s | MM9 KIRA `stand`, mirrored | weight on one leg; left hand on the hip as in the sprite, solved on the mesh |
| Attack 1.1 s | MM9 EBORA | right claw from overhead down across the body, nearest to the native overhead stab, one clean arc; LoMM WIGHT 1 and 2, NOSFERATU, THRALL and PEASANTHOFEMALE were tried on her body |
| Hit 0.9 s | MM9 EBORA | thrown back, arm flying up, as native |
| Fidget 3 s | LoMM PRINCESS, right arm only | smooths the hair at the temple (native: looks at her hand) |
| Walking 1.2 s | MM9 KIRA `walk` | stride 1.1411 |
| Running 0.8 s | MM9 PEASANTHOFEMALE `run` | stride 2.1425 |
| Death 1.6 s, Dead 1 s | MM9 PEASANTFEMALE | falls on her back as native; laid down by `anim.py` `lie` |

Monster rows 49-51: melee only (Phys 2D2), no missile, so there is no ranged attack; `attack_ranged` will use Attack too.
Wrists are always solved from the forearm, never copied.

## Findings worth keeping

- A face that fits the master in overlay can still read as a man: ours was 3-5 mm too flat, with an iris twice too large and
  an open eye. Measure depth against the profile master, let the upper lid cover a third of the iris, fill the groove below it.
- Quadric reduction makes facets round eyes and mouth whatever the weights; loops there cost 700 triangles and read at once.
- The last bone of the little finger has its roll turned over (`fingers()` in `anim.py` corrects it): before that the little
  finger stuck out of every claw.
- The profile master shows the most forward line of a lip (the two peaks), not the midline.

- The floor gate was passed by a dead body that touched the floor with one boot tip and hovered 11 cm. `gates.py` now prints the
  lowest point of every body part in Dead.
- Armhole weights: the jacket follows the sleeve by 62 % at the shoulder, only 50 % in the armpit, fading over 5 cm (`AMP`, `WID` in
  `rig_mesh.py`): longest jacket edge 2.5 instead of 2.9 times its length (`stretch.py`), 8 instead of 35 edges over twice. A wider or
  smoothed fade drags the jacket's side 20 mm into the top.
- Small parts on a reduced surface (studs) must be laid on the reduced mesh itself; placed on the smooth function they sank in as shards.
- A boot top needs a ring closed into the leg: with a bent knee in the death the open shaft showed.
- "Forearm touches the floor" was satisfied by the elbow; `lie()` now asks for the hand.
- Smoothed weights of two cloth layers differ: border rows of the lining copy the jacket, the top under the jacket copies the
  jacket, the armhole follows the sleeve.
- Rotating a forearm down past a straight elbow flips the elbow plane; roll the whole arm instead.

## Texture

Body 2048, head and hair 1024, frozen UVs (PartUV, body 70 % used, head 64 %). Texels per cm at 2048: jacket and outer trouser strip 18.8 (old model: 6.2 and 4.8),
collar 15, hands 15, studs 14, waistband 13, boots 12, sleeves 11, plain trousers 10, head 21 (stored at half of it).

- Relief: normal and AO baked from the detailed mesh; folds at elbow, knee, waist and boot top come from there.
- Paint: 34 Codex pictures over own close renders, projected onto the frozen UVs. One picture per embroidered panel, so no vine is doubled.
- Embroidery: found in the paint (bright and grey on the panels and the outer seam, buds by their green), raised in the normal map, dark edge under the thread, kept out of
  the dye mask (`compose.py`).
- Repairs in `compose.py`: green cloth that caught the black panel, the nape and the skin under the chin and above the neckline that no picture saw, the step between front
  and side picture on the chin, green caught on the black flaps, single wrong rays of the bake.
- Hair, brows, lash line and eyes are own paint, not Codex (`face_paint.py`, `hair_paint.py`): noise averaged along the flow lines of `hair.py`, so it can only run in lines from the
  crown to the tips. The narrowest strand is three texels of the 1K map; the strands of the detailed mesh (1 mm on .75 mm texels) had turned into flecks that read as fur.
- `fringe.py` moves 13 points of the fringe (vertices only, UVs stay): no V in the middle, points uneven, sweeping to her left.
- LOD2 and LOD3 have own UVs and maps (body 1024, head 512 and 256; the front of the face is one flat chart, so no seam runs through eye, nose or mouth). Their face is closed, the eye is paint on it, read by rays straight from the front; hair and the rest of the head along
  their own normal, first surface met. Nearest points had picked lid rims, nostrils and inner locks: black specks. `far_normals.py` gives those heads smooth normals (LOD0's split ones
  drew a V between the brows), and `lods.py` turns the long edge of thin folded triangles. The cook gives LOD3 256 texels and sharpens every map it halves
  (`colour_mip_sharpening`): a 512 map came out with black dashes in the thin brows, so that head map is made at 256.

## Installed 2026-12-23 (`export/mm8_m464.glb`, 25.2 MB, build e8)

| | LOD0 | LOD1 | LOD2 | LOD3 |
| --- | --- | --- | --- | --- |
| Triangles (with the turned copies of `cover.py`) | 11,990 | 6,477 | 2,923 | 1,743 |
| `see_through.py`, open rays of about 2.9 million | 14 | 82 | 434 | 461 |

`check_glb.py` no FAIL, `gait_gate.py` passed (stride 1.1411, run 2.1425), all eight clips in the GLB equal to the accepted ones (0.0 mm). Skin (`wax.py`): face spread 34.8,
fine detail 4.45 (goal 4.5); hands 36.6 and 4.86. Pictures: `review/stopB/`, `review/installed_old_new.png` (old and new in the same places and light), `review/face_before_after.png` (last touch of the face: inner brow ends 2.4 mm lower,
brows darker, lash line drawn out, iris in the lid's shadow).

After the install: `--headless-validate-actor-models --all-worlds` 1382 descriptors on 420 models, 0 refused; `cooked_check.py` clean before and after the game runs; Running, Attack and Death
filmed with forced LOD1 to LOD3, no tear in jacket or trousers.

Learned: a hair-thin dark line under the right eye was no paint but one triangle turned over (`prep.py` moves two vertices by .7 mm); look for faces whose normal points against
their vertex normals before repainting. A turned copy lies exactly on its original; Cycles then shows a hole the game does not have (`view.py` moves the copies by 0.2 mm). The decimator tears small
separate pieces apart: LOD1 keeps the studs whole, and
`lift()` in `lods.py` sets each on the point of the coarser boot that has the same UV (up to 10 mm away) and raises it until no facet ridge shows through it. Any fill of unseen skin must also drop the old "grain" and the relief there, or the edge of the picture stays as a line.

## Reduction installed 2026-12-23 (`scripts/reduce/`)

- **Installed file is no longer `export/mm8_m464.glb`** but `work/reduce/final2/mm8_m464.glb` (sha256 3349dacb...). `final.sh` and the export bring the heavier mesh back: after any rebuild run
  `scripts/reduce/final_m464.sh <out.glb>` and install that. Backup of the state before: `work/reduce/before/{source,cooked,export}` with `sha256.txt`.
- Triangles, old -> new. Colour: LOD0 11,990 kept byte for byte; LOD1 6,477 -> 5,955 (second install the same day, state before it: `work/reduce/before_lod1/`); LOD2 2,923 -> 2,116; LOD3 1,743 -> 1,170. Shadows: 11,933 -> 5,671, 6,468 -> 1,966, 2,755 -> 1,595, 1,619 -> 835
  (vertices 3,398 / 1,230 / 1,033 / 551).
- LOD0 limit test (2 mm, 15 degrees): only 8 % would go.
- LOD1 (`scripts/reduce/m464/lod1_mix.sh`, `lod1_mix.json`): hair, face, sleeves, boots, sash as before; hands, jacket, collar, top and trousers from `lod0.py`; 235 triangles that no picture of any clip shows taken out
  (`unseen.py`). Outline IoU against LOD0 .9902 (before .9905), mean 6.14 (7.23), p99 55.8 (62.1), open rays 44 (82), faces with UVs outside their chart 48 (86).
- The old LOD1 had a dark slit down the back of the right thigh: trouser faces sampled outside their chart. The UV audit had listed them; "as before" is no proof that they do not show. Gone now (`review/reduce/m464_LOD1_slit.png`).
- LOD2-3 are the project's own builder with the budgets in `scripts/reduce/m464/m5.json`, own maps, points fitted back onto LOD0 (`fit.py`). Floors found: under about 300 head triangles LOD3 loses eyes and nose shadow;
  a sleeve needs 116 triangles at LOD2 and 60 at LOD3 or it webs at the bent elbow.
- `scripts/reduce/` also holds the shared tools (film, metric, sheets, collapse, weld, gates) that `mm8_m620_opus` and `mm8_lizardman_peasant_opus` use. Sheets: `review/reduce/`.

## For the lead: regression case

`mm8_vampire_female_peasant_actor_models_keep_native_roles` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp` needs, together
with the install:

- drop `|| pShared->findClip("Attack")` from the "inherited assassin equipment/action" check (she now has her own Attack);
- `attack_melee` is now bound to `Attack`, the blow at 0.48 s (native contact frame 5 = 0.625 s, ratio 0.77);
- clip lengths: Standing 3.0, Walking 1.2, Running 0.8, Hit 0.9, Fidget 3.0, Death 1.6, Dead 1.0, and add Attack 1.1.

The height check (210 units) stays as it is.

Binding: strides from the table above are measured again in `work/logs/gait.log`; look binding with `min_pitch_degrees: -20`
(the engine has the setting, `game/fx/WorldFxSystem.cpp`), so the chin stays out of the collar.
