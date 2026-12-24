# mm8_m472, the MM8 necromancer: hand-over

State: **installed on 24 Dec 2026**, disk cleaned; then the plate's belly was changed, which is a **private candidate** (`export/mm8_m472.glb`, `work/cand/`) and not installed. What follows about the file is the installed one: Installed file: sha256 `517f11fd8a10...` (whole value in `README.md`), 11,964 / 5,065 / 2,148 / 1,227 triangles. Meshy credits used: 0.

The UVs are frozen (`work/frozen/`). Any change of the mesh, `uv.py` included, means new bakes, projection and maps.

Order of work: `opus_wave/BRIEF.md`, then `opus_wave/lead_messages/mm8_m472.md` (wins), then this project's `README.md`.

## Go back to the old model
`python3 scripts/backup.py restore` copies the old source, the old cooked model with its 12 textures and the three old rows of `actors.yml` from `work/before_install/` back (temp file and rename, other rows untouched). **It has never been tried.** It does not remove the new model's textures, and a regression case changed for the new clips and `Skirt0_3` must go back too. `work/before_install/` is git-ignored: this PC has the only copy of the folder.

## What the clean-up of 24 Dec 2026 removed
Kept: `export/`, `work/before_install/`, `work/frozen/` (mesh, rig, clips, UVs, detailed figure), `work/maps/`, `work/lod0.glb`, the collapsed levels in `work/lod/`, all bakes, the Blender files of the parts, `references_*`, the views given to the painter and `references_repaint/`, every sheet in `review/` and `work/reduce/sheets/`, and the game runs `before`, `before_fight`, `inst`, `inst_fight`.

| Removed | Comes back with |
| --- | --- |
| `work/raster_*.npz`, `work/repaint/proj_*`, `paint_*`, `al_*`, `work/lod0_base.glb`, `lod0_tiers.glb` | `bash scripts/build.sh project`, about 75 s, in a heavy slot. **Run it before `build.sh compose`, `build.sh merge` or `weak_map.py`.** Tried: maps and `lod0.glb` come out byte for byte the same |
| `work/lod/built.glb`, `baked.glb`, `bake/` | `scripts/lods.py` without level names. Tried from the kept `work/lod0.glb` and levels: the GLB has the same sha256 as the installed one |
| `work/cand/` (private mount with the new rows) | `bash scripts/candidate.sh`; needed before `ingame.py --cand` and `scripts/reduce/` |
| `work/reduce/before`, `cand`, `film`, `mount` | copy the model to compare with to `work/reduce/before/mm8_m472.glb`, then `scripts/reduce/lod1.sh <tag> <n>` (b was `lod1.sh b 1290`; a cannot be repeated exactly, its held parts were fewer) |
| `work/high.blend` | the same file is `work/frozen/high.blend`; `high.py` writes it |
| four rejected donor samples | `donor.py`; not used by any clip |
| the game runs s1 to s6 and t1 to t3 | `bash scripts/last.sh <run>`; their sheets are in `review/` |

## Rebuild from nothing
All steps are scripts in `scripts/`, results in `work/` (git-ignored). `any.sh` runs a command on the second machine or in a heavy slot here; `steps.sh` runs Blender scripts one after another.

    bash scripts/any.sh bash scripts/steps.sh "body.py" "cuirass.py" "robe.py | head.py" "hair.py" "low.py" "dump_body.py"
    bash scripts/any.sh bash scripts/donors.sh
    ../claude_shared/gltf_venv/bin/python scripts/rig_mesh.py      # weights and joints -> work/rig.npz
    ../claude_shared/gltf_venv/bin/python scripts/clips.py         # clips and cloth -> work/clips.npz, 2 min; clips.py Attack Cast: only these
    ../claude_shared/gltf_venv/bin/python scripts/drape.py clips_t.npz   # Death's hem, feet, cords; reads work/clips.npz, 1 thread is enough; then copy work/clips_t.npz to work/clips.npz
    ../claude_shared/gltf_venv/bin/python scripts/gate.py          # mesh tests on every frame
    bash scripts/checks.sh                                         # plain GLB, both gait gates, check_glb, see_through, look check

`work/donor_clips.json` holds the donors' clip names (never in git): keys blow, spell, hit, fidget, death, walk, run. `rigs` names the two donor rigs (a robed caster, a robed walker).
After an edit wait 15 to 20 s before a run on the second machine, it may read the old file.

`drape.py` is not repeatable: run it once on fresh output of `clips.py` (the last such file is kept as `work/clips_stopB.npz`). `export.py` reads `work/frozen/clips.npz`, the gates read `work/clips.npz`: keep both the same.

`model.sh` runs body-independent steps cuirass to low in one go and leaves two clay sheets in `work/tmp`.

`freeze.sh` shows how mesh, clips and UVs were frozen.

## From the frozen UVs to the GLB
    bash scripts/bakes.sh                       # normals and ambient occlusion, 16 GB, only after a change of the high mesh
    bash scripts/codex_all.sh                   # painted views, only if a set must be painted again
    bash scripts/build.sh project               # paint -> maps -> work/lod0.glb; `merge` or `compose` starts later (tune.json only needs `compose`)
    python scripts/lods.py LOD2 LOD3            # -> export/mm8_m472.glb; named levels are collapsed again, the others come from work/lod/
    bash scripts/candidate.sh                   # cooks a private candidate into work/cand (nothing in assets_dev)
    bash scripts/stop_b.sh                      # textured pictures review/B_*.png
    bash scripts/stop_b_game.sh s1              # every game sequence and the sheets review/B_ingame_*.png
    bash scripts/final_gates.sh                 # check_glb, clip seconds, installed gait gate, see-through per LOD
    bash scripts/mesh_gates.sh                  # neck, look limits, every frame, gait, paths of the hands
    bash scripts/last.sh <run>                  # everything from lods.py to the game sheets in one go, about 12 min
    python scripts/case_values.py               # the values for the lead's regression case
    python scripts/weak_map.py                  # where the paint is guessed

`python` is `../claude_shared/gltf_venv/bin/python`; `lods.py` belongs into a heavy slot (`opus_wave/heavy3.sh 8`).

## Belly of the plate
    bash scripts/belly.sh shape      # detailed plate, game mesh, bakes, maps, work/lod0.glb; heavy slot of 12 GB, about 3 min
    bash scripts/belly.sh paint      # only paint and maps
    python scripts/lods.py           # levels and far maps, about 7 min; then candidate.sh, final_gates.sh, mesh_gates.sh
    bash scripts/belly_game.sh       # game pictures of the candidate and the installed model; then belly_sheets.py
- Starts always from `work/belly/base/` (installed mesh and bakes) and `work/frozen/paint_Body.npz` (first paint), so it can be repeated. `work/frozen/rig.npz` and `geo_Body.npz` already hold the new belly.
- `work/before_belly/` (only on this PC) has the installed GLB, cooked GLB, textures, `actors.yml` and the old maps, scripts and frozen files.
- To go back inside the project: copy `work/before_belly/project/frozen/rig.npz` and `geo_Body.npz` to `work/frozen/` and `work/`, `Body_normal.png` and `Body_ao.png` to `work/`, and move `work/belly/` away; then `build.sh project`, `lods.py`. Not tried.
- Install: the rows of `actors.yml` stay as they are. `backup.py` would refuse a second install, so move `work/before_install/` away first (it is the only copy of the model before this one: keep it).
- Candidate: sha256 `2dc78972cccdff073604c23e5798d89aa3b75b5c4edf86053fc13097c9b07e5a`. Gates as for the installed file; see-through 11 / 195 / 1,963 / 3,289 rays (installed 11 / 186 / 1,957 / 3,288).
- Traps: `export.py` numbers the vertices by their normals, and the saved levels in `work/lod/` count on that order, so it sorts by the installed normals. The far unwrap depends on positions, so `unwrap_far.py` lays out with the installed ones. `tview.py` takes the colours from `work/maps`: to show another state set `MAPS=<folder>`, or the old mesh appears in the new paint.

## Lighter LOD1
`lods.py` takes `LOD1_REST=<n>` (triangles of LOD1 outside the held parts, before the lining) and `LOD_OUT=<file>`. Held at the triangles of `work/lod/LOD1.npz`: face, hair, hands, cords, knots, skulls, rims, collar, closing pieces.
`bash scripts/reduce/lod1.sh <tag> <n>` builds a candidate in `work/reduce/cand/<tag>`, films it in the game against `work/reduce/before` (frozen poses, 550 px, corpse 825 px) and writes numbers and `work/reduce/sheets/lod1_<tag>.png`; `scripts/reduce/pair.py` shows LOD0, old and new side by side.
Tried on 2026-12-24 and not taken: 4,207 (rims free too: waist roll and shoulder rim break) and 4,429 (rims held: in the corpse the far shoe becomes a lump, the waist cord gets a gap). LOD1 stays at 5,065; `LOD1_REST` is unset. A later try would have to hold the shoes and the plate's lower edge as well.

## Install, done by the lead
`bash scripts/install_all.sh LEAD_SAID_INSTALL`: backup of the old model and rows, `install_model.py`, the three rows of `actors.yml` (`bind.py`: clips, strides, blow times), validation. Run on 24 Dec 2026: three rows, 21 lines changed (`work/installed_diff.txt`), validation in `work/logs/validate.txt`. `backup.py` keeps the first backup and would refuse a second install ("installed files differ from the backup"): move `work/before_install/` away first.

## Pictures
`film.py` draws strips without Blender (seconds): `film.py out.png Attack:right:12 Standing:front@R:f0 res=300`; views and close-ups are explained in its head. `traj.py` draws the hands' paths.

`review.sh` rebuilds every picture in `review/`; `full.sh` = clips and the three mesh gates; `final.sh` = `full.sh`, `checks.sh`, `review.sh` (about 12 min).
`clips.py` simulates in five processes; a full rebuild takes 5 to 6 min. After a change of the mesh always run `rig_mesh.py` first (`round.sh` does).

## Traps found here
- A gate that is clean does not see everything: the neck came through the jaw on strong nods (now `chin_gate.py`), the waist rolls floated off the plate at the sides (`seat` in `low.py`), a run with curled fingers read as thumbs up.
- Repeated clearing passes add up: points held by another joint can never be solved by the chain, so every chain's correction is capped (`CAP` in `cloth.py`). More shoe passes lift the hem of the robe.
- The stride in `actors.yml` is the measured one, with no factor. The walk must be authored between 1.42 and 2.36 m/s, the run between 2.83 and 4.72, or the installed gait gate fails.
- The release belongs just after the hands' top speed (Attack .67 s, Cast .73 s), not where they stop.

- Far textures: the nearest surface is often another part (a skull on the robe, the lining on a finger). `transfer_far.py` reads only the texel's own part.
- The LODs lost the robe's black ceiling once and showed about 30,000 holes from below: always read the totals of all four levels in `work/logs/fin_see_LOD*.log`.
- LOD3 needs about 90 triangles in the face, or the cheek folds in and the nose tip turns black; the last ring of each cord needs weight, or the skull floats below it.
- Robe and lining share their places, so ambient occlusion and preview renders move the vertices a little along their normals (`bake.py`, `tview.py`).

## Next
The lead decides on the belly candidate. The regression case values in `README.md` are not touched by it.

## Open points
- `see_through.py`: 11 of 5.25 million rays at LOD0, 186 at LOD1, 1,957 at LOD2, 3,288 at LOD3 (mostly seen from below, at the edge of the cuirass and at the ceiling inside the robe).
- Death, while he lands: hair 9 mm in the back plate (f24), one shoe 4 mm through the robe (f29), hem 6 mm in the floor (f29 to 34). Lying still, everything is within its limits.
- Hair: on his right a tick of a few pixels is left at ear height where the slit was (a crease in the mesh's normals).
- Signs in motion (`signs_motion.py`, ten frames in a row): no flicker, they keep place, size and brightness; the hanging cords are thinner than a pixel there and break into dots.
- At the corner of both look limits the neck sinks 2 to 4 mm into the neck rim in Cast, Fidget and Hit.
- Texel density: spread p90/p10 is 2.96 on the body (the shoes and hidden parts are small on purpose), the target is 1.3. The head's atlas is 63.0 % full, the target 65 %.
- LOD3 at close range: shoulder rims ragged, small signs only dots, the skulls on the cords plain blocks. It is meant for far bodies.
