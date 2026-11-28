# D03 The Derelict: Grafted Custodian, corrupted drone, corrupted sentinel (lane C2, Hesper hive slice 1)

Sub-agent project of lane C2 (`level_generation/projects/hesper_hive/lanes/C2.md`). Design: concept page D03 ("An Ancient
starship hull broken across a ridge, being digested by the hive"; boss "an Ancient guardian construct with flesh grown
through it, still running its Light shield"), painting `concept/art/raw/d03_derelict.png` (pale scratched Ancient alloy,
cold blue emergency light strips, wet dark-red flesh and veins, purple chitin egg sacs, bone spurs). Audit: "Ancient
machines (Custodian, Sentinel, Drone): keep; only in the Derelict, as flesh-grafted hostiles." Decisions H-3/H-4.

The four native descriptors use three grafted models. The original meshes, rigs and clips supply the mechanical motion. Three locked 4K paints cost 30 credits from the 400-credit project budget.

## Source rigs

`source/` (sha256 in `source/SHA256SUMS`):
- `hes_custodian_lod0.glb` (LOD0, rig, 9 clips; `hes_custodian_claude/export/`; its `work/*.blend` no longer exist) and
  the runtime `hes_custodian.glb` (for before-measurements).
- `hes_drone.glb` = the reduced drone (`hes_drone_reduce_claude/export/`, LOD0 3,846 tris, skins hdr_a/b/c), and the
  tier-B gear `hes_drone_twin_emitter*.glb` (`hes_drone_claude/export/`).
- `hes_sentinel_lod0.glb`, `hes_sentinel.glb`, `hes_sentinel.blend` (`hes_sentinel_codex/export/`).
- `refs_old/`: the old HD masters (cust_, drone_, sent_ 00-04) as shape/detail reference only (their colony livery,
  ivory porcelain and gold are NOT the new look).

## Done: graft geometry (procedural, Blender; no Meshy graft model)

`scripts/graftlib.py`: flesh masses and surface veins as one metaball system per host bone (lobed ellipsoids at ray hits
on the host from a centre, radiating root veins, veins along slerped surface paths), converted, displaced by lumpy +
ridged noise, decimated to a budget, faces buried > cull depth inside the host removed; bone spurs (curved tapering
7-sided horns, open root buried); chitin egg sacs (lumpy UV-sphere ellipsoids, half sunk). Every graft face carries the
face attribute `graft` (1 flesh, 2 spur, 3 sac; host 0) for the region mask later. Measured: a metaball's surface
radius is 0.575 x its radius (stiffness 2, threshold 0.6), so `graftlib.MB` converts. Skinning: every graft rigid on one
bone (`skin(rigid='<bone>')`), joined into the host mesh on its main material.

| Model | Script | Result (`work/`) | Tris LOD0 before -> after | Grafts |
|---|---|---|---|---|
| Grafted Custodian | `graft_custodian.py` | `cust_grafted.blend` | 7,287 -> 11,334 | big mass bursting from the cracked front-left panel (+2 spurs, 2 sacs), flesh swelling out of the belt seam back-right and front-left, masses over both shoulder mounts, round the sensor post's foot (+spur), a lower-back egg-sac bed (3 sacs), ~10 veins + root veins; all on `Body`. No flesh on the arms (below) |
| Corrupted drone | `graft_drone.py` | `drone_grafted.blend` | 3,846 -> 4,647 | three small masses on the clean left (+X) flank and top-front casing with root veins, 2 sacs, 1 spur; all on `Body` (the old resin tubes/ribs stay and get repainted as flesh/chitin/bone) |
| Corrupted sentinel | `graft_sentinel.py` | `sentinel_grafted.blend` | 9,867 -> 12,125 | three masses on the base dome (front-left, back-right, right) with roots and a vein, 3 sacs, 1 spur on `B_Root`; a mass on each rear head shell with roots, 1 sac on `B_Head`; base flesh cleared of the head's +-22 degree scan sweep (`Flesh.clear_swept`) |

Captures of the grafts (clay: host neutral grey, glow slots cold blue, flesh maroon, spurs bone, sacs purple):
`review/plan/cust_graft_v5_sheet.png` (current Custodian), `drone_graft_v1_sheet.png`, `sentinel_graft_v2_sheet.png`
(the sentinel blend changed after v2 only by the sweep clearing); old looks `review/plan/*_old_sheet.png`.

## Motion checks

`scripts/gate_clips.py <blend> <mesh> <rig> [json]` samples the deformed host and grafts on every second frame of each source clip. It checks inter-bone contacts against the rest intersection depth and measures floor clearance. During fitting the Custodian’s forearm grafts crossed the pistons and disc by 5–6 cm, so their mass was moved to the shoulder mounts. The sentinel’s base grafts were cleared from its head scan. The accepted parts keep 12.8 cm, 13.0 cm and 3.5 cm minimum floor clearance on the Custodian, drone and sentinel respectively. The reports are `review/{custodian,drone,sentinel}_gates.json`.

## Studio continuation, 2026-11-24

The clip gate now tests the nearest outward surface crossing within the local contact distance. Across 200 paired witness points per model it detected 197 inside and 199 outside on the Custodian, 197/198 on the drone, and 198/198 on the sentinel. Every clip on all three reports zero added crossings beyond rest. The current five-pose clay guides are in each machine's `references_hd/<model>/guides/`.

`paint_layout.py` welds the neutral proxy by position and dominant bone while preserving the original moving rig. `lock_layout.py` measures triangle intersections on the final coordinates and moves overlapping faces into empty atlas space. The locked Custodian uses 74.7 percent of its 2K atlas, 1.3 percent of surface area on fragments, stretch p90 1.21 and density spread 1.16. The before measurements below used the original machine. Full measurements and native captures for this pass are in `output/hesper_hive/C2/derelict/`.

All three machines now have five painted views and a separate 4K Meshy retexture. The three jobs cost 30 credits in total. Their casts, corrupted organic patches, bone and cold sensor lights share one atlas per machine. The native drone and sentinel use regional ramps for their tiers.

| Locked atlas | Used area | Surface on charts under 8 triangles | Stretch p90 | Density spread |
| --- | ---: | ---: | ---: | ---: |
| Grafted Custodian | 74.7% | 1.3% | 1.21 | 1.16 |
| Corrupted drone | 81.9% | 0.4% | 1.17 | 1.14 |
| Corrupted sentinel | 71.9% | 2.6% | 1.26 | 1.17 |

The original ungrafted sentinel used 4.7% of its atlas. The first grafted layout used 71.9%, with 5.3% fragmented surface. The final pass joined 22 short charts at matching physical edges, repacked the atlas and relocated one overlapping triangle. The three paid uploads contain no triangles with overlapping interiors. All models use the shared far-LOD repair and audit under `lod_repair_claude/work/hesper_hive/<model>/`.

The export checks 22 clips against their source joints at 24 samples per second. On the Sentinel, the barrel drops 3° as power fails so the lower tube clears the grafted base at any heading. The export fits that drop in both the dying clip and the held wreck pose. Other joint rotations stay within 0.5° of the source. The Custodian’s cast uses the eye-mounted `Shoot` clip. Its twin disc charges, eye and both Sentinel barrels share the cold-blue socket effect. A second 30 Hz check compared all moving components. Nine inherited observations on the machines reproduce within 0.005 mm at their original worst frames, including the Custodian’s separate arm hardware, the drone’s lens and thrust cone, and the turret’s recoil, base and head. The export removes isolated graft triangles left by trimming the buried surfaces while retaining the paid UVs.

The final trim removed 31, eight and one isolated graft triangles from the Custodian, drone and sentinel. Each retained one-triangle component also exists on the source machine. The 30 Hz audit covered 93, 52 and 181 components respectively. The largest clearance difference among the nine inherited moving parts was 0.0047 mm. The four visible distance levels contain 11,272 / 5,631 / 2,813 / 1,386 triangles for the Custodian, 4,630 / 2,315 / 1,131 / 553 for the drone and 12,123 / 6,041 / 4,828 / 2,996 for the sentinel. The browser viewer passed 35 model and clip switches. [Eight indoor and outdoor captures](../../../output/hesper_hive/C2/derelict/native-outside-inside.jpg) · [Motion at the original joint clearances](../../../output/hesper_hive/C2/derelict/source-poses.jpg) · [Final source measurements](../../../output/hesper_hive/C2/derelict/final-source-contacts.json)

## Before (texture_quality.py, lane C2 measurement, `output/hesper_hive/C2/uv_before/quality.json`)

| Set | Atlas | Fragments | Stretch p90 |
|---|--:|--:|--:|
| hes_custodian `Cust` (2048) | 37.6 % | 14.5 % | 1.50 |
| hes_drone `Casing_A` | 72.5 % | 0.6 % | 1.46 |
| hes_sentinel `Sentinel_Armour_A` | 4.7 % | 68.3 % (2,847 islands) | 1.12 |

## Creature decisions

- **Grafts are procedural Blender geometry** (metaball flesh, horn spurs, sphere sacs), not a Meshy graft model:
  free, placeable per host, gated per clip; Meshy paints them with the rest. Cheaper to undo.
- **New look replaces the colony livery**: pale scratched Ancient alloy (grey-white), dark steel trim instead of gold,
  cold blue light (Custodian eye/vents/sensor lens, drone lens/vents/thrust, sentinel muzzles) instead of orange; old
  violet resin becomes dark red-maroon flesh with purple chitin. Concept: "cold blue only for the Ancients", "never
  ivory porcelain shells".
- **No flesh on the Custodian's arms** (every placement interpenetrated in some clip); the joints read through the
  shoulder-mount masses. Body grafts rigid on `Body`.
- The native roster uses a corrupted drone (`HH Machine A`, `hdr_a`), a sentinel (`HH Machine B`, `sentinel_a`), a larger warden (`HH Machine C`, `sentinel_b`) and the Grafted Custodian. The drone's second regional ramp is available for art review. The roster, clips, attack timings and sockets are in `binding.yml`.
- The Sentinel and Warden keep their pedestals at the map or spawn heading. `B_Head` traverses through 360°,
  `B_Barrel` elevates from −4° to +30°, and the three muzzle sockets follow `B_Recoil`. The head uses its authored
  six-second scan while idle. All four colour meshes and their four shadow meshes share this skeleton.

## Build and inspect

1. The five guide and painted views for each rig live in `references_hd/<model>/`. The original UV upload is preserved in `work/<model>_paint/paint.glb` beside its layout. The paid 4K PBR source files are under `meshy/hh_derelict_<model>_retex_v1/`.
2. Run `python3 scripts/finish.py <model>` from this project to bake AO, compose the 2K colour and 1K ORM, normal and emission maps, export the original animation rig with its indexed graft geometry, create the distance and shadow meshes and cook into `output/hesper_hive/root`. `--far-only` resumes from `work/<model>_paint/emissive.glb`.
3. `scripts/verify_export.py` checks every original clip name and duration, rig, four distance and shadow levels, bound sockets and skin. The numerical far-LOD audits live in `review/<model>_far.json`. `scripts/review_models.py custodian drone sentinel` builds the interactive review under `review/viewer/`. The official browser wrapper runs `check` and `shots` against it. Native indoor and outdoor photographs live in `review/ingame/`.

From the repository root, `python3 level_generation/projects/hesper_hive/tools/capture_monsters.py derelict` photographs all four actual descriptors in New Sorpigal and Agar’s Laboratory. It records each game log and checks every actor was summoned and its model loaded.

## Running things

- Lease: `python3 tools/creature_workspace.py claim --project level_generation/creatures/hh_derelict_claude
  --identity hesper:hh_derelict --owner C2-derelict --state creature_3d_progress.json --budget 400`
  (the active lease is kept in the ignored `work/LEASE.txt`; claim again if it expired).
- Blender: `scripts/bl.sh [--slot] <script.py> [args]` (runs `tools/run_creature_blender.sh`, prints the
  log and reads `CREATURE_3D_TOKEN` or the private `work/LEASE.txt`. `--slot` uses the Hesper 16 GB allowance for bakes and long renders).
- Renders: `scripts/render_glb.py <glb> <prefix> [views] [size]`, `scripts/render_blend.py <blend> <prefix> [views]
  [size] [clay]`, `scripts/sheet.py <out> <cols> <imgs...>`; views in `scripts/common.py` (`VIEWS`).
