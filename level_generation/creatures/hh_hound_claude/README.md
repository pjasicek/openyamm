# hh_hound_claude: hell hounds A/B/C, Cerberus, Three-Jaws (Hesper hive slice 1, lane C2)

Rework of `../hes_hound_codex/` (never modified; its accepted export is copied to `source/`) under
[H-3/H-4](../../projects/hesper_hive/DECISIONS.md): mesh, rig and nine clips kept; new UVs (uv_atlas defaults),
new HD masters in the hellworld look, one Meshy 4K retexture, region mask + tier ramps, ember emission mask.
Cerberus = the hound body plus two extra heads on extra necks (concept: "hes_hound body plus two head add-ons");
Three-Jaws = Cerberus scaled up with its own ramp.

Lease: `python3 tools/creature_workspace.py claim --project level_generation/creatures/hh_hound_claude --identity
hesper:hh_hound --owner C2-hounds --state creature_3d_progress.json --budget 400` (token in `work/.lease_token`).

## Progress · 2026-11-24

The 11,049-triangle body has a new chart layout. Before paint its measured coverage was **65.7%**, stretch p90
**1.22**, and fragments **0.6%**, versus 32.4%, 1.43 and 4.0% on the old body. The accepted four-view 4K paint
has downloaded to `meshy/retexture_body_v1/`. The original chart UVs remain in `texturing/hound_upload.glb`.
`scripts/fit_charts.py` gives the frozen service upload `texturing/hound_repacked_upload.glb`; the skinned mesh
takes exactly those corner UVs through `scripts/repack_hound.py`.

The colour, roughness, tangent-space normal, region masks and pulsing ember glow return to the skinned runtime body. Its 11,169 triangles include the 120-triangle inner maw. All nine clips pass the 30 Hz floor and deformation checks. The far renderer selected the 25/12% reduction and confirmed unchanged near levels. The four body ramps and all seven socket models are installed. The fittings share a second atlas, at **80.2%** coverage, **1.9%** fragments and **1.16** stretch. Three-Jaws drops the heavy collar that it wears.

The three-headed mesh uses the original canine heads and independent mirrored neck, jaw and bite sockets. Each 28-vertex cut neck ring tapers inside the torso. The resulting rest width is 0.978 m at 1.091 m tall. All nine clips passed the 30 Hz triangle-contact and deformation audit. The extra necks carry each jaw clear of its shoulder during the bite and pounce and spread beside the central jaw as the creature rolls onto its flank. The lowest skin point was 4.6 mm below ground, and no head intersected another head or the torso. Measurements are in `review/cerberus_gates.json`.

The six ranks use their original Hesper walk, run, bite and pounce. The two bodies share 26 joints. Cerberus and Three-Jaws add ten side-head joints with independently staggered bites. The grounded bite strikes at 0.72 s and Ashjaw's pounce at 0.53 s. `scripts/restore_motion.py` restores the Hesper keys after LOD production. [Installed clip comparison](../../../output/hesper_hive/review/motion-selection/clip-hashes.log)

Both bodies and seven rigid fittings are installed. The 25/12% far reduction passed for both bodies. The assembled
[viewer](review/viewer/index.html) passed all 54 variant/clip combinations. Its [front view of Three-Jaws](review/shots/three_jaws_front_bite.png)
shows the three independent jaws and collars. Every tier was then summoned by its monster ID and inspected in
[New Sorpigal and Agar’s laboratory](review/ingame/). The 30 Hz component checks found zero visibly detached parts
among the Hound’s 37 and the Cerberus’s 111. The Cerberus report records a left-head edge lifting away from the
centre head as the animal collapses and three shallow jaw contacts during the pounce.

## Decisions (for the lane lead to copy into DECISIONS.md)

- Masters: repaint of the old masters (shape authority) in the concept's look, not new shapes; the mesh stays.
- Throat-fissure strips dropped: the ember cracks are painted and glow through an emission mask (gentle pulse 0.2,
  2.4 s); far LODs (LOD2/3) carry no ember glow (their own UVs).
- Tier cue kept from the user-accepted old tiers (A neutral, B yellow, C red) inside H-3: A purple-black/maroon,
  B umber chitin + burnt orange flesh, C blood-crimson chitin + scarlet flesh. Ashjaw (W's boss row 10029) is a fourth
  skin of `hh_hound.glb`: ash-grey chitin, charcoal flesh, scale 140.
- Cerberus extra heads: copies of the hound's own head and front neck at 0.9x with their own bone chains, sharing the
  head's atlas texels (same paint); scale 160 (above C 130). Three-Jaws 215 (1.34x Cerberus, about 1.2x a human, as
  the concept line-up's three-headed hound). Cerberus binding uses Bite as melee, Pounce as the ranged fallback.
- Add-ons: one shared 1K add-on atlas, repainted by one Meshy job (cheaper to undo than merging into the body atlas).

## Spending

Two 4K jobs cost 20 credits, one for the shared body and one for its collars and carapace plates. Their receipts and the exact uploads are recorded in `creature_3d_progress.json`.

## Pipeline (scripts/)

1. `import_base.py` (Blender): `source/hes_hound.glb` LOD0 body, rig, clips -> `work/base.blend`; deletes the six
   throat-fissure strips, splits the mouth glow into `MawGlow`, welds the GLB's seam-split vertices (11,280 -> 5,740
   vertices, no face lost).
2. `uv_hound.py` (Blender): `uv_atlas.unwrap` defaults, head/jaw/maw 1.8x -> `work/uv.blend`, `texturing/hound_upload.glb`.

## Tier colours since 2026-11-25 (lane KC, DECISIONS H-77)

The ramps and glow colours of the skins the Hesper game binds are set after export by
`level_generation/projects/hesper_hive/tools/kc_apply.py` (SKINS), which also renormalises the shared HSD body mask
and gives the Pit Lord armour its pl_a/pl_b/pl_c variants. After re-exporting a model listed there, run
`kc_apply.py build <model>` and `kc_apply.py install <model>` instead of installing the export directly, or the
installed tiers fall back to the old red ramps.

## Cerberus reduced (lane MR, 2026-11-27)

`export/hh_cerberus.glb` is now the reduced body from `../hh_cerberus_reduce_mr/` (LOD0 20,375 -> 12,785 before the
back-face split; runtime 13,143), installed 17:47 through `kc_apply.py build/install hh_cerberus.glb`. A rebuild with
`scripts/build_runtime.sh` would bring back the unreduced body: rerun the reduction project's `build_export.sh` after
it. The reduction also fixed a source weight fault (one lower front tooth vertex per head weighted 100 % Head, a thin
spike in Bite/Pounce); `hh_hound.glb` probably has the same vertex. Rollback:
`../hh_cerberus_reduce_mr/work/before/hh_cerberus_project_export.glb`.
