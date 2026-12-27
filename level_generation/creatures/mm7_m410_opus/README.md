# mm7_m410: MM7 thief with mask, hand-modelled rebuild (Claude worker, lead C)

Contract: `../opus_wave/BRIEF.md`, `ASTRA_TIPS.md`, `BATCH2_NOTES.md`, `BATCH3_NOTES.md`, the task `../opus_wave/lead_messages/mm7_m410.md`, the brief `../astra_prompts/mm7/B14_mm7_m410.md`.
Meshy credits used: 0. State and next steps: [HANDOFF.md](HANDOFF.md).

## Chain (each step reads the one before; all of it is in `scripts/`)

| Step | Script | Writes |
| --- | --- | --- |
| body from MPFB, fingers, fist | `body.py` (`shape.json`) | `work/body.blend`, `body_joints.json`, `grip.json` |
| undersuit, skin, clothes and gear | `suit.py`, `skin.py`, `parts.py` | `work/parts.blend`, `hang.json`, `mask.npz` |
| detailed surfaces | `high.py` + `detail.py` | `work/high.blend` |
| game mesh, lids behind the openings | `low.py` + `face_low.py` | `work/low.blend` |
| dagger | `dagger.py` | `work/dagger.npz` |
| rig, weights | `rig_mesh.py` | `work/rig.npz`, `rigged.blend` |
| fist round the grip | `grip_fit.py` (gltf_venv, after `rig_mesh.py`, then `rig_mesh.py` again) | `work/grip_close.json` |
| donor motion | `donor.py` (`work/donor_clips.json`, out of git) | `work/donor.npz` |
| clips | `clips.py` runs `moves.py` (`plant.py`, `corpse.py`, `calm.py`) | `work/clips.npz` |
| candidate without textures | `export_plain.py` | `export/mm7_m410_plain.glb` |
| freeze | `freeze.sh` | `work/frozen/` |
| UVs (sets Body 2K, Head 1K, Dagger 512) | `uv.py` (once) | `work/frozen/geo_<set>.npz` |
| bakes, materials | `bake.py`, `bake_join.py`, `clean_normal.py`, `matcol.py` | `work/<set>_{normal,id,ao,flat}.png`, `_mat.npz` |
| paint | `repaint_views.py`, `codex_repaint.sh`, `project.py`, `merge.py`, `compose.py` (`tune.json`), `dagger_paint.py` | `work/maps/` |
| textured model, tiers `m410_a/b/c`, dagger | `export.py`, `paint.sh`, `dagger_glb.py` | `work/lod0.glb`, `export/mm7_m410_dagger_opus.glb` |
| far levels, shadow meshes | `far.sh`: `lods.py` (`qem.py`, `glbskin.py`) | `work/lod/unlined.glb` |
| inner sides where the game would look through | `far.sh`: `reduce/sky.py`, `lining.py`, `add_lining.py` | `work/lod/lining.txt`, `export/mm7_m410.glb` |
| lighter levels of 2026-12-25 (what is in `export/`) | `reduce/build.sh`, checks `reduce/look.sh`, `gates.sh`, `shadow3.sh` | `work/reduce/mm7_m410.glb` |
| old clip name | `../claude_shared/add_clip_alias.py work/reduce/mm7_m410.glb export/mm7_m410.glb Jog Running` | `export/mm7_m410.glb` |
| candidate in the game, nothing installed | `candidate.sh`, `bind.py`, `ingame.py --cand` | `work/cand/cooked` |

Checks: `hand_gate.py` (real meshes, every frame), `aim_trace.py 23` (blade against the line to the victim; also writes the look corners and the cut-short attack into `work/look.npz`), `knees.py`,
`final_gates.sh`, `wax.py` (all gates of the finished GLB), `stop_b.sh`, `stop_b_game.sh`, `stop_b_films.sh` (pictures of STOP B), `strip.py` (films), `player.py` (from the player's eye), `stopa.sh` (all pictures of STOP A). Blender steps run through `any.sh` and `steps.sh`.

## Levels

| | LOD0 | LOD1 | LOD2 | LOD3 |
| --- | --- | --- | --- | --- |
| body | 11,267 | 3,900 | 1,500 | 840 |
| shadow | 1,200 | 1,000 | 600 | 350 |
| dagger | 306 | 95 | 75 | 39 |

The settings are the defaults in `lods.py` (`LIGHT`) and `add_lining.py` (`CAP`): some parts keep the triangles of the first levels (`scripts/reduce/first/`), the rest is collapsed again and its vertices are moved back onto LOD0 (`fit.py`); the inner sides of LOD1 to LOD3 are chosen over every frame of every clip (`sky.py`).
The dagger's LOD1 is lighter by the same collapse (`dagger_glb.py`). `far.sh` calls `sky.py` since 2026-12-25; that step has NOT been run as part of `far.sh` yet: the export was built with `reduce/build.sh`. `export.py` and `far.sh` do not write the clip name `Running`: run the alias step after them.

## Decisions

- Bangles on his RIGHT wrist, leather cuff on his LEFT, ring on the right hand (raw bitmaps and the lead's task; the masters have them swapped).
- Two daggers of the same model: node `Dagger` in the right hand, node `Dagger_Sheathed` in the sheath. A stepped scale (0 or 1) shows one of them; they change at .267 and 1.600 s in Attack, at the same place (.02 mm, 0 degrees).
  The engine reads scale channels, blends them by weight and does not draw an attachment of size 0, so a cut-short attack never lets the dagger fly: each one shrinks or grows in its place.
- The sheath hangs on its own joint and tips towards the hand while he draws; without that the wrist bends 80 degrees.
- The grip is round, so the dagger may lie turned by 65 degrees in the fist (`_a` in `rig_mesh.py`): the wrist stays easy at the draw and at the thrust.
- From the coil to after the blow the blade is held on the line to the victim (`AT` in `moves.py`).
- Shoulder caps, sack, sheath and dagger have their own joints; the sack is a damped pendulum of at most 17 degrees that keeps off the trousers.
- Small lids close boots, cap rim and arm ends behind the openings: the game draws front faces only.

## For the lead: regression case

- Nodes: `B_Spine` (upper body root), `B_Neck`, `B_Head` (look), `Dagger` and `Dagger_Sheathed` (attachments), `B_R_Hand`, `B_L_Hand`, `Sheath`, `Sack`, `Cap_L`, `Cap_R`; 61 joints.
- Clip lengths (s): Standing 3.000, Walking 1.000, Jog .800 (also under its old name Running), Sprint .500, Attack 1.867, Hit .567, Fidget 2.700, Death 2.033, Dead 1.000.
- Strides (m, at scale 1): Walking 1.66, Jog 3.10, Sprint 3.35.
- Blow: .767 s (frame 23). Dagger changes from sheath to hand at .267 s and back at 1.600 s.
- The figure is 1.785 m high with the cap; the scale in `actors.yml` is chosen at the install against the old standing height.
