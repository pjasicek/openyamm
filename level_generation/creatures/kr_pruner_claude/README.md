# kr_pruner_claude: the Pruner (Kore lane C, line C-02)

A Gardener: a flying shear drone (b01, `source/concept_crop.png`). Rows 12010 to 12012 (Pruner, Hedge Pruner,
Topiary Pruner; 45 x 70; C x 1.1) and 12070 to 12072 (Lastleaf's flight, skins B, C, C). Melee only: it comes down
to the party (the `mm9_ai` flier loop, engine test E-4). **The pilot of Kore's rigid route**: its scripts, through
`kr_shared/`, are the template for the Sower (C-14), the Tiller (C-28) and the Heliostat (C-29).

## The route (all scripts re-runnable; Blender jobs through `kr_shared/bl.sh`, a Kore heavy slot, cap 16)

| Step | Command | Output |
| --- | --- | --- |
| Model, rig, clips | `kr_shared/bl.sh kr_pruner_claude build_pruner.py pruner_v1` | `work/pruner_v1/` rigged.blend, report.json, clay views, clip frames |
| UV layout | `kr_shared/bl.sh kr_pruner_claude layout.py pruner_v1 layout_v1` (`kr_shared/rigid_layout.py`: uv_atlas, PartUV, sparrow, cut_closed) | `work/layout_v1/` layout.npz, rigged.blend |
| Freeze and gate | `python3 kr_shared/freeze_layout.py level_generation/creatures/kr_pruner_claude layout_v1` | paint.glb (painted faces), quality.json |
| HD masters | Codex paint-over of the clay views (`references_hd/CODEX_BRIEF.md`) | `references_hd/00..04_*.png`, `selected_views_review.png` |
| Paint (paid, never re-run) | `python3 kr_shared/meshy_job.py level_generation/creatures/kr_pruner_claude kr_pruner_retex_v1 retexture requests/pruner_retexture_v1.json 10 "..."` | `meshy/kr_pruner_retex_v1/` (4K) |
| AO | `kr_shared/bl.sh kr_pruner_claude bake_ao.py layout_v1 0.03` | ao.png, groups.json |
| Compose | `python3 scripts/compose.py layout_v1 kr_pruner_retex_v1` | `textures/` base (2K, graded), orm, normal, mask (1K), variants.json |
| Export | `kr_shared/bl.sh kr_pruner_claude export.py layout_v1` | lod0.glb |
| Runtime | `tools/prepare_actor_glb.py`, `kr_shared/bl.sh kr_pruner_claude lods.py layout_v1`, `claude_shared/region_variants.py`, `claude_shared/emission.py` (the lens) | `export/kr_pruner.glb` |
| Binding | `python3 scripts/write_binding.py` | `binding.yml` |

## The body

Parts (metres, faces -Y, left +X), one bone each, rigid: `Hull` (barrel, cowl, eye rim, nose knob, belly eyelet),
`Eye` (the lens, its own flat emissive material `Pruner_Eye`), `Wing_L`, `Wing_R`, `Tail`, `Arm` (strut and hub),
`Blade_Upper`, `Blade_Lower` (secateur blades crossing on the hub's X axis), under `Root`. 2,062 triangles (1,894
painted). `Socket_Eye` on the lens. Bind pose 0.02 to 0.82 m (engine box); binding scale 87.5 for the row's 70.

Clips (24 fps): Fly 1.0 s (bob 2.2 cm, wing flutter 4 Hz, tail and blade play; standing, walking, fidget), Attack
0.917 s (wind-up to 0.30, lunge, the blades snap shut 0.44-0.50: impact 0.5), Hit 0.5 s, Death 1.29 s (the wings
fold back, it rolls onto its side and falls; on the floor from 0.85 s), Dead 1.0 s (Death's last pose). Floor rules
(`kr_shared/rigid.py` key_clips): one lift for every living clip so Fly's lowest point meets the floor; Hit's
lowest point floats 4.4 cm at most (it starts from the neutral pose); Death eases onto the floor and rests on it.

## Texture

Layout `layout_v1`: PASS, atlas 73.8 %, spread 1.19, 19 islands, 0.0 % on fragments, stretch p90 1.11, no zero-area
UV triangles. **Paid, never re-run** (`kr_pruner_retex_v1`, 10 credits, meshy-7 4K PBR on the original UVs, the four
Codex masters as multiview). Colour downsampled once to 2K, graded gently (fine 1.0, local 0.3, AO 0.5, contrast
1.06, saturation 1.15), gutters filled last. Regions (mask R, G, B): shell 76 %, fittings 12 % (the Arm and blade
bones plus the bronze rim, knob and eyelet), moss 11 % (the paint's yellow-green). Skins `kr_pruner_a/_b/_c` from
`kr_shared/palette.yml` (`pruners`: A bone + verdigris, B ochre + dark bronze, C slate + gilt; the eye stays cyan).

## Checks (C.md section 7), 2026-12-05 stint 2

- **Detached parts** (`claude_shared/detached_parts_audit.py`, root rules, 30 fps, every clip): first run found the
  belly eyelet's ring touching the barrel at one point of its rim, its base 8.5 mm off the hull in all 146 poses.
  Fixed without touching the paid layout: `scripts/seat_eyelet.py layout_v1` moves the eyelet's 72 vertices 1.5 cm up
  into the barrel in `work/layout_v1/rigged.blend` (once; backup `rigged_before_eyelet.blend`), `build_pruner.py`
  places it there for any rebuild, then `export.py layout_v1` and `scripts/runtime.sh` (the runtime chain written
  out: prepare, LODs, region_variants, the lens's emission, winding). Materials, nodes, clips and triangle counts are
  equal to the first install's (backup `work/export_before_eyelet/`). Now **0 detached**; advisory only: the nose knob
  rooted 0.6 mm on the barrel at bind (same bone, never parts), the wings 5.1 mm at the Attack's peak. Report
  `output/kore/C/audits/kr_pruner_detached.md`. Reinstalled 2026-12-05 12:48 (`--root output/kore/root`).
- **Floor** (`kr_shared/floor_audit.py`, the shared rules on Kore's root): all six bindings pass as fliers, living
  lowest 0.0, corpse 0.0 (tier C x 1.1 included).
- **Winding** 0. **Viewer** `review/viewer/` (`kr_shared/review_viewer.py`): `tools/run_creature_review.py check`
  loads the three skins and five clips with no console error (15 switches); shots read at full size
  (`review/shots/sheet.png`: Fly from three sides, the wind-up and the snap, Hit, Death, Dead, the belly, skins B
  and C).
- **In game** (`kr_shared/lineup.py run pruner_p0`, sheet `output/kore/review/C/lineup_pruner_p0.png`, beside b01's
  crop): on `kr_p0.blv` (which places it for P4), the Glass court's walkway: A, B, C side by side (the three skins read
  apart: bone and verdigris, ochre and bronze, slate and gilt), all three dead on the floor on their sides (caught 1 s
  after the blow: a body with no loot vanishes when its death ends), then live hostile copies flying (side view, tier
  C) and striking at the camera. A held `evt.PlayActorClip` did not reach these fliers (it did reach the hive), so the
  attack is caught live. To redo under Firstleaf's sky (`kr_p1`, group `pruner`) once that map loads.
