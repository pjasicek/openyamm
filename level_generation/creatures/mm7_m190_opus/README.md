# mm7_m190 dwarven soldier (Opus wave, 2026-12-22)

Contract: `../opus_wave/BRIEF.md`. Prompt: `../astra_prompts/mm7/B07_mm7_m190.md`. Heavy steps run through `../opus_wave/on_server.sh bash <abs>/scripts/c_*.sh`.

## State

| Step | State |
|---|---|
| Look, history, before shots | done (`review/native_sheet.png`, `review/ingame/before*`) |
| Detailed model | done: `work/high.blend` |
| Game mesh | done and frozen: `work/low.blend`, 11,986 triangles |
| Rig | done: `work/rig.npz`, 75 joints |
| Clips, motion check | done for STOP A: `work/clips.npz` |
| STOP A | passed 2026-12-23; moustache sunk into the beard, collar laid over the shoulder plates, cheek streak gone |
| UVs | frozen 2026-12-23 04:40: `work/frozen/` (rig.npz, clips.npz, geo_Head.npz, geo_Body.npz, blends). Never run low.py, rig_mesh.py or uv.py again after the paint; clips may change |
| Bake, paint, tiers, LODs, candidate | done: `export/mm7_m190.glb` (2026-12-23 07:30) |
| STOP B | approved 2026-12-23; short list done (nose line, beard in the corpse, LOD1 smears, plaits of LOD2 and LOD3), pictures in `review/stop_b/` |
| Install | **installed 2026-12-23 07:32** (`scripts/install.sh`): model and the rows Dwarf A, B, C; axe and Rise of Baa rows unchanged. Backup `work/before_install/`, comparison `review/installed_old_new.png` |

## Decisions

- Torso is the sprite's muscled steel cuirass (front and back plate, rolled rims, rivets, side straps) over mail. The HD masters show a mail torso; the sprite wins (confirmed by the lead at STOP A).
- The helmet has horns, not wings, in every native frame.
- The installed axe `mm7_m190_axe.glb` stays (grip at the origin, haft along y, radius 19.8 mm at the grip); the right fist is solved on it in the rest pose, 0 of 332 hand vertices inside. The axe file stays unchanged: BaaDwarf C in `assets_dev/engine/layers/rise_of_baa/actors.yml` carries it too, on Rise of Baa's own body `rob_dwarf.glb`; the Rise of Baa rows are not touched.
- Short cloth breeches under the skirt, so the bare hip can never show again (user, 2026-10-20).
- Knees aim forward in every upright pose (user, 2026-12-15).
- Names the binding needs: `B_Spine`, `B_Neck`, `B_Head`, `Sword`; clip `Walk2` for walking.
- The shirt has a real armpit (`mail.py`, `CROTCH`): a gap parts ribs and sleeve up to z .92, open to the back, so the lifted arm has cloth to use. The shares of the mail are solved on the clips' own poses (`mail_weights.py`); the outer side of the sleeve goes with the shoulder plate. It runs on under the collar to |x| .097.
- Eyes: almond lid loops, lid thickness, crease and a ball with iris and pupil, one source for both meshes (`eyelid.py`), 14 points per lid in the game mesh.
- The throat piece of the collar goes with the chin (`rig_mesh.py`, `Collar`), else it comes through the mouth when he nods.
- Beard, plaits and the moustache's ends hang from the neck, so a turned or nodding head does not press them into the breastplate.
- Rivets of boots and bracers exist only in the detailed mesh (`*_rivets`), for the bake.
- Plaits swell per segment in the game mesh; the plait itself comes from the baked normals (source `Braid.*` in `work/head.blend`).

## Clips (`scripts/clips.py`, `scripts/clips_set.py`)

Donors are the LoMM sets in `claude_shared/anim_library/donors/lomm/` (DWARF, DWARFKING), read by `donor.py`. The table names roles; the donors' own clip names are only in `work/donor_clips.json` (not in git). No donor wrist is copied: the axe hand is solved from the forearm and a haft direction.

| Clip | Length | Donor | Why |
|---|---|---|---|
| Standing | 2.6 s | DWARF, stand | made for this character; breathing added |
| Walk2 | 0.77 s, stride 0.96 m | DWARFKING, walk (trunk, arms) | own foot paths, so that knees aim forward and the stride fits the engine |
| Running | 0.53 s, stride 1.52 m | DWARFKING, run | same; elbows bent 30 degrees more, clear of the skirt; the left one opens up to 14 degrees where the bracer would meet shoulder plate or sleeve |
| Sprint | 0.40 s, stride 1.97 m | DWARFKING, run | same, for the MAW chase |
| Attack | 1.467 s, blow at 0.64 s | DWARFKING, chop | a true overhead chop as in the native frames; DWARF's chop swings out sideways. Chest wind-up cut by a quarter and the head goes with it, else the left shoulder plate enters the beard. Left lead step 125 mm, right heel lifts, pelvis 131 mm forward; 1.28 times faster in the game than authored |
| Hit | 0.9 s | DWARF, flinch | |
| Fidget | 3.0 s | DWARFKING, stroke | strokes his beard |
| Death, Dead | 1.6 s, 1 s | DWARFKING, fall2 | falls on his back, axe flat beside him. In the last third the beard loses the head's hold and rolls flat onto the breastplate (`strands()`, `LIE`); the plaits keep it, else they slide behind the shoulder plates |

Beard, plaits and back hair are simulated (Verlet, pushed out of plates and arms). Skirt strips follow the thigh fore and aft, then take the smallest outward swing that clears the skinned leg mesh.

Head in the gaits (`calm()` and `quiet=` in `clips_set.py`): the donor rolls the whole trunk and lets the hips travel sideways, and the neck only follows. Each trunk joint now turns about its own upright axis first and leans afterwards, so the lean points ahead and not to the side; nod and side lean about the loop's mean are scaled per joint, the neck takes back most of the shoulders' turn, and only three harmonics of the loop remain. The hips' sideways travel and bounce are scaled, never above what the legs reach, then the legs are solved again on the same foot paths. `ROOM` in `clips.py` gives single skirt strips extra distance to the leg in one clip.
Installed 2026-12-23 10:24: Walk2 3.5 % up and 3.3 % sideways, Running 3.5 and 3.7, Sprint 3.3 and 3.7 (before: 21 % sideways in both runs).
Test: `headbob.py` (the lead's `bob.py` on old, installed and candidate), target in a gait 2.5-3.5 % up and down, below 4 % sideways.

## Checks

- `c_gate.sh`: real meshes on every frame (`gate.py`), logs in `work/logs/`. `traj.py`, `handcam.py`, `lookgate.py`, `see_through.py` (on `work/clay.glb` from `export_clay.py`).
- `gait_gate.py --candidate work/clay.glb` passes: strides trusted, every tier in the window, floor clean.
- `see_through.py` on the final GLB: LOD0 .073 %, LOD1 .084, LOD2 .148, LOD3 .182 (`review/stop_b/see_through.txt`).
- `stretch.py`: how far the clips pull every edge; `armview.py` (`c_arm.sh`): both armpits with raised arms, front faces only.
- What is left in the gate and all open points: `HANDOFF.md`.
- Head turn: 30 degrees of yaw with 15 up or down is clean from the front (`look_check.py`), so the binding says `max_yaw_degrees: 30`, `max_pitch_degrees: 15` (before: 45, 25).

## For the lead: regression case

`mm6_mm7_mm8_actor_models_build_every_binding`, Dwarf A, B, C: clip names unchanged (Standing, Walk2, Running, Sprint, Attack, Hit, Fidget, Death, Dead). New binding values: `stride_length: 0.9596`, `run_stride_length: 1.5226`, `sprint_stride_length: 1.9730`, `impact: 0.64` for both attack events, look limits as above. Attachment node `Sword` and scale 104.69 stay. Node and mesh `M190` (LODs `M190_LOD1..3`), variants `m190_a/b/c` (red, blue, green in the game are ids 231, 230, 229). Clip lengths: Standing 2.60 s, Walk2 .77, Running .53, Sprint .40, Attack 1.47 (blow .64), Hit .90, Fidget 3.00, Death 1.60, Dead 1.00. Triangles 11,986 / 6,995 / 2,999 / 1,813. Only the three MM7 rows change (`scripts/bind.py` writes them from `scripts/binding.json`); the Rise of Baa rows and `mm7_m190_axe.glb` stay.

## Chain

`c_model.sh [all|body|head]` (body.py, parts.py, mail.py, head.py, high.py) -> `c_low.sh` (low.py) -> `c_rig.sh` (donor.py, rig_mesh.py) -> `mail_weights.py` (always after rig_mesh.py, needs scipy and the clips of the last round) -> `c_gate.sh` (clips.py, gate.py). `c_full.sh` runs mail.py to the gate; `c_stopa.sh` makes the STOP A pictures, `compose_a.py` the boards. `shot.py` makes pictures, `stack.py` stacks them. One whole round with tests and boards: `round.sh nobody` (without body and parts) or `round.sh rig`. `c_shape.sh`, `c_mail.sh`, `c_weights.sh`: only shape, mail or weights, with stretch numbers. `c_softall.sh`: all pictures on the CPU when the graphics card is full. `c_last.sh`: `round.sh rig` plus gait gate, `check_glb.py`, armpits.

Freeze round: `c_mesh.sh [all]`, then `c_fzend.sh`; with new clips `c_fzrig.sh` or `c_only.sh Clip,Clip` in between (see `HANDOFF.md`).

## After the freeze

Two texture sets: Head 1K (skin of the head, eyes, all hair, beads), Body 2K (everything else, helmet included). Pattern: `../mm7_m246_opus/scripts/`.

1. `uv.sh` (uv.py): frozen, do not run again.
2. `bake.sh` or `bake_here.sh` (bake.py): normals part by part from `work/frozen/high.blend`, figure AO, then `detail.py` (mail rings of one size, 19 mm, on sleeves, shirt and skirt) and `maps0.py` (normal maps with rings, material classes). The Body bake takes about 15 minutes. `cavity.sh` (cavity.py): occlusion of the detailed parts by themselves, for the depth between locks and round rivets.
3. `render_sheets.sh [names]` (tex.py says which sheets) -> `work/paint/in_*.png`; `codex_all.sh [names]` paints over them by `references_paint/CODEX_BRIEF.md` -> `references_paint/*.png`.
4. `project_paint.py`, `compose.py` with `tune.json` -> `work/maps/` and `ramps.json` (tiers from the native palettes 191, 192, 193, ids 200-224 = cloth). The mail's colour is computed, not painted.
5. `tuck.py` (with `../lod_repair_claude/venv/bin/python`) -> `work/tuck.npy`: moves positions only, never UVs. Sleeve under the shoulder plate, arm under the sleeve, helmet rim's inner edge down into the forehead (one saw the sky there), lower lip closed behind the upper lip (the mouth was an open slit through the head).
6. `build.sh` (with `maps`: compose too; with `far`: only the far LODs): `export.py` -> `region_variants.py` -> `tools/build_actor_lods.py` -> `lod_variants.py` -> `far.py` -> `export/mm7_m190.glb`.
7. `candidate.sh` cooks into `work/cand/cooked`; `shoot.sh <name> [views]` takes game pictures with it (`old*` = installed model, `m406*` = town guard); `film.sh` films the finished GLB (`lod=1..3` too; it always shows tier A, because the tier colour is made in the game); `gates_glb.sh <glb> [LOD...]` runs `check_glb.py`, the gait gate, the look check and see-through.

Mail: round shingled rings of one size (20.5 mm pitch) from `detail.py`; each face takes the least stretched of five layouts. Steel, boots and skin are tuned in `tune.json`.

LODs (`far.py`): LOD1 is the shared builder's body with own pieces for head, belt, bracers and boot shafts, because the builder moved UVs over seams (torn brows, dark smears). All other body corners take LOD0's normal from their place in the atlas (`body1()`): the builder had averaged front, edge and lining. Plait, bead and tuft of LOD2 and LOD3 are closed four- and three-sided strands (`strand()`). LOD2 and LOD3 have own UVs and textures (1024, 512): grid parts from chosen rings of LOD0, cuirass, shirt, sleeves, arms and legs lofted by rays onto LOD0, the rest collapsed part by part.
**Film the far LODs in Running and Death.** The see-through count did not show slits under the boot rims, open ankles and rags through the mail; the film did (`review/stop_b/lods_run.png`).

Nose: the inner eye corner and the groove beside the nose wing were painted almost black; with the head turned they joined into one line across the face. `compose.py` lifts both to `skin.crease` in `tune.json` and flattens the groove in the normal map; `export.py` sets the head material's `openyamm_edge_darkening` to .1 (engine default .65). Before and after: `review/nose_line.png`.

After the install: `backup.py [check]`, `install.sh`, `install_model_only.sh` (leaves `actors.yml` alone), `rows.py [check]` (his three rows, parsed comparison with the backup), `old_new.py`. Pictures of the installed files: `MODE= bash scripts/shoot.sh inst ...`, of the backup: `MODE=--before bash scripts/shoot.sh was ...`; view `walk` = longer way and a corpse that stays whole.

## Reduced levels (installed 2026-12-23 18:27, model and axe only)

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 |
| --- | --- | --- | --- | --- |
| Colour, before -> now | 11,986 (kept) | 6,995 -> 5,299 | 2,999 -> 1,919 | 1,813 -> 1,300 |
| Shadow, before -> now | 11,986 -> 2,499 | 5,985 -> 1,300 | 2,999 -> 998 | 1,813 -> 800 |
| Axe (`mm7_m190_axe`, also in the hand of BaaDwarf C), before -> now | 1,016 -> 824 | 508 -> 328 | 182 (kept) | 60 (kept) |

- **`scripts/build.sh` alone brings the heavy levels back.** After it (or after new clips) run `scripts/reduce/make_m190.sh`. It starts from `work/reduce/before/source_mm7_m190.glb`: put the new heavy file there first. The mesh,
  rig and UVs must be the frozen ones, because `scripts/reduce/kept_m190.py` holds the chosen triangles by their numbers. The shared tools are in `../mm7_m170_opus/scripts/reduce/`.
- Axe: `../mm7_m170_opus/scripts/reduce/weapon_lods.py work/reduce/before/source_mm7_m190_axe.glb scripts/reduce/axe_steps.npz,scripts/reduce/axe_follow.npz <out> 330 182 60 --keep 2,3 --lod0 0:336:0`.
- Limits found: LOD1 at 4,799 tears under the skirt in Dead and thins the upper arms; fewer triangles at LOD2 and LOD3 cost skirt, beard or shoulder rims (the floors per part are in `m190.json`); the axe loses its spear tip at LOD2 and the
  blade's outline at LOD3. LOD0: within 2 mm and 15 degrees only 4.7 % could go.
- **Known, accepted by the lead:** the see-through gate counts more holes than before (% of rays, before -> now: LOD1 .084 -> .108, LOD2 .148 -> .392, LOD3 .182 -> .513), mostly at the waist. It does not show in the game's pictures.
- Films old beside new: `work/reduce/sheets/`. Installed, with BaaDwarf C: `review/ingame/inst_reduced/`. Backup: `work/reduce/before/`; `../mm7_m170_opus/scripts/reduce/install_two.sh mm7_m190 mm7_m190_axe back` installs the old model and axe again.

## Second machine

Blender, MPFB, numpy and `claude_shared/gltf_venv` all work there. More than four Blender renders in one 4 GB call silently lose pictures: chains run four at a time. Commands run through `on_server.sh` cannot use this PC's /tmp: temporary files go to `work/tmp/`. The server was often full, then `run.sh` runs the chain here. Its file cache once served an old script: wait 20 s after an edit. Blender's Python has no scipy.
