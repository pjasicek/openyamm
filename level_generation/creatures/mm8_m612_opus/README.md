# mm8_m612_opus: the gog (MM8 ids 160-162, MM7 ids 274-276)

Hand-modelled rebuild on the Opus route. Worker: Claude subagent, lead H. Task: `../opus_wave/lead_messages/mm8_m612.md`. State and next step: [HANDOFF.md](HANDOFF.md).

## Steps (all numpy, `python3 scripts/<x>.py`; `scripts/s5.sh` runs 1 to 7, `scripts/s6.sh` 5 to 10)

| Step | Script | Writes (`work/`) |
|---|---|---|
| 1 body, proportions of the bitmap | `body.py`, `tune.json` | `body.npz`, `body_rig.npz` |
| 2 cage: ears, open jaw, tail | `cage.py`, `head.json` | `cage.npz` |
| 3 skin with three-toed feet | `skin.py`, `foot.py`, `foot.json` | `skin0.npz` |
| 4 sculpt | `sculpt.py`, `brush.py` | `skin.npz` |
| 5 horns, claws, teeth, goatee, tail tip | `parts.py`, `parts.json` | `high.npz` |
| 6 game mesh | `low.py`, `low.json` | `low.npz` |
| 7 skeleton and weights | `skel.py`, `rig_mesh.py` | `rig.npz` |
| 8 clips | `clips2.py [names]` (imports `clips.py`, `stand.py`, `kit.py`, `rt.py`) | `clips.npz` |
| 9 folds | `folds.py fix` flips edges whose triangles turn over in a clip (dark notches at ankle and elbow); must run before the UV freeze | `rig.npz` |
| 10 clay GLB | `export_clay.py` | `../export/clay.glb` |
| Gates | `gates.sh`, `see_through.sh`, `motion.py` (planted feet, stretch, tail and beard in the body), `look_turn.py` (head turned to the limits of the look nodes), `measure.py` (limbs of the finished mesh), `heights.py`, `headcmp.py` | `logs/gates/`, `logs/` |
| Boards of STOP A | `compare.py`, `boards.py`, `boards2.py`, `audit_board.py` | `../review/stopA/` |

`scripts/s6.sh` runs from step 5 to the gates, `scripts/full.sh` the same plus light test, films and boards (about 10 min).

Donors: `donor.py` samples rigs to `work/donor_*.npz`; their names are only in the git-ignored `work/donor_clips.json` (keys D, T, I, L: four demon and beast rigs; H: local humanoid set).

## Decisions

- Size: metres; Standing with horns is 1.704 m = 220 native pixels, so the installed scales stay.
- Head, horns, ears, tusks, goatee, spikes, tail and feet follow the bitmap, not the masters (three horns, scales, tail spines and barbs are inventions).
- Attack: donor L (claw blow) for trunk and arms with the hips earlier and the hands later, own feet, hands, head and tail. Rejected: D (whole body turns away, hand ends too low), T (crouches on all fours, face to the floor).
- Cast: donor H (both hands thrown forward), our own milder crouch. Rejected: C2 (one hand; the row releases from both) and C3 (both hands, but he rises and leans back at the release, no weight behind it). Board: `../review/stopA/5_donors_Cast.png`.
- Hit and Death: donor I for the arms of Hit and the first pictures of Death; the fall, the legs and the corpse follow the bitmaps.
- Walking, Walk2, Running: own feet on the eight bitmap pictures of the walk; no donor has the high kick with a flat plant.

- The native side views are taken from HIS RIGHT: compare the raw `m612*1..3` with our azimuths -45, -90, -135, unflipped.

## Shared tools that did not work for this model

- `claude_shared/look_check.py` hides every mesh with `lod` in its name: on `Body_LOD0` it films an empty room and cannot fail. Own test: `look_turn.py`. Other models with such a node name are affected too.
- `trace.py`, `arm_in_body.py`, `cloth_motion.py`, `arm_spin.py` have other models hard-coded; `motion.py` and `scan.py` do their job here.

## For the lead: regression case `mm8_gog_actor_models_keep_native_tiers_and_palm_fire`

- Clip lengths as it expects. The r_hand offset is hard-coded as {0.0272, 0.1923, -0.0053}: our joint axes differ, so the measured offset is another one (printed by `export_clay.py`) and the case has to follow.
- Impact times change: Attack 0.733 s (was 1.036), Cast 0.80 s (was 1.0).

## Paint (since 28 December, "scales and a wicked face")

Two stages, both painted on the OLD face (`work/paint_base/`), so the later moves of the face carry the paint along and the UVs stay:

1. `merge.py`, `compose.py` (`paint.sh all`): the painted views -> `work/stage/*.npz` (2.5 GB, deleted at the end, comes back in about 10 minutes, with `work/raster_*_2048.npz`).
2. `skinlay.py [out dir] [settings laid over scales.json]` (`paint.sh skin`, 5 minutes, 16 GB): `work/stage` -> `work/maps` and `ramps.json`.
   - `muscles.py`: the large forms as drawn grooves (tables FRONT, BACK, ARM, LEG: points, strength, width in mm); each has a sharp lit side and a soft shaded one and runs out at both ends. Since the calm skin (`"strokes": "calm"` in `scales.json`) only the few edges the sculpt has are used, and `bulge()` gives each large limb muscle one smooth slope. `python3 muscles.py` alone draws them on grey skin (`work/tmp/mus.jpg`). Rule of the lead: dark is only ever a line or edge of a form, never a round or cloudy patch; so the wide hollows of the sculpt (`work/curv.npz`) shade nothing on the body.
   - `scales.py`: about 12 to 16 mm plates laid out in space on the fine skin; on the body each overlaps the next one (`over`), on the head they lie side by side. Sizes per part, stretch, rim, slope and relief: `scales.json`.
   - The groove value is averaged per scale, so the lines run across whole scales and do not look drawn with a pen.
3. `shape3.py` with `shape3.json`: brows, cheeks, lips, fangs, jaw (5.5 degrees open) from `work/paint_base/rig.npz` -> `work/rig.npz`, `work/frozen/`. After it: far levels again.
4. `paint.sh glb` -> LOD0 only, then `reduce/ready.sh` (below).

Fast lit pictures without Blender: `tiermaps.py <maps dir>`, then `fastview.py <out.jpg> <maps dir> <a|b|c> <px> clip:frame:az:el:x,y,z:size ...`.

## Far levels and shadows (`scripts/reduce/`)

Targets, cone sizes, weights and texture sizes per level: `levels.json`. Order after any change of LOD0, a clip or the paint:

1. `scripts/paint.sh glb` writes `export/mm8_m612.glb` with **LOD0 only**. It must always be followed by step 4.
2. Shape or clips changed: `shape.py <level> work/reduce/s<level>.npz` for 1, 2, 3 (collapse measured on posed frames; horns, claws, spikes, tusks and the arrow are rebuilt as simple closed cones from LOD0's own rings) and `uv.sh 1 2 3` (own UVs, about 4 minutes, in the background). Look for `fell back to the xatlas packer` in `work/reduce/tmp/u*.txt`: the packing is then poor (35 instead of 65 percent), run it again.
3. `bk.sh 1 2 3`: bakes colour, relief, mask and the glow of the eyes from LOD0's two atlases.
4. `ready.sh`: LOD0 plus far levels to `work/reduce/final.glb`; copy that to `export/` and `ready/`, renew `ready/SHA256SUMS`.
5. Checks: `holes.py <0..3> <glb>`, `geomgate.py <glb> <glb>`, `../opus_wave/same_but_lods.py`, `../opus_wave/check_glb.py`; in the game `film.sh <tag> <glb>` (needs `scripts/private_game.sh` and `scripts/candidate.sh`), then `lodsheet.py`, `switch_sheet.py`, `shadow_sheet.py`.

`T=b_` before `uv.sh`, `bk.sh` and `ready.sh` builds a second candidate beside the first. Closer look without the game: `LEVEL=<n>` for `tview.py`, after `tiermaps.py <n>`.

## State

Finished 28 December 2026 with all levels, the scaled skin and the new face; `ready/` (GLB sha256 adab20963e5c) can be installed, nothing is installed yet. See `HANDOFF.md`.
