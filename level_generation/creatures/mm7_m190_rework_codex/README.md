# MM7 Dwarven Soldier, Lieutenant and Commander

## Knee correction installed 2026-12-15

The December 3 rework aimed the knees forward only during locomotion. Both knees bent backward at rest,
by 42.5 mm on the right and 96.1 mm on the left. The leg solver now uses the hips' heading for every
upright pose and follows the pelvis as the dwarf falls. The exporter checks both knees at every key.
The corrected stance is 1.386 m tall, 2.7 cm lower. The rig scale, mesh, four locomotion clips and
all three bindings are unchanged.

[In-game tiers](review/knees/game.png) · [Side view](review/knees/side.png) ·
[Standing into Walk2 at normal speed](review/knees/stand-walk.mp4). Left is the December 3 model.
The viewer blends the clips over 0.1 s. The earlier review below records the original rework.

## Installed 2026-12-03

The approved gait correction is installed for the MM7 Dwarven Soldier, Lieutenant and Commander. The body source starts with `cd7616f02fa6`, and the desktop cook starts with `faccc822d8bf`. Both match the approved private files byte for byte. The live axe already matched its approved source and cook. All 16 body and three axe texture payloads match the private stage, and both winding checks report zero inverted closed parts. Each of the three actor rows receives the approved walk/run/sprint strides of 1.0751, 1.7294 and 1.9465 and the melee/ranged impact time of 1.0 s. [Asset hashes, texture hashes and exact scalar changes](review/installed/assets.json) · [Installer log](review/installed/install.log)

The installed MM7 game opened the body and axe from `assets_dev`, then rendered the Soldier, Lieutenant and Commander with green, blue and red equipment. The installed actor-model validator loaded 276 MM7 descriptors on 71 models with zero refusals. [Three in-game tiers](review/installed/mm7.jpg) · [Engine-open and capture receipt](review/installed/mm7/receipt.json) · [Validator](review/installed/mm7-actors.log)

## Approved candidate evidence

A5 pilot for `mm7:m190`. [Gait correction and measured cycles](review/gait_correction.md) · [Previous pilot and revised walk at normal speed](review/walk_revision1/walk_1x.mp4) · [Body source](export/mm7_m190.glb) · [Double-bitted axe](export/mm7_m190_axe.glb) · [Three bound actor entries](integration/mm7_actors.yml). The following notes describe the private pilot and its review evidence.

[Open the synchronized viewer](http://127.0.0.1:8912/level_generation/creatures/mm7_m190_rework_codex/review/viewer/?tier=0&role=walking&view=three-quarter#mm7_m190). Every pair shares a camera, lights and tier scale. The left pane loads the verified installed source snapshot. The right pane loads the candidate. Scrubbing uses the same fraction of each clip. Select a raw clip for the historical unbound Walking cycle or Sprint. Grip, boots, skirt and head cameras share one target between the two panes.

## Source and rig

The [native and donor study](review/native-and-donor.jpg) shows MM7's overhead chop, its five HD views, the axe master and the MM9 motion reference. MM7's silhouette and clothing come from the installed Smart Topology derivative. Its torso, head, hanging beard, jaw, helmet, horns, shoulder armor, bracers, boots and separate axe keep the original MM7 geometry. The two MPFB hand shells were refitted from the MM9 dwarf's existing independent hand graft. Wrist, middle knuckle and index-to-pinky vectors align the new hands to the MM7 cuffs. The wider MM7 haft required a second fit of the finger pads in the closed pose.

The skeleton follows MM9 DWARF joint motion using the fitted, corrected dwarf export. MM7 bone lengths, auxiliary joints and the public socket names remain available. The project reads the original DWARF.abc directly for the source times and events (16 motions plus the static record). The torso fit treats the donor neck as its shoulder ring. MM7's neck and head remain separate look nodes under the overlay root. The axe follows the right fist and the donor's measured blade plane. Gaits follow the donor foot paths with two-bone IK for MM7's short shins. The donor's 0.500 s WAttack1 Rattack marker maps to 1.000 s on both attack roles in all three staged entries. The old marker was 1.134 s. The [timing receipt](review/metrics/timing.json) lists source and fitted times.

The four source meshes use one visible body/head primitive per level and a shared set of maps per tier. PartUV and Sparrow packed the charts at 2048, 1024, 512 and 256 px. The shipped MM7 albedo, mask and material maps were projected to these charts. The normal map was converted between the old and new tangent frames. Hand texels were sampled on the original hand triangles, with geometric shading on the new fingers. The original ramps reproduce the Soldier's dark green, Lieutenant's blue-violet and Commander's red collar and skirt.

## Measured changes

| Export gate | Installed | Candidate |
|---|---:|---:|
| Attack motion against the MM9 biped median | 0.78 | **1.09** |
| Worst live regional excess over Standing | 18.9% head | **10.2% spine**, at 1.033 s in Attack |
| Head excess during Attack | 18.9% | **7.9%** |
| LOD0 atlas coverage | 41.1% | **64.8%** |
| LOD0 surface in tiny UV fragments | 9.7% | **0.3%** |
| Visible triangles, LOD0/1/2/3 | 8,995 / 4,497 / 2,248 / 1,124 | **8,535 / 4,449 / 2,274 / 1,112** |
| Worst outer-skirt penetration, 48 Hz and a 2 mm threshold | 2.77 cm in Sprint | **0** across all ten clips |

The full all-clips regional audit includes Death, Dead, Sprint and the auxiliary Walking. LOD1–3 fill 65.3%, 63.0% and 57.2%. Their fragment shares are 0.8%, 2.5% and 4.3%. Each visible level has a matching animated shadow level. The winding check found zero inverted closed parts on the body and axe. The original model and candidate each have one nonmanifold edge and 714 boundary edges under the mesh audit.

The arm gate sampled both hands and forearms at 48 Hz. All ten clips cleared the body. Wrist deviation peaks at 58°. The 30 Hz attachment gate found zero axe/body or axe/floor penetration. The minimum angular coverage of each digit around the haft was 120°, 180°, 195°, 135° and 135°, thumb to pinky. The axe tip rises to 1.67 m at about 0.93 s and travels over a metre forward of the rig origin at the 1.00 s impact. This keeps the raised blade, torso turn and forward chop visible in the MM7 native reference.

The leg mesh tapers inside the overlapping mail and cloth. The [outer-skirt gate](review/metrics/skirt.json) checks every thigh vertex against both garments together, rejecting underside normals and perpendicular projections that miss a finite triangle. The [supplemental per-layer probe](review/metrics/contacts.json) also tests the open sheets independently. Its largest per-layer readings are 5.86 cm in Walk2 at 0.20 s and 5.98 cm in Sprint at 0.2291 s. The combined exterior clears at both times and across all ten clips. The full-cycle floor check found less than 0.86 mm penetration and at most 2.27 mm clearance across the four locomotion clips. [Dense sole measurements](work/walk-correction/trial4/metrics/dense-floor.json). Walking and combat use their existing animation slots.

The original lower lip contains several narrow triangle fans sharing a distant braid-tip position. Their separate UV vertices let the candidate seat those mouth faces inside the lip and leave the braid silhouette intact at LOD0/1. This removes a long black streak under the mouth in the fitted Standing pose.

All three bound strides pass the shared sole and toe checks. Measured distances per cycle are 1.0751 m for Walk2, 1.7294 m for Running and 1.9465 m for Sprint. Standard playback rates span 0.94–1.13× and MAW spans 1.06–1.34×. Both report a slide ratio of 1.00 for every tier and gait decision. The binding-specific audit recovers the actual scales of 104.6900, 109.9232 and 115.1581 world units per metre. The installed standing height of 1.4129 m is preserved. The [final receipt](review/metrics/review.json) ties the staged tests to the delivered source hash.

Across 32,768 matched points per level on the retained MM7 surfaces, the LOD0 mean colour difference was 0.73 on an 8-bit channel, with 99.91% agreement on cloth membership. At LOD3 these were 2.73 and 99.40%. [Paint transfer measurements](review/metrics/paint-transfer.json).

## Evidence

- [Matched poses](review/matched-poses.jpg), [equipment and contact close-ups](review/details.jpg) and [full-resolution captures](review/matched/)
- [In-game pairs](review/game-poses.jpg), [forced colour and shadow levels](review/lods.jpg) and [original game frames](review/game/frames/)
- [Game tour](review/game/tour.yml), [engine log](review/game/engine.log) and [staged validation](review/metrics/runtime-validation.log)
- [Motion](review/metrics/summary.json), [every region in every clip](review/metrics/all-region-excess.json), [arms](review/metrics/arms.json), [axe, feet, fingers and skirts](review/metrics/contacts.json), [floor and gaits](review/metrics/gaits.json)
- [Texture quality](review/metrics/atlas.txt), [winding](review/metrics/winding.txt), [contracts](review/metrics/contracts.json), [cook provenance](review/metrics/cook.json), [live viewer check](review/metrics/viewer-check.json), [expenses](review/metrics/expenses.json)

The isolated arena puts three real MM7 actors (IDs 229–231) in 7d05.blv using the staged production bindings. The console's standalone model command has no tier or attachment argument. The paired game photos therefore select the matching cooked tier as the default material and parent the real cooked axe to Sword. They use deterministic clip scrubs, with the same camera and actor transform for both exposures of every pair. Eight additional exposures force each visible mesh and its corresponding shadow mesh at the same camera and actor position for silhouette inspection. The runtime binding keeps the original distance-selected LOD chains.

## Reproduce

From the repository root, use the existing lease and the shared heavy-slot wrapper through the project commands. Keep the existing repository HTTP server on port 8912 available for the browser checks. If it is absent, serve the repository root on that port. The saved UV arrays can reproduce the selected packing exactly. Rerunning the time-limited packer can choose a slightly different arrangement.

```bash
p=level_generation/creatures/mm7_m190_rework_codex
"$p/scripts/run.sh" 4 python3 "$p/scripts/mesh.py"
"$p/scripts/run.sh" blender layout.py
"$p/scripts/run.sh" 8 python3 "$p/scripts/body.py"
"$p/scripts/run.sh" 6 "$PWD/$p/scripts/iteration.sh"
"$p/scripts/run.sh" 6 "$PWD/$p/scripts/proof.sh"
"$p/scripts/run.sh" 4 python3 "$p/scripts/paint_check.py"
"$p/scripts/run.sh" 4 python3 "$p/scripts/gallery.py"
```

[The snapshot and hashes](work/before_rework/) cover source and cooked body, axe and binding entries. The desktop cooker splits material culling, reorders triangles for the vertex cache and externalizes textures as OYTEX. The cook check verifies the source digest, hierarchy, inverse bind matrices, animation channels, sampler values, variants and mesh names in each source/runtime pair.

**Review boundary.** The worker spent 0 of 45 credits. This candidate used local source paint, masks and motion, with no paid transactions or receipts. Artistic acceptance, production installation and its postchecks belong to the orchestrator.
