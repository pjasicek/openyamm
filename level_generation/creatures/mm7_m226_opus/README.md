# MM7 bandit (`mm7_m226`), rebuilt by hand in Blender

Ids 256 Robber (green), 257 Raider (blue), 258 Bandit (red). One melee attack, no spells. Contract:
`../opus_wave/BRIEF.md`, notes `../opus_wave/BATCH2_NOTES.md`, the lead's task
`../opus_wave/lead_messages/mm7_m226.md`. State: `HANDOFF.md`.

**Installed 2026-12-24** (body, falchion and the three rows of `worlds/mm7/models/actors.yml`).

## Decisions (the native sprite wins over the HD masters)

- Bare, clean-shaven face above a green roll collar. No scarf. Black hair combed back, one curved lock over the
  forehead, ponytail that stands off the neck.
- Body 1.70 m, so the installed scale (99.0) stays.
- No scabbard on the back (the master invented it). Curved yellow sheath and knife on his right hip, small knife left.
- Shoulder collar: a leather plate with a steel rim and a point beyond each shoulder, green flaps under the points. It is
  rigid with the upper spine at neck and chest (joint `Collar`); each wing swings about a hinge beside the neck (joints
  `Wing_L`, `Wing_R`). `wings()` in `clips.py` finds the smoothest swing per clip that neither cuts the sleeve nor
  stands off the shoulder (at most about 25 degrees). Judge it with `hand_gate.py` ("rim", "plate") and `st_armhigh.png`.
- The upper arm never rises above level; the forearm carries the blade over the head.
- The neck runs down inside the roll collar as skin; the collar's inner end closes round it in one ring.
- Studs, lacing, straps and bands that do not break the outline are high-detail objects named `bake_*`, for the bake only.
- The installed `mm7_m226_sword.glb` is shared with `rob_recruit` and must not be changed. The new falchion is
  `mm7_m226_sword_opus.glb`, for this character alone.

## Build order

Run each through `scripts/any.sh bash scripts/steps.sh "<script> <args>" ...` (server first, else the local heavy lane;
`|` inside a step runs scripts side by side). Logs are in `work/logs/`; temporary files stay in `work/tmp/`.

| Step | Script | Writes |
| --- | --- | --- |
| body | `body.py` with `shape.json` | `work/body.blend`, `body_joints.json`, `grip.json` |
| suit for the cloth | `suit.py` | `work/suit.blend` |
| head and hands | `head.py` | `work/head.blend`, `skin_cage.npz` (numbers are the MakeHuman body's own) |
| cloth (about 140 s, run in the background) | `cloth.py jerkin`, `cloth.py trousers` | `work/cloth_*.blend` |
| hard parts | `parts.py` | `work/parts.blend`, `yoke.npz` |
| hair, lock, ponytail | `hair.py` | `work/hair.blend`, `tail.json` |
| falchion | `sword.py` | `work/sword.blend`, `sword.npz`, `export/mm7_m226_sword_opus.glb` |
| detailed mesh | `high.py` (cloth folds, quilting, seams and leather in `detail.py`) | `work/high.blend` |
| game mesh | `low.py` (face loops in `face_low.py`) | `work/low.blend` |
| rig and weights | `rig_mesh.py` | `work/rigged.blend`, `rig.npz` |

These run with `../claude_shared/gltf_venv/bin/python`, without Blender:

| Step | Script | Writes |
| --- | --- | --- |
| grip | `grip_fit.py` | `work/grip_close.json` |
| clips (about 6 min) | `donor.py` (donor poses), `clips.py` with `plant.py`, `calm.py`, `corpse.py` | `work/donor.npz`, `clips.npz` |
| cloth under the arms | `relax.py` after `clips.py`: spreads the edges the clips stretch; then run `clips.py` once more | `work/rig.npz` |
| plain GLB | `export_plain.py` | `export/mm7_m226_plain.glb` |

`rig_mesh.py` writes plain weights, so `relax.py` and `clips.py` follow it every time.

The server reads this disk through sshfs and keeps file sizes for about 20 s: wait 25 s after writing a file here before
a server job reads it, or it gets the file cut at its old length.

Donor and library clip names are kept only in `work/donor_clips.json` (git-ignored), never in tracked files.

## Paint, tiers and far levels (the UVs are frozen in `work/frozen/`: never run `uv.py` or `uv_sword.py` again)

| Step | Script | Writes |
| --- | --- | --- |
| bake | `bake_all.sh`, `matcol.py` | `work/*_ao.png`, normals, material map |
| views for the painter | `repaint_views.py`, `codex_repaint.sh <set>` | `references_repaint/<set>_<view>.png` (15 sets of 4) |
| paint to maps | `build.sh [project, merge or compose]` (`project.py`, `merge.py`, `compose.py`, `export.py`; settings `tune.json`) | `work/maps/`, `work/lod0.glb` |
| neck plug | `plug.py` (19 triangles under the neck, added at the export) | `work/plug.npz` |
| levels and falchion | `lods.sh` (`far`: keep LOD1): `lod_weights.py`, `qem.py`, `reduce/lod1.py`, `lod.py` with `far_budget.json`, `sword_glb.py` | `export/mm7_m226.glb`, `mm7_m226_sword_opus.glb` |
| candidate | `candidate.sh` (cook, `bind.py`; installs nothing) | `work/cand/cooked`, `actors_rows_proposed.yml` |

- **The falchion's blade is not painted from pictures.** The picture service refused that set twice, so `merge.py` makes
  it: brushed steel, fuller, bright bevel. Only the hilt (set `grip`) is painted.
- The forelock and the crown fill from hair paint and strands made in `merge.py`: the face pictures show no lock there.
- The boot top at LOD2 and LOD3 is its own closed ring, set on the reduced shaft by rays (`cuff()`, `hit()` in `lod.py`).
- `lod.py`: skin, hair, plate and rim are reduced as one half and mirrored. LOD3 keeps LOD2's face: with fewer triangles
  the shade under the nose read as a moustache. Hidden faces go only three rings inside the visible edge.

## Lighter distance versions (installed 2026-12-24)

Triangles LOD0 / 1 / 2 / 3: body 11,956 / 4,799 / 2,366 / 1,577 (first install 11,956 / 5,399 / 2,664 / 1,577), shadow 1,219 / 1,219 / 719 / 400 (2,361 / 2,361 / 1,436 / 1,436), falchion
596 / 220 / 160 / 110 (596 / 280 / 160 / 110).

- `lods.sh` builds the light levels. The budgets that differ from the tables `B` and `I` in `lod.py` are in `scripts/far_budget.json`; without that file the first, heavier levels come back.
- LOD1 is made in two steps (`qem.py` to 5,400, `reduce/lod1.py` to 4,800). Face, hair, hands, belt and boot buckles, horns, spikes and studs keep every triangle: without that the boot buckles smear.
- LOD2: collar, plate rim, boots and all inner sides keep their first budgets. A lighter collar shows the neck at its sides, a lighter rim opens gaps under the plate.
- LOD3 stays as first installed: every lighter version opened the boot tops, thinned the ponytail's root, or saved under 8 %.
- The shadow meshes have budgets of their own (`S1`, `S2`, `S3`) and no longer follow LOD2 and LOD3.
- The falchion loses its tip below 160 triangles at LOD2 and gets a bent blade below 110 at LOD3.
- Tools: `scripts/reduce/` (`build.sh`, `films.sh`, `cmp.py`, `gates.sh`, `switch_film.py`). First installed files: `work/before_reduce/` (way back: `HANDOFF.md`, never tried).

## Checks

- `bash scripts/gates.sh [clip ...]`: `hand_gate.py` on every frame. "cloth through belt" and "cloth through hanging
  belt" already read 29 mm in the rest pose and are ignored.
- `extra_gate.py`: grip depth and stretched edges.
- `bash ../opus_wave/heavy3.sh 12 bash scripts/glb_checks.sh <glb> <name>`: `see_through.py`, `look_check.py`,
  `check_glb.py`. Then both gait gates (`../claude_shared/gait_gate.py`, `../claude_shared/postprocess/gait_gate.py`).
- Pictures: `shot.py`, `strip.py` (camera can follow a joint: `Attack:front@B_Neck:.2,.3`), `stop_a.py` for the report.
  A close-up drops triangles outside its frame, so judge gaps on a frame wide enough to hold the whole plate.
- Everything after `build.sh` in one go: `finish.sh <run>`.
- The finished file: `final_gates.sh` (all gates; `clip_seconds.py` compares the clip lengths), `film.sh` (any LOD in
  motion), `stop_b_game.sh <run>` (every game picture), `ingame.py ... --lod 2 --face 90` (faces of the far levels).
- `postprocess/gait_gate.py` needs `--set sprint=Sprint --set sprint_stride_length=3.35`, or it judges the old row's 4.105.

## For the lead: regression case

No case in `HeadlessOutdoorDiagnostics.cpp` names this model (searched for `m226` on 2026-12-24). The values for a new one:

- Clip table in seconds: Standing 3.0, Walking 1.0, Running .8, Sprint .5, Attack 51/30, Hit .9, Death 61/30, Dead 1.0,
  Fidget 3.6. There is no `Jog` clip any more: `run` is `Running`. No spells: `attack_ranged` plays `Attack` too.
- Strides: walk 1.66, run 3.1, sprint 3.35.
- Impact: .6 for `attack_melee` and `attack_ranged` (native .625 s). The .76 s of the STOP A report was the end of the cut.
- Attachment: `worlds/mm7/models/mm7_m226_sword_opus.glb` on node `Sword`. `mm7_m226_sword.glb` stays in the package:
  `rob_recruit` (rise_of_baa layer) uses it.
- Body node `M226` with `M226_LOD1` to `M226_LOD3`, materials `M226` and `M226Head`, variants `m226_a` (256), `m226_b`
  (257), `m226_c` (258). Look limits yaw 45, pitch 20. Scale 99.0.
- No such case was written or run by this agent.

## New attack (24 December 2026, user: "at 0.93s he seems to stop ... doesnt seem fluid")

- Cause: the source clip stores one pose twice (.900 and .933 s, again 1.500 and 1.533 s); he froze in the middle of the way back. Check a source clip for equal neighbouring keys before using it.
- Now: the other poses on new times, joined by rotation splines, body parts set off against each other, the blade on its own path from the hit on, left foot down at .53 s. Length 1.70 s and impact .60 s as before.
- Measured, before / now: lowest body speed .60 to 1.20 s 43 / 92 degrees/s, lowest tip speed .8 / 1.6 m/s, wind-up tip 96 / 62 % of the blow. Slightly worse: edge up to 29 degrees off the cut (21), blade to body 184 mm (207).
- Pictures: `review/attack_fix/`, in the game `review/ingame/newattack_fight*`. Way back: `work/before_attack_fix/`.

## Second clip name `Jog` (24 December 2026)

`Jog` plays the same keys as `Running` (`../claude_shared/add_clip_alias.py`). The published content mod The Exiles 1.1.0 binds
`Jog`; without it the game refuses its maps. After a rebuild add the name again before the install.
