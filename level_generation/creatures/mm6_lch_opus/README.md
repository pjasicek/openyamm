# MM6 Lich (`mm6_lch`), hand-made by Opus

Contract: `../opus_wave/BRIEF.md`. STOP B approved, short list done, **installed 2026-12-23** on the three MM6 and the three Xeen liches; waits for the user's verdict.
No Meshy credits used. Backup: `work/before_install/`; back again with `scripts/restore.sh`.

## What the sprite shows (binding)

Gold band with a V dip between the brows, tall stepped gold plaque with a dark notch and a small gem, four pale thin
curved tines. Gaunt skull with red sockets and an open grin. Lilac-grey rusty muscle cuirass with a copper-red bat front
and back, dark hollow at the neck. Near-black flared shoulder wings. Ochre torn sleeves to the middle of the upper arm.
Broad black belt with a big round dragon buckle. Ochre torn loincloth front and back to mid-thigh. Bare thigh bones.
Flared steel bracers with a red gem. Big skeletal hands. Dark chocolate boots with ragged cuff, studs and laces.

Tier colours (A grey steel, B green, C red): bracers, neck rim, buckle ring, gems of crown, chest and boots. Nothing else.

## Decisions

- The installed model's boots were too big and its bones too thin; here the boots are slim and dark, the bones have volume.
- Added for menace: claws, dried sinew, separate jaw, a gash in the plate at his right lower ribs.
- The cloth is two narrow torn strips, front and back, as in the sprite. A first version was a full skirt and hid the
  bare thigh bones; do not go back to it.
- Every bone piece is rigid on one joint. Only cloth, neck cords and thigh sinew have blended weights.
- Donor: LoMM LICH and LICHKING. Donor files and samples stay in `work/` and out of git.
- Finger bones, vertebrae, teeth, cords, tines, cuffs and rings are built from curves or sections: at this triangle
  budget a plain reduction turned them into splinters. Laces, bats and the buckle dragon are paint, not geometry.
- Face: low brow bar, shallow sockets, red embers that fill them. Round deep sockets with small eyes looked startled.
- The jaw branch and the cheek arch are clean closed bars swept through the sculpt (`p_skull.json`), never reduced.
- The breastplate is fitted to the sculpt by `forms.py` (points go where the error is largest; exact round arm holes, neck rim and wound). All its
  faces are turned as one sheet: turning them one by one had left back faces under the chest plates (the dark patch the reviews saw).
- Arm hole: rolled hem bar, ribs behind it, the rib patch starts inside the bar so that nothing opens between them.
- The wound in the plate stays (lead): bent bright edge, dark hollow, ribs.
- `Swipe` is not exported: the binding has one clip per slot. It stays in `clips.py`. Cast is bound for `attack_ranged` too.
- The chewing cords that cross the jaw bone are paint: as geometry they cut through the reduced bone or stood off it.
- Clip timing: hand speed peaks within a frame of the blow and of the release: Attack and Cast both .633 s (1.27 times the native .50 s;
  was 1.53). Rear heel lifts and the pelvis goes forward 8 cm into the blow. `palm.py`: at the release the palm looks 13 degrees off straight ahead, socket 35 mm before it.
- Binding values for install: scale 105.42, stride 1.7039 (Walking), run stride 2.6303 (Running).
- The right sleeves have a sculpt of their own, kept on the left side: `bake.py` mirrors it (it did not, and the right sleeve was flat).
- Paint sets: limbs are painted once, on the left, large and with nothing in front of them, and `project.py` mirrors them; each sleeve has its own set.
- `cords.py` moved the tops of the neck cords into the skull base after the UV freeze (same topology). Run it again after `rig.py`.
- Donor clip names are not in git: `clips.py` works with roles (stand, smash, throw, ...) and reads the names from `work/donor_clips.json`.
- Embers: emission mask `work/maps/eye_glow.png` on the head material, set before the far LODs are built, because these have UVs of their own.
- The bats are pulled back to copper red in `compose.py` (large red areas only); the loincloth's baked relief is softened, its fine swirls read as wood.
- LOD1: the shared builder ate the torn cloth, cuffs and tubes (sleeves shrank at the switch, holes); `lod1_thin.py` puts these parts back whole from LOD0.
- LOD2 and LOD3: a budget per part, no inner shells before the collapse, bracers as plain tubes from their own rim points (`build_far.py`, `shell.py`), textures only
  from the same part (`transfer_far.py`), and a lining of sleeves, boot shafts and bracers afterwards (`line.py`).
- Corpse: `settle()` in `clips.py` lays trunk, crown, both hands and both boots on the ground. Before, he lay on one boot tip with the chest 5 cm in the air. `contacts.py` lists every part.
- `fall()` in `clips.py`: Death is grounded on every frame, knees land before the hips, the kick of the shins is halved. Before, he hung on his toe tips and the boots flew up 50 cm.
- `roots.py`: the ends of the leg sinews go 4 mm into the bone; a closed dark disc (40 triangles) in each sleeve, because one looked through it at the release of Cast.
- LOD2 and LOD3: mouth (two tooth strips, dark sheet behind), neck, jaw branch, crown band and leg bones are laid by hand from LOD0 vertices (`far_parts.py`), and `line.py` gives them their
  final shape: teeth on a smooth arch, LOD3 leg bones a third thicker than real.
- Bend check (`froz.py`, `bend_sheet.py`): sleeves and loincloth do not tear on any LOD (LOD1 has LOD0's cloth). LOD3 had lost the dark niche of the arm holes, so one looked through the trunk
  with an arm raised; it is back (`build_far.py`, `Niche`), installed with `install_2.sh`.
- Walking, user's remark on head movement (23 December): the hips went 12 cm up and down, unevenly, and 10 cm sideways, and the head rode on them. Measured
  stage by stage: the donor gives 5.6 cm up, evenly, and the whole sway; the floor snap in `loop()` made 10.9 cm of it (the toe of the swinging right boot dips 5 cm for a few frames and shoved the hips up), the leg reach 12.3 cm.
  Lowering the hips alone made him creep (standing knee 60 degrees). The hips are held down by the landing leg, so `feet_roll()` lands the boot on its heel, toe up 18 degrees, lifts the heel behind over the ball
  and points the swinging toe down much less; `calm_hips()` then takes the highest curve of three harmonics that both legs allow (5.2 cm up and down, 42 % of the sway); `level()` calms spine, neck and head.
  Hips 95.6 cm on average (94.6 before the repair), knees at mid-stance 44 degrees. Check: `bob_line.py`, `bob_curve.py`, pictures `bob_strip.py` (Blender), `bob_sheet.py`; rows before and after an install: `rows.py`.
- `Xeen Lich E` (`xeen_lch.glb`) took its animation and clips by YAML alias from Xeen Lich C. It now has the same old values written out, or the install would have broken it (`alias_check.py`).
- Linings start on the open edge of the plate, belt and cuff themselves. Separate caps left gaps.

## Steps (all in `scripts/`)

| Step | Script | Output |
| --- | --- | --- |
| Native sheets | `native_sheet.py` | `review/inputs/` |
| HD masters | `codex_masters.sh` | `references_hd/` |
| Donor clips | `donor.py LICH LICHKING` (gltf_venv) | `work/donor_*.npz` |
| Sculpt | `skull.py`, `bones.py <part>`, `armour.py <part>` on `sdf.py`, `skel.py` | `work/s_*.npz`, `work/p_*.json` |
| Torn cloth | `cloth.py strips / sleeve.L / sleeve.R` (plain numpy) | `work/k_*.npz` |
| Visible surface | `visible.py <group>` | `work/v_*.npz` |
| Game mesh, rig | `low.py` (meshlab_venv, `budget.json`), `rig.py`; both: `mk.sh` | `work/s_low.npz`, `s_high.npz`, `rig.npz` |
| Clips and gate | `run_clips.sh [clip ...]` (`clips.py`, `gate.py`) | `work/clips.npz`, `review/gate.json` |
| Untextured GLB | `export.py` (gltf_venv) | `work/clay.glb` |
| Holes | `holes.py [rest or clip ...]` | printed |
| Turned faces | `../opus_wave/check_glb.py`, `see.sh <glb> <tag> [LOD]` | `work/logs/see_*` |
| UVs (FROZEN) | `srv.sh uv.py Head / Body` | `work/geo_*.npz`, `uv_*.blend` |
| Bake | `srv.sh bake.py Head / Body` | `work/*_normal.png`, `*_ao.png` |
| Paint | `srv.sh repaint_views.py`, `paint.sh`, `build.sh [project|merge|compose|export]` | `references_repaint/`, `work/repaint/`, `work/maps/` |
| LODs, candidate, game | `lods.sh`, `candidate.sh`, `shoot.sh <name>` | `export/mm6_lch.glb`, `work/cand/`, `review/ingame/` |
| Corpse on the ground, one LOD alone | `contacts.py`, `lodview.sh <out.png> <LOD> az:el:x,y,z:size` | printed, picture |
| Repairs of STOP B | `roots.py` (once, after `cords.py`) | `work/rig.npz`, `geo_Body.npz` |
| Install | `backup.py [verify]`, `install.sh` (`bind_live.py`, `alias_check.py`), `validate.sh`, `restore.sh`, `inst_shots.sh old\|new`, `installed_sheet.py`, `shared_docs.py` | `work/before_install/`, `review/installed_old_new.png` |
| One frozen frame in the game, per LOD | `froz.py <glb> <clip> <second> <tag> [lods]`, `bend_sheet.py`, `lod_fix_picture.py` | `review/lod_bend_check.png`, `lod_fix_before_after.png` |
| Tips 5 and 16 | `stretch.py`, `weak.py` | printed, tier `w` of `view.sh` |
| Pictures | `view.sh`, `sheets.py`, `strip.py`, `hands.py`, `trace.py`, `clay.py` | `review/A_*.png` |

`all.sh "<sculpt parts>" "<visible groups>"` runs sculpt to rig after a change of the sculpt.

## Reduction, 2026-12-23 (`scripts/reduce/`)

- LOD0 keeps its triangles (at 2 mm / 15 degrees / 2.5 mm of change only 7.5 % could go); 1,751 vertices split by less than 25 degrees of normal are joined.
- LOD1 and the shadow shapes: `weights.py` + `qem.py` (half-edge collapse of the old LOD1; head, crown, hands, neck, gems stay). Shadow doubles by UV or normal joined (`write_lod.py --merge-shadows`).
- LOD2 and LOD3: triangles per part in `rebuild.sh` (JSON, read through `LCH_FAR` by `build_far.py`, `far_parts.py`, `transfer_far.py`, `line.py`), parts moved back onto the real surface after the bake (`fit.py`, `prefit.py`).
  Without `LCH_FAR` those scripts build the old far levels as before.
- Dark boot tops, repaired: `seen`, `shared`, `facing` in that JSON (`../opus_wave/ASTRA_TIPS.md`, "Almost black boot tops").
- Test: `bench.py` films frozen frames in the game at the sizes the levels are shown, `compare.py` gives numbers and sheets, `boots.py` the boots. Switch differences before -> after: LOD0/1 10.2 -> 11.0, 1/2 23.0 -> 24.0, 2/3 23.9 -> 25.9.
  See-through rays LOD2 .107 % (.086 before), LOD3 .242 % (.176). Boots at LOD3 in walk side 6 % darker than before, on average of 15 views equal.

## Checks and what they mean

- `gate.py`: exact distance to the nearest triangle, every frame. Tested on deliberate pushes: 5 mm reads 5.5, 10 mm 10.2.
- `holes.py` has the rule of `mm8_m412_opus/scripts/see_through.py`. The shared script also counts back faces that have a
  front face less than 0.1 mm behind them (pelvis, forearm bones, cloth edge); the game draws that front face.
- `claude_shared/postprocess/gait_gate.py` needs this figure's own scale: 199.5 units over his standing height.

## Left

The user's verdict. Known weak points: `HANDOFF.md`.

## For the lead: regression case

`mm6_mm7_mm8_actor_models_build_every_binding` (existing). New values: node `Lich`, `attack_ranged` plays Cast; blow and release .633 s; strides 1.7039 and 2.6303;
clip lengths as listed in `HANDOFF.md`, "Binding". The run clip is called Running (was Jog).

## Second clip name `Jog` (26 December 2026)

`Jog` plays the same keys as `Running` (`../claude_shared/add_clip_alias.py`). The content mod The Exiles 1.2.0 binds `Jog` on
this model; without it the game refuses the whole mod. After a rebuild add the name again before the install.
