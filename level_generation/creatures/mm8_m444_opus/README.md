# MM8 wererat in human form (`mm8_m444`), hand-made in Blender

**Installed 2026-12-24** with `scripts/install_all.sh`; `python3 scripts/backup.py restore` brings the old model and its three `actors.yml` rows back.

Tiers A green, B blue-violet, C crimson (`Wererat Human Form Male A/B/C`, ids 34 to 36). It replaced the model of `mm8_m444_claude`. State: `HANDOFF.md`. Contract: `../opus_wave/BRIEF.md`, `../opus_wave/BATCH2_NOTES.md`,
`../opus_wave/lead_messages/mm8_m444.md`.

## What the sprite says (it wins over the painted masters)

- Completely bald, strong slanted brows, hooked nose, pale blue eyes, long wavy brown beard to the chest that ends in points and stands off the chest.
- No bundle on the back: the dark shape in frame Sa2 is his left shoulder in shadow; the back view and the walk frames show nothing there.
- Pale grey coarse jumper, bloused over the belt, V neck; under it a shirt in the tier colour with a flat collar; black band round the neck; wide
  turned-up cuffs in the tier colour.
- Bandolier from his RIGHT shoulder to his LEFT hip, three drop-shaped pouches on thongs from its lower edge.
- Broad belt, large oval steel buckle, small dark case at his right, box pouch at the back right, brown pouch on the left hip.
- Sheath on the outside of the right thigh with a curved hanging strap and a strap round the leg; bellows pocket on the left thigh.
- Baggy trousers in the tier colour, gathered below the knee, hanging over tall round-toed boots laced in front.
- Attack: wound up over his left shoulder, then a level backhand cut to his right. Death: on the back, legs up, blade beside him.

Kept as it is (user, 2026-10-19): `mm8_m444_sword.glb` and its frame. It may only get lighter far levels.

## Masters

`references_hd/`: 00 three-quarter, 01 front, 02 back, 03 left, 04 right, 06 to 10 head. Codex pictures made from the native bitmaps with
`references_hd/CODEX_BRIEF.md` and `scripts/codex_masters.sh`.

## Pipeline

Everything runs through `scripts/any.sh` (second machine first, else a heavy slot here) and `scripts/steps.sh` (steps in order, `a | b` side by side,
logs in `work/logs/`): `bash scripts/any.sh bash scripts/steps.sh "body.py" "suit.py" ...`

| Step | Script | Writes |
|---|---|---|
| body from MPFB with `shape.json` | `body.py`, `suit.py` | `work/body.blend`, `suit.blend` |
| jumper and trousers, cloth simulation | `cloth.py jumper`, `cloth.py trousers` | `work/cloth_*.blend` |
| folds the simulation leaves out | `folds.py` | `work/folds.npz` |
| boots, belt, bandolier, sheath, cuffs, shirt, collar, neck band | `parts.py` | `work/parts.blend` (each part fine and `_low`) |
| face, hands, eyes | `head.py` | `work/head.blend` |
| beard and moustache | `beard.py` | `work/beard.blend` (fine and `_low`) |
| look at it | `peek.py`, `shot.py` | `review/*.png` |
| detailed assembly for the bake | `high.py` | `work/high.blend` |
| game mesh, closed openings | `low.py` | `work/low.blend` |
| joints and weights | `rig_mesh.py` | `work/rigged.blend`, `rig.npz` |
| closing the fist round the sword (then `rig_mesh.py` again) | `grip_fit.py` | `work/grip_close.json` |
| donor samples | `donor.py` | `work/donor.npz` |
| clips | `clips.py [clip ...]` with `cliplib.py`, `plant.py`, `calm.py`, `corpse.py` | `work/clips.npz` |
| checks | `round.sh`, `hand_gate.py` (installed shape; `old` for the one before the cuffs were closed), `armpit_gate.py`, `measure.py`, `gates.sh` (plain GLB, both gait gates, see-through, head turn) | `work/logs/` |
| STOP A pictures | `stop_pics.sh`, `stop_a.py` | `review/sa_*.png`, `stopA_*.png` |

| native colours | `native_tones.py` | printed; targets in `tune.json` |
| **frozen since 2026-12-24 00:39:** mesh, UVs, clips | `work/frozen/` (rig, low, high, clips, geo_Body, geo_Head) | |
| UVs (`uv_atlas.py`: PartUV, seam pass, sparrow; body 71.7 %, head 72.3 % of the atlas, no fallback) | `uv.py Body`, `uv.py Head` (never again) | `work/geo_*.npz` |
| bakes and the renders to paint over | `bakes.sh` (16 GB, this PC only) | `work/*_normal.png, _ao.png, _id.png`, `work/repaint/` |
| Codex paints 11 sets of four views | `codex_all.sh <set ...>`, brief `references_repaint/CODEX_BRIEF.md` | `references_repaint/*.png` |
| projection, merge, grading, tiers, LOD0 | `project.py [set]`, `build.sh merge` or `compose` | `work/maps/`, `work/lod0.glb` |
| far levels and shadow meshes | `lods.py [level ...]`: LOD1 keeps LOD0's UVs; LOD2 and LOD3 collapse without regard to UVs and get their own 512/256 px atlas filled from LOD0 (`lod_repair_claude` unwrap, transfer, apply) | `export/mm8_m444.glb` |
| candidate in the game, nothing installed | `candidate.sh` (cooks, `bind.py` writes the three rows into a copy of `actors.yml`), `ingame.py ... --cand`, `stop_b_game.sh g3`, `ten_steps.py g3_ten old_ten` | `review/ingame/`, `review/B_ingame_*.png`, `review/B_ten_steps.png` |
| STOP B pictures and all gates | `stop_b.sh`, `final_gates.sh`; from the paint to here in one run: `rebuild_all.sh` | `review/B_*.png`, `work/logs/final.txt` |

After an edit wait about 20 s before a run on the second machine: it can serve the old file.

## Changes after STOP A (lead's nine points, all done in the mesh before the freeze)

- Attack: 1.467 s, **blow and release at .467 s** (native .375 s, ratio 1.24). The preparation is cut (warp table in `clips.py`), the recovery keeps its length. No cuff or sleeve touches a pouch any more.
- Collar a third smaller, one smooth surface that runs into the neck (`parts.py`); the jumper under it is cut away (`work/jumper_drop.npy`), the skin ends at its foot (`work/collar_foot.npy`), so no gap shows when the head turns.
- Beard: one mass with an uneven cheek edge and seven broad wavy locks; moustache of three flat strands a side. Heavy slanting brows with the frown between them.
- Left arm of the stand: forearm forward and out at belt height, open hand. Buckle: flat oval plate. Folds from crotch, knee, armpit and elbow (`folds.py`), no crease at the seat.
- Armpit weights spread over a gaussian of 40 mm (`rig_mesh.py`): longest stretched edge in Attack 2.6 (was 5.2), Death 4.3, crotch of the corpse 3.3.

## State of the mesh (2026-12-24, frozen)

- LOD0 11,804 triangles without the sword, 70 joints, at most 4 influences. Donor of every clip: `lomm/BANDIT` (`work/donor_clips.json`, git-ignored).
- Ours, not the donor's: the crouch, both arms of the stand, hip turn and lead step of the blow, both wrists, beard and pouches (simulated).
- Edge 11 to 15 degrees off its path from .40 to .53 s; blade at least 68 mm from head and beard; sword wrist over 25 degrees for 8 frames round the blow, 38 at most.
- The beard chains hang on `B_Neck` in the file and are simulated on `B_Head`: a head turned by the game does not press the beard into the chest.
- Known contacts left in: drop pouches 3 to 5 mm in the jumper in every clip; one frame of Death (38) with 8 beard triangles through the shirt front.

## State at STOP B (2026-12-24)

- Triangles 11,860 / 5,000 / 2,099 / 1,200, shadow meshes 1,599 / 1,599 / 849 / 499 (since the lighter far levels: LOD2 1,900, shadow of LOD1 1,249). See-through 583 / 610 / 1,204 / 3,018 of about 4.1 M rays (`final_gates.sh`); round the cuffs 0 to 4 per level. Body 2K, head 1K, one shared set, tiers by region mask and ramps. 0 Meshy credits: Codex painted 44 views.
- Colours were set in the game's light beside the sprite, not in Blender (`tune.json`): the game lightens and greys, so skin, beard and boots are darker and warmer in the file than they look.
- The crown is seen by no painted view: `merge.py` fills it with a smooth field of the skin round it. The upper ends of the beard's locks fade into the hair they grow from (`compose.py`).
- **Walk, run and sprint do not play at 30 fps**: `clips.npz` holds their seconds (`|s`), and both exporters must use them. The template's exporter did not; `verify_glb.py` now compares the seconds too.
- The sword is the installed `mm8_m444_sword.glb`, unchanged (it has light far levels already: 685 / 291 / 108 / 50).
- Codex cut its first jumper out with its own mask and left bare patches: the raw pictures were used. The brief now forbids it.

## Finish after STOP B (2026-12-24)

`close_cuffs.py` (first step of `build.sh`) derives `work/closed/` from `work/frozen/`; `export.py`, `lods.py` and `verify_glb.py` read the derived files. UVs and paint stay frozen.

- **Cuffs:** two dark cones of 14 triangles per cuff, one in the floor's hole round the wrist, one in the rear edge round the sleeve. They hang on the cuff's own rim vertices and use the UVs of the cuff's floor. `cuff_sheet.sh` -> `review/B_cuffs.png`.
- **Brows:** the dark row between them at ten steps was shade, not only paint: the skin there faced down. Its normals now look forward (`close_cuffs.py`), and the painted frown lines go 80 % to the skin's tone (`tune.json`, `frown`).
- **Armpit line:** a ledge of the mesh, not a paint edge: 31 vertices relaxed (at most 14.7 mm), normals smoothed, baked normals calmed (`ledge.py`).
- **LOD3 hands:** three times the weight in the collapse (118 instead of 81 triangles).
- **Gaits seen moving:** `ingame.py --gait walk|chase [--ruleset maw] [--slow .2]`, `gait_strip.py` -> `review/B_gait_*.png`. `foot_slide.py`: planted boots slide under 1.2 mm per frame, except one step of the right boot in Running with 13 mm; loop ends within 0.7 mm.

## Contacts on the installed shape (2026-12-24)

- `hand_gate.py`, all nine clips, every frame: every line equal to the run on the shape before the armpit and cuff change. Sword, hands, cuffs and sleeves touch neither body, head nor the other arm; nothing goes under the floor.
- Contacts left in, all known: drop pouches 3 to 5 mm in the jumper in Standing, Attack, Hit, Fidget and Death (under 1 mm in four frames of Running), 8 beard triangles through the shirt in frame 38 of Death.
- `armpit_gate.py` (the hand gate does not compare the armpit with the jumper round it): 0 crossings before and after in every clip; its control, the patch pushed through the chest, is found.

## Cleaned up on 2026-12-24

3,779 MB to 1,392 MB. Gone and written again when needed: `work/raster_*_2048.npz`, `work/repaint/graded_*.npz` (`build.sh`), `work/lod/*.glb` (`lods.py`), `work/cand/` (`candidate.sh`), `work/peek.blend` (`peek.py`),
`.blend1` files, `work/tmp/` and the films and early rounds in `review/ingame/` (their sheets are `review/B_*.png`). Checked after it: `build.sh compose` gives the same `lod0.glb` and maps byte for byte.

## `actors.yml` values (all three tiers; applied 2026-12-24 by `bind.py`)

`scale: 112.04` (179 / 1.5976), `stride_length: 1.72`, `run_stride_length: 3.1`, `sprint_stride_length: 4.3`; walking `Walking`, `run: Running`, `sprint: Sprint`, standing `Standing`, attacks and
cast `Attack` with `impact: 0.467` for blow and release, hit `Hit`, dying `Death`, dead `Dead`, bored `Fidget`; sword on `Sword`, sockets `Socket_Palm_Left` and `Socket_Palm_Right`, sparkles and
release on the left palm, look nodes and upper body root as today. The gate ran with scale 112.1.

## Lighter far levels: installed 2026-12-24 by the lead

- Body 11,860 / 5,000 / **1,900** / 1,200 (LOD2 was 2,099), shadows 1,599 / **1,249** / 849 / 499 (the shadow of LOD1 was 1,599). LOD0, LOD1, LOD3, the other shadows, their textures, clips, skin and nodes are the same bytes. The sword (658 / 278 / 106 / 50) was left alone: no gain worth a change.
- Built by `scripts/reduce/final.sh`: `lods.py` with other budgets; every small part of LOD2 keeps the triangles of `work/lod/`, only jumper, trousers and boots give. `rebuild_all.sh` runs it after `lods.py`. **`lods.py` alone brings the heavier levels back.**
- Tried and not taken: LOD1 4,300 and 4,600 twice (dark pixel at the bandolier on the back, more of the hanging strap showing in Attack, see-through 610 -> 830 rays), LOD2 1,750 (outline of sleeves and hems), LOD3 1,050 and 1,100 (boot toe; the gap under the right arm closes to a dark patch), shadows 1,249 / 699 / 399 in the other slots (outline worse, the installed ones are at the target already).
- Known, installed since the first day: from behind, LOD1 shows a small notch in the hem of the left trouser leg (the boot looks through). `soft` in `lods.py` (weight 6 on the hem) closes it; it only acts together with `LOD_KEEP=LOD1:...`.
- Checks: `same.py`, `cmp.py`, `tri.py`, `shadow_gate.py`, `checks.sh <tag>`; sheets in `work/reduce/sheets/`. Film frames and test mounts are deleted; `films.sh` makes them again (`build.sh` first).
- Back to the heavier levels: copy `work/before_reduce/source_mm8_m444.glb` to a folder as `mm8_m444.glb`, run `tools/install_model.py <that file> --world mm8` and put the same file into `export/`. The folder also holds the cooked model and its textures; never delete it. `actors.yml` was not changed by this step.

## For the lead: regression case

`mm8_smuggler_human_actor_models_keep_tiers_roles_and_palm_cast` in `HeadlessOutdoorDiagnostics.cpp`:

- Clip table becomes Standing 3.0, Walking .78, Running .667, Sprint .60, Attack 44/30, Hit .9, Death 61/30, Dead 1.0, Fidget 3.0. There is no `Cast` clip: drop that row, the cast plays `Attack`. Checked 2026-12-24: no `script_clips` row and no Lua of MM8, the engine or the rulesets plays `Cast` for this model (`script_clips` only in the summoner and Rise of Baa layers).
- Unchanged, and the final GLB must keep it: body node `Smuggler` (the plain STOP A file calls it `M444`), three LOD meshes, both palm sockets, node `Sword`, three variants, bounds height 179 +/- 3.
- Not run by this agent.
