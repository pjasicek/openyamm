# MM7 sorcerer with staff, mm7_m274 (Opus wave)

Rebuild of Mage A/B/C (MM7). Contract: `../opus_wave/BRIEF.md`. The user's words about the old one: body and head textures terrible, face not one
continuous skin tone, seams; the beard follows the tier, the scalp hair does not. So: one skin without a seam, beard and scalp hair one colour per tier.

## State
Installed 2026-12-23 on the lead's word (candidate c8: LOD1-3 rebuilt against the dark dashes in the run, then a Jog with a calmer head); waiting for the user's verdict. 0 of 60 Meshy
credits used. How to go back, what is where: `HANDOFF.md`. Results: `work/logs/`, pictures `review/installed_old_new.png`, `review/g_lod3.png`, `review/B_*.png`.

## Decisions
- Jog: the trunk turns about its own leaning line, not about the vertical (`steady()`), or the head swings 8 % from side to side.
- The staff is in his LEFT hand (native sprites, masters and the installed model agree); the free right hand casts. The donor holds it in the right, so
  every donor clip is mirrored.
- Tiers: A green robe, magenta cape, ginger; B violet robe, dark red cape, dark grey; C red robe, dark red cape, white. Hair and beard share one region.
- `mm7_m274_staff.glb` is also used by two Xeen rows and one Rise of Baa row: never replace it, a new staff gets the name `mm7_m274_staff_opus.glb`.
- Skirt and cape are drawn as uneven tube folds, not simulated: an open sheet swings apart in the cloth solver. The bodice is simulated, the sleeve
  bells are drawn on it.
- The engine culls back faces: cape, sleeves, skirt edge and collar carry their own lining.

- One skin object from the crown to under the collar, no seam at the neck. The sideburns run up into the scalp hair.
- Openings: robe, inner robe, cape, mantle and bells have coarse linings; each bell is closed by a ring round the forearm. The bell lining starts
  10 cm beyond the elbow: closer, it breaks through when the arm folds.
- Clips come from one donor (named in the task) except the staff's own path in Strike, Cast, the gaits and Death, which is authored, and the feet in
  Walking and Jog, which are authored at a constant ground speed (`steps()` in `clips.py`): the donor's feet change speed while they stand.
- The cloth is solved offline (`cloth.py`) and written into the bones: 10 skirt, 5 cape, 2 sleeve and 1 beard chain.
- Binding (`scripts/bind.py`): attack_ranged Attack .533 s, attack_melee Strike .60 s, Cast .733 s, walk stride 1.294, run stride 1.846 in model units (the engine applies the scale itself),
  look yaw 25 (the beard meets the collar at 35). Native blow at .625 s, so the wind-ups play at .85, .96 and 1.17 of their speed.
  Ranged attack lights and releases only at the right palm, the cast only at the staff head: two lights at once hid where the spell comes from.
- Paint: Codex painted four straight views of each of seven sets whose parts never hide each other (face, beard, robe, cape, gold, both hands;
  `references_repaint/`), projected onto the frozen UVs. Gold borders are cut by distance to the garment's own edge (`bands.py`), the moons and stars are
  exact shapes in the cape's unfolded cloth (`merge.py`), so both stay sharp. Eyebrows are painted only and share the hair's dye mask.
- Dye regions: head = hair, beard, braids, brows; body = robe (with inner robe and linings), cape (with lining and collar). Colours in `tune.json`.
- The black slits in Blender's pictures of the cape were its coarse lining standing out through the fold troughs. Back faces, so never drawn in the game, but Cycles let them cast
  shadows, and the baked occlusion had the same streaks. Fixed in the shape (`lining_in.py`) and in the shading (`compose.py`).
- The braids start in the beard below the rope collar (`braid_root.py`); above it they had to pass through the collar.
- The inner robe has no hidden sides (`cut_inner.py`): they cut through the robe's folds when the knees bend.

## Commands (scripts/)
`par.sh "script args" ...` runs Blender steps through the shared slots, `srv.sh` on the second machine; logs in `work/logs/`. Order: `body.py`,
`suit.py`, `garments.py top|skirt|cape`, `parts.py`, `head.py`, `high.py`, `low.py`, `rig_mesh.py`, `clips.py`. In one go: `work/build8.sh` (from the head
on) or `work/build9.sh` (from the game mesh on), both with every check and picture.
Checks: `gate.py` (staff, hands, sleeves, cloth, legs, beard, floor, wrist), `motion.py` (feet, gait speed, head turn), `traj.py`, `holes.py`
(see-through, front faces only). Pictures without Blender: `look.py`, `strip.py`, `turn.py`.

Paint and export: `repaint_views.py`, `codex_repaint.sh <set>`, `project.py`, then `build.sh [merge|compose]` (maps, LOD0, tiers), `lods.sh`,
`candidate.sh`, `shoot.sh <name>`. `staff_uv.py` and `staff_glb.py` make the staff.

## Results (first install, 2026-12-23; lighter levels since: "Reduced levels")
Triangles 11,929 / 6,591 / 2,994 / 1,799, staff 1,048. Checker no FAIL, gait gate PASSED, skinning test at most .4 mm (six braid vertices), game validation 0 refused.
See-through, share of the rays: LOD0 below .07 % in every clip, Death .55 %; LOD1 below .1 %, Death .17 %; LOD2 below .19 %, Death .17 %; LOD3 below .14 %, Death .16 %.

## Reduced levels (installed 2026-12-23 18:40, model and staff only)

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 |
| --- | --- | --- | --- | --- |
| Colour, before -> now | 11,929 (kept) | 6,591 -> 5,489 | 2,994 -> 2,444 | 1,799 -> 1,197 |
| Shadow, before -> now | 11,929 -> 2,096 | 6,591 -> 1,197 | 2,994 -> 796 | 1,799 -> 496 |
| Staff (`mm7_m274_staff_opus`) | 1,048 (kept) | none -> 398 | none -> 200 | none -> 158 |

- **`build.sh` and `lods.sh` alone bring the heavy levels back.** After them (or after new clips) run `scripts/reduce/make_m274.sh`. It starts from `work/reduce/before/source_mm7_m274.glb`: put the new heavy file there first. The mesh, rig
  and UVs must be the frozen ones, because `scripts/reduce/kept_m274.py` holds the chosen triangles by their numbers. The shared tools are in `../mm7_m170_opus/scripts/reduce/`.
- Staff: `../mm7_m170_opus/scripts/reduce/weapon_lods.py work/reduce/before/source_mm7_m274_staff_opus.glb scripts/reduce/staff_steps.npz,scripts/reduce/staff_follow.npz <out> 398 200 160 --min 0:3:46,1:3:40`.
- Limits found: LOD1 shows black specks on the sleeve below 4,500 body triangles (without the linings); LOD2 at 2,080 loses the gold cuff; LOD3 at 1,100 breaks the belt; the staff's LOD3 at 120 loses the gold sleeve under the gem.
  LOD0: within 2 mm and 15 degrees only 1.6 % could go.
- **Known, accepted by the lead:** LOD3 differs from LOD2 more than before (mean 9.13 -> 10.59, IoU .9831 -> .9756), LOD1 from LOD0 in the outline (.9924 -> .9897). More see-through rays: LOD1 .10, LOD2 .24, LOD3 .44 %; in the game one
  opening of about 15 px was found, under the mantle rim at LOD1 during the fall. The winding check names one closed part of the staff as inverted; it was so before, now on every level.
- Films old beside new: `work/reduce/sheets/`. Installed: `review/ingame/inst_reduced/`. Backup: `work/reduce/before/`; `../mm7_m170_opus/scripts/reduce/install_two.sh mm7_m274 mm7_m274_staff_opus back` installs the old model and staff again.

## For the lead: regression case
Model `mm7_m274.glb`, mesh node `M274`, attachment `mm7_m274_staff_opus.glb` on node `Staff`, rows Mage A, B, C (ids 292, 293, 294). Clips: Standing 3.00 s,
Walking .80, Jog .60, Attack 1.40 (blow .533, palm_right), Strike 1.40 (.60), Cast 1.60 (.733, staff_head), Hit .70, Fidget 2.60, Death 2.30, Dead 1.00.
Strides 1.294 and 1.846. The old `mm7_m274_staff.glb` must stay: two Xeen rows and one Rise of Baa row use it.

## Late additions
- `crown.py` runs the painted strands over the top of the head. The ring that closes the collar round the neck is `work/geo_plug.npz`, added by `export.py`.
- `build_far.py`: belt, medallion, stone and collar have their own triangle budgets in LOD2 and LOD3, the braids in LOD2. In LOD3 every garment and limb has one (table `FAR`).
- LOD1-3: cloth is reduced over the poses of all clips (`posed.py`), and its lining is the same reduced cloth turned round, so the layers bend together (`layers1.py`, `TWIN` in `build_far.py`).
  Reduced apart in the rest pose they tore in the run and in Death. `dash.py` measures it.
- The Attack has no second, weaker glow at the staff head: `glow_scale` is one number for all sockets of an event, so that needs code.
- `gates.sh <glb> [LODs]` runs checker, skinning test, gait gate and see-through. `weak.py`: texels no view sees well. `skin.py`: tone and detail of the skin.
