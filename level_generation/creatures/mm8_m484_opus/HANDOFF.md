# mm8_m484, MM8 minotaur guard: hand-off

Paused on 28 December 2026 on the user's word (passed on by lead J), during the reading phase of **STOP 0**. Nothing has been built yet.
All paths are relative to `level_generation/creatures/` unless they start with `assets_`. `<P>` = `mm8_m484_opus/`.

## State

| STOP 0 part | State |
|---|---|
| Reading, sprite sheets | mostly done, list below |
| Limb table | rough values read by eye from the sheets, below; no script, widths of limbs still missing |
| Axe, harness parts, belt, bracers (grey) | not started |
| Rig plan | facts collected, plan not written |
| Attack study | old clip analysed from the lead's films; no new clip, no donor tried |
| `<P>/README.md`, `<P>/review/stop0/`, `<P>/scripts/`, `<P>/work/` | do not exist |

This file is the only thing I wrote in the project. No scripts exist. No job of mine is or was running (no Blender, game, Meshy or Codex call). Nothing outside `<P>` was changed.

## Read

- Fully: `opus_wave/LEADJ_NOTES.md`, `opus_wave/lead_messages/mm8_m484.md` (the task), `astra_prompts/mm8/D09_mm8_m484.md`, `opus_wave/`: `waves/RULES.md`, `BRIEF.md`, `ASTRA_TIPS.md`, `BATCH2_NOTES.md` to `BATCH7_NOTES.md`, `REVIEW_PANEL.md`, `CLAUDE_TOUCHUP.md`, `motion_trace/README.md`, `HEAD_BOB.md`, `lead_messages/ALL_dark_paint.md`; `PAINT_OVER_TEXTURING.md`, `mm8_m484_animfix_claude/README.md`, `mm8_m484_claude/README.md`, donor note `claude_shared/anim_library/donors/lomm/ORC.yml`.
- In part: `opus_wave/LEADG_NOTES.md` (from line 50), `ANIM_LIBRARY.md`, `DONORS.md` (biped part), `mm8_m484_reduce_claude/README.md` (nearly all; a gap in the middle of "One-handed attack").
- Not yet: `astra_prompts/ORCHESTRATOR.md`, `CLAUDE_ASTRA_BLENDER_ROUTE.md`, `claude_shared/TEXTURE_QUALITY_PASS.md`, `CLAUDE_CREATURE_TEXTURES.md`, `REDUCTION_BRIEF.md`, `REDUCTION_BATCH4.md`, HD masters, `mm8_m456_opus/review/attack2/` (approved attack), old films `Walk2` (all views) and `Jog` front and quarter.
- Seen at full size: all 14 sheets in `<P>/review/lead_native/`; in `<P>/review/lead_old/`: Attack front, side, quarter, and Jog side.

## Measured on the sprite (by eye, about 1 sprite pixel = 9 mm; to be repeated by script on `lead_native/raw/m484sa{0..4}_a.png`)

`stand.png` is enlarged 4 times, the action sheets 3 times. Standing height hoof to horn tip: 206 px. Contract: 206 px x 1.5 / 173.2569 = **1.783 m** in model space.

| Landmark, front view | Height m | Share |
|---|---|---|
| Horn tip | 1.783 | 1.00 |
| Crown between the horns | 1.52 | .85 |
| Eye | 1.41 | .79 |
| Top of the shoulders | 1.28 | .72 |
| Chest ring | 1.10 | .62 |
| Lower edge of belt, top of kilt | .89 | .50 |
| Kilt hem / middle point | .58 / .51 | .32 / .28 |
| Hock (side view) | .29 | .16 |
| Top of the hoof | .13 | .07 |

Widths, front: horns .51 m, shoulders with arms about .63 m, kilt at the hem .45 m.
Axe (`hit.png`, frame nd2, flat to the camera): length pommel to ball about 127 px = **1.10 m**, across both blades 60 px = **.52 m**, crescent along the shaft 52 px = .45 m.

**Open question, check first:** the installed mesh is 1.900 m high in its bind pose and its crown sits far higher than 1.52 m, because its horns are short. With the sprite's tall horns and the fixed scale, the new body becomes clearly smaller than the installed one if the horn tips stay at 1.783 m. I had not measured the installed Standing pose. My proposal: follow the sprite (tips at 1.783 m), and tell the lead at STOP 0.

## Seen on the sprite, beyond the task text

- Axe: brown haft with dark sections, single gold rings and a group of three at the butt; a steel shaft runs through the blades to a gold ring and the steel ball; blades joined by a narrow waist, large round bites towards the ball; engraving in the blade fields (`walk_front.png`, `hit.png`, `death_side.png`).
- Harness: X on the chest with a small steel ring, X on the back running under the mane into the belt, studs at the strap ends on the belt. Belt with round open buckle in front (`attack.png`, `hit.png` show the front free of arms and axe). Kilt has one or two small torn holes.
- Horns: root low at the side of the skull, out, up and back, then the upper part swings forward and inward, thin red tip straight up.
- **Order of the attack frames differs by view:** in the front sheet frame a has the axe back over the shoulder and c has it upright; in the side and quarter sheets a is upright and c is furthest back. Side and quarter agree with each other and with the task. I did not find the reason.

## Installed model, facts

- `assets_source/worlds/mm8/models/mm8_m484.glb`: 69 joints under node `Rig`, `B_*` names, mesh `M484` 6,751 triangles, 12 clips with 207 channels each. LODs 3,357 / 1,678 / 837.
- Joint `Axe` is a child of `B_R_Hand`. Axe mesh: origin at the butt, shaft along +y to 1.2515 m, blades along x (+-.2765 m), 1,130 triangles. The new axe would be about .15 m shorter: check the socket offset y 1.0569 against it.
- Legs have only four joints: `B_x_Thigh` (y .916), `B_x_Calf` (.526), `B_x_Foot` (.215), `B_x_Toe0` (.082). The task wants thigh, shank, cannon and hoof as joints of their own; node names must stay. `B_x_Foot` lies where the hock is and `B_x_Toe0` near the fetlock, so the old names may already carry this chain. To be confirmed on the mesh.
- 12 `Skirt_*` joints, parents pelvis and both thighs, moved by translation only. No jaw joint, while mouth open in attack and fidget is wanted.
- Rows: `assets_dev/worlds/mm8/models/actors.yml` line 2035 on (read only): impact .698, cast .725, look 35/20, `upper_body_root: B_Spine`.

## Attack: what is wrong today (lead's films, every second frame)

Wind-up 0 to .53 s (axe back over the right shoulder, level at the end), .60 s upright at the right front, .667 s low in front of the middle, then **.67 to .87 s nearly motionless** with the left arm stuck out behind, back in the stand at 1.0 s. Pelvis and legs do not work at all: hooves, knees and hips look the same in every cell.
How it was made (time warp, turn of the spine, head locked forward, smoothing): `mm8_m484_reduce_claude/README.md`, "One-handed attack", scripts `front_onehand.py` and `ship_onehand.py` there.

My plan, **not tried**: keep the right arm and axe path up to the hit; hit at about .55 s, length 1.1 s; hips go back and turn away in the wind-up, then forward, front hoof steps or presses; hips, chest, arm, axe peak in turn; left hand reaches forward in the wind-up and swings back in the blow; the axe runs on low past the hit and comes up in one flow into the left hand, no hold. Legs by IK from hoof place, hip height and knee direction.
Donors: rig `lomm/ORC`, its first weapon attack (note: chop from above and behind the right shoulder to the left hip, left arm swings back, left heel lifts, contact .41 of .90 s). For the one-handed axe of the RPG set, `build_anim_index.py find --role attack_melee --weapon axe` lists only two-handed clips and `--weapon mace` lists nothing: look in `anim_library/INDEX.md` under one-handed.

## Useful existing tools (copy, change paths, then run)

- `mm6_mfp_opus/scripts/fk.py`: numpy reader, class `G(name, path)`, `world(clip)` gives joint matrices per key.
- `mm8_m656_opus/scripts/plant.py`: planted feet, own steps, knee direction. Written for human feet with boots.
- `opus_wave/leadj_film.sh <model> <body.glb> <out dir> <clips> [held.glb node]` (front, quarter, side; `STEP=1` for the blow), `leadj_stills.sh`; output to `<P>/work/film/`. Existing axe: `assets_source/worlds/mm8/models/mm8_m484_axe.glb`, node `Axe`.
- `opus_wave/leadh_energy.py` (fixed list of models: copy and change), `opus_wave/attack_review/{energy,trace,arm_in_body}.py`, `opus_wave/motion_trace/`.

## Exact next step

1. Create `<P>/README.md`, `<P>/scripts/`, `<P>/work/`, `<P>/review/stop0/`.
2. Script the limb table: silhouettes of the raw stand frames, widths at 20 places front and side, the installed Standing pose measured at the same heights; settle the open question on height.
3. Attack study: numpy script that reads the installed Attack, rebuilds hips, legs, trunk, left arm and follow-through, and writes a new clip into a copy of the GLB in `<P>/work/`. Film old, new and donor side by side, every frame, from the victim's eyes, quarter and side; then the energy and trace numbers.
4. Axe, bracers, harness, belt in grey (Blender), pictures beside the sprite; then the rig plan.
5. Report at STOP 0, at most 25 lines. **Do not model the body** before the lead passes on the results of `mm8_m488`.
