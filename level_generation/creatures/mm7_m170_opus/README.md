# MM7 Cleric of the Moon `mm7_m170`, Opus wave rebuild

Contract: `../opus_wave/BRIEF.md`. Prompt: `../astra_prompts/mm7/B08_mm7_m170.md`. Installed 2026-12-23.

## State

Installed on 2026-12-23 after STOP B and the lead's short list: `assets_source/worlds/mm7/models/mm7_m170.glb` (= `export/mm7_m170.glb`), cooked into `assets_dev`, rows Cleric Moon A, B, C.
Waiting for the user's verdict. Meshy 0 credits, Codex 34 pictures. Old model | new model in the game: `review/installed_old_new.png`. Backup: `work/before_install/`, checked by
`scripts/backup.py verify`; the way back is in the head of `scripts/install.sh`.

## Decisions

- The sprite leads. The masters show a lion helmet with cheek plates; the sprite shows a fluted gold band with a crescent moon on a stem and a tall
  pleated cloth-of-gold cap, crimped black hair and no cheek plates. The model follows the sprite.
- Body: MakeHuman gaunt man (`body.py`, `face_targets.json`), hands modelled as loose claws with long nails, all fingers separate with two joints.
- Cloth is simulated in Blender (`cloth.py`), then thinned by rows and columns (`low.py`).
- The game draws front faces only, so the material will be single-sided. `low.py` turns every part outward (cap, collar, skirt, crescent, plate, pendant and
  tassels had been inside out, which double-sided pictures hid) and adds linings, parts named `Z...`: a back sheet for the banners, lined sleeves closed by a
  cone into the forearm, a lined hem closed under the knees, lined hair and collar, a floor under the cap. They use the cloth's own vertices, moved 0.4 mm.
  Workbench pictures are drawn with backface culling for the same reason.
- Skeleton uses the 3ds Max Biped axes of the MM9 and LoMM donors, so donor world rotations go on it directly.
- Hands are solved from the forearm plus an authored back-of-hand direction and wrist angle, never from the donor's wrist.
- Feet of Standing, Attack, Shoot, Cast, Hit and Fidget are planted by leg IK.
- Hands never go behind the back plane, where the banners hang.

## Second round (2026-12-22)

- Tunic: `tunic.py` builds it as a surface with a draped cowl, cloth bloused over the belt and sleeves gathered at the elbow; `low.py` keeps the folds that change
  the outline and first makes the sleeve hem a clean 28-sided ring, then thins the cloth between hem and shoulder.
- Collar: smaller, laid on the cloth with a thickness of its own; the tunic below its inner part is removed.
- Hair: one closed crimped mass with an uneven lower edge, held to 11 cm from the neck axis.
- Cap: eight pleats that show in the outline. Band: a stiff ring; its flutes are in the detailed model.
- Crescent: broad flat plate with a rim; 29 scrolls in the detailed model.
- Face: deeper sockets, heavier brow, hollow cheeks, hooked nose, thin mouth (`face_targets.json`).
- Standing pose: elbows out, claws in front of the hips. All one-shots start and end there again.
- Found on the way: skirt and right banner had inverted normals in the detailed model (the bake would have come out inverted); the closing cone of the hem lining had
  a jagged rim and showed through the back of the skirt in Walk and Run, so a lining must end on one whole row of the cloth; the hair counted as an obstacle
  with its inner side too and bent the left banner.

## Commands (in this order)

`scripts/par.sh "<script> <args>"` runs a Blender script through `opus_wave/heavy3.sh`; plain Python runs with `../claude_shared/gltf_venv/bin/python -W ignore`.

1. `body.py`, `suit.py`, `tunic.py`, `cloth.py skirt|bannerL|bannerR`, `flare.py`, `layout.py`, `parts.py`, `head.py`, `dress.py`, `high.py`, `low.py`, `rig_mesh.py`
   (`scripts/run.sh "<script> ..."` runs a chain on the second machine, or here when that is full)
2. `donor.py <library/RIG>` per donor (plain Python); `aud_rig.py`; `audition.py <out> donor:clip ...` (plain Python); `strip.py ...`
3. `clips.sh [clip ...]` (all clips side by side, joined into `work/clips.npz`), then the gates; `rend.sh` runs pictures and gates, the first on the second machine
4. `export_clay.py` writes `work/clay.glb` for `see_through.py`, `gait_gate.py` and `look_check.py`. `work/all.sh` does steps 3 and 4 with all gates and
   pictures (`HIGH="<modelling scripts>"` and `MESH=1` rebuild the model first), `work/pics.sh` the close-ups

## Donors

Which donor rig and clip each of our clips comes from stands in `work/donors.json` (read by `clips.py`) and, with the auditions and the rejected ones, in `work/DONORS.md`; both are git-ignored.
One MM9 caster with the same proportions, narrow planted feet and clear spell gestures serves almost all roles. Ours are: the rake of the right claw in Attack, both arms in Shoot, the longer
gaits (stride 1.43 m and 1.87 m, left and right step averaged so that both feet move alike) and the banners, skirt and sleeves.

## Motion check

`hand_gate.py` (real meshes, every frame), `see_npz.py` (holes), `look_npz.py` (head turn), `arc_nums.py` and `trace.py` (trajectories), `clips.py` (hand guard).
Rounds: `work/round2.sh` (mesh, clips, gates), `work/final.sh` (pictures).

The newest numbers are in `HANDOFF.md`. Results of the second round, before the short list (11,968 triangles, 103 joints, at most 4 influences):

- Hands touch neither body, head nor each other in any frame of any clip. Wrists: 0 degrees sideways; bent back up to 38 degrees at the release of Cast, Shoot.
  No hand turns more than 33 degrees in one frame (Cast).
- One-shots start and end in the standing pose (0.0 mm; Death starts 1.0 mm off). Planted feet move at most 6.7 mm (Shoot). No hem under the floor, no sleeve in
  the belt.
- Left over: Death, a shoe in the hem (1 frame) and a banner on the hair (7 frames).
- Blow, palm position (x, y, z in m, front is -y): Attack right -0.15 -0.68 1.45 at 0.600 s; Shoot left 0.54 -0.46 1.77 at 0.633 s; Cast right -0.40 -0.49 1.92,
  left 0.43 -0.70 1.74 at 0.833 s. The speed peak is at the blow in all of them.
- `gait_gate.py` on the GLB: passed. Strides then: walk 1.34, run 1.60; playback 0.90 to 1.19 for all three tiers, standard and MAW.
- `see_through.py` on the GLB: 1,303 of 3,070,640 rays, spread thinly. Our own finer version: 1,402 of 4,693,942 (first round 2,453).
- `look_check.py` on the GLB, 40 degrees sideways and 15 up or down: chin clear of the collar; hair rests on the collar, the neck touches the gold ring at 40.

## Third round (2026-12-23): paint, LODs, candidate

- Scale 97 instead of 125.8 in all three rows. The model is 1.962 m to the top of the cap and the installed one 1.513 m, so both stand 190 units high; 125.8 would make him 30 % too large.
- Because of the smaller scale the old strides would have played at up to 1.54 times their speed. Walk and Run were rebuilt with longer steps (`clips_set.py`): bind 1.43 and 1.87.
- Collar: the painted ribs were uneven, `collar_ribs.py` draws the 30 gold ribs from ring to edge. Eyes: `maps.py: eyes()` draws iris, pupil and whites on the ball after the painted picture.
- Small closures added by `export.py`, on no frozen texel: a dark strip behind the mouth, a low wall behind the forehead edge, a plate through each eyeball, and the floor inside the robe
  (`hemcap.py`). The old floor, a cone from the pleated rim, came through the pleats as black slivers in Walk and Run. `cap_tune.py` fits the new one, `cap_tune.py check all` and
  `hem_gate.py` test it. Its rim lies 6 mm inside and 14 mm below the top of the lining, it has the colour of the shaded cloth and normals that look outwards and up: the game's edge
  darkening blackens a face whose normal looks away, so any pixel of the old floor that won against the cloth was a black line (seen in Death).
- LODs: `build_far.py` gives rods, tassels, moon, crescent, claws, pendant, band, banners, belt, linings, collar, face and cap their own budgets (without the last three LOD3 lost the face and the ribs); see also the short list below. `scripts/shim/blender` uses OpenGL, Vulkan crashes Workbench here.
- `work/final4.sh <name>` (with `M406=403,404,405`) does everything from the maps to the game shots; `work/seegate.sh`, `work/wax.py`, `weak.py`, `verify_glb.py` are the other gates.
- Dark lines and spikes at the sleeves, seen at STOP A, were an artefact of pictures with culled back faces. The baked normal map shows none.

## Short list after STOP B (2026-12-23)

- **Black dashes on the robe in Death.** They were on the reduced levels only, LOD0 is clean. The LOD builder reduces skirt, lining and the floor in the robe one by one, with other vertices
  and weights, so they drift apart where the skirt bends. A lining fitted behind the cloth at rest left the marks unchanged to the pixel; in that trial 27 % of the lining and 20 % of the
  floor lay outside the cloth in Death frame 17 on LOD1 (`work/floorchk.py`), on LOD0 none of the lining. So the marks were most likely the floor's rim. Now `lining_fit.py` gives LOD1 the
  skirt, lining, floor and claws of LOD0, and its banner backs and sleeve linings are the outer triangles turned over. LOD2 and LOD3 (`build_far.py`, `TWIN`): every lining is the reduced
  outer cloth turned over, the skirt up to the belt, so they need no floor.
- To find such a fault: `work/dash/froz.py <frame> <variant>` writes one Death frame as the Standing clip, films it in the game with parts hidden, and `XARG="--lod 1"` forces a level.
- **Banners**: `banner_curve.py` spreads each vertex over its chain and fits the best four bones over all clip frames (at most 6 mm from the wide weights). Sharpest bend in Run 36 -> 20 degrees.
  It reads `work/frozen/rig.npz` and writes `work/rig.npz`; only the banner weights differ.
- **LOD2, LOD3**: crescent, pendant, belt, rope ends and headband are built from whole rings of LOD0 (`rings()`, `tube()`) and stay closed; hands have five fingers with claws; LOD3 has 512 px for the body
  and 256 for the head, and crescent, face, pendant, hands get a larger share of the atlas (`unwrap_far.py`), so the scrolls stay.
- **Red tier**: `lift` in `tune.json`, dark and middle steps of the robe ramp 1.36 times the light (about 15 % on screen), fading out to the lights, same saturation.

| | LOD0 | LOD1 | LOD2 | LOD3 |
| --- | --- | --- | --- | --- |
| Triangles | 11,937 | 6,569 | 2,992 | 1,793 |
| Holes per 2.2 million rays, four clip groups (`see_through.py`) | 228-439 | 284-464 | 704-1,096 | 1,085-1,524 |
| Worst share | .02 % | .02 % | .05 % | .07 % |

`gait_scaled.py` passed, `verify_glb.py` 0.0 mm, `check_glb.py` no FAIL, `look_check.py` looked at (`review/B_look_check.png`).

Left over: LOD3 forced close shows dark slits where the skirt folds in Death, and the scrolls are coarse; LOD2 has small dark marks on the cheek. Accepted by the lead: banner on the hair (7 frames) and
shoe in the hem (1 frame) in Death, angular eye whites at extreme close-up, plain back of the tunic, tier C's walk at 1.44 times its speed.

## For the lead: regression case

Model `mm7_m170.glb`, mesh node `M170`, skeleton root `M170Root`, sockets `Socket_Palm_L`, `Socket_Palm_R`, rows Cleric Moon A, B, C (ids 214, 215, 216), skins `m170_a`, `m170_b`,
`m170_c`, scale 97. Clips: Standing 3.00 s, Walk 1.00, Run .567, Attack 1.20 (blow .600), Shoot 1.267 (.633, palm_left), Cast 1.70 (.833, both palms), Hit .70, Fidget 3.70, Death 1.60,
Dead 1.00. Strides 1.43 and 1.87. The old clip names Walk2 and Jog are gone.
`game/coop/CoopBodies.cpp:211` uses the descriptor "Cleric Moon A" as a party body, so co-op clerics change too. No other row uses the GLB: the Xeen Witches and Coven name the sprites
"Cleric Moon" but show `xeen_witch.glb`.

## Reduced levels (installed 2026-12-23 16:00, model only)

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 |
| --- | --- | --- | --- | --- |
| Colour, before -> now | 11,937 (kept) | 6,569 -> 5,234 | 2,992 -> 1,761 | 1,793 -> 859 |
| Shadow, before -> now | 11,937 -> 2,487 | 5,957 -> 1,297 | 2,992 -> 798 | 1,793 -> 500 |

- **`scripts/build.sh` alone brings the heavy levels back.** After it (or after new clips) run `scripts/reduce/make_m170.sh`. It starts from `work/reduce/before/source_mm7_m170.glb`: put the new heavy file there first. The mesh,
  rig and UVs must be the frozen ones, because `scripts/reduce/kept_m170.py` holds the chosen triangles by their numbers. Run again on 2026-12-23 it gave the installed file byte for byte (sha256 6738d8a7...).
- How: every part of LOD0 is reduced alone over a ladder of counts, its error summed over 13 poses (`qem.py`); `rd.py` draws each step at the largest size of the level and shares the triangles out; linings are the reduced cloth
  turned over; LOD1 then goes through `lining_fit.py` as before (skirt, hem, floor and claws whole from LOD0); `fit_normals.py` fits the normals to LOD0's shading; vertices that differ only in what nobody reads are joined.
- Limits found: LOD1 300 lower shows the sleeve's lining and the arm; LOD2 at 1,661 loses the thumb; LOD3 at 759 loses the headband. LOD0: within 2 mm and 15 degrees only 1.5 % could go.
- Films old beside new: `work/reduce/sheets/`. Gates: `scripts/reduce/gates.sh`. Backup (source, export, cooked file and textures): `work/reduce/before/`; `scripts/reduce/install_reduced.sh back` installs the old model again.
