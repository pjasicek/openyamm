# MM7 Sea Monster on the MM9 water rig

This is the A18 pilot for Giant Shark, Piranha Shark and Dragon Shark. The interactive comparison opens on the bite. Both panels use the same camera and playback clock. The Shoals recording uses the ordinary MM7 world simulation, with the three monsters free to swim and attack.

[Compare the installed shark and the pilot](http://127.0.0.1:8912/level_generation/creatures/mm7_m394_rework_codex/review/viewer/?view=three-quarter&role=attack_melee&t=0.468#mm7_m394) · [Shoals recording](review/shoals.mp4) · [Native profiles and gills](review/native-and-model.jpg) · [Model sheet](review/viewer-comparison.jpg) · [Game poses](review/shoals-poses.jpg) · [Game LODs](review/shoals-lods.jpg) · [Worker result](work/worker-result.md)

## Source and rig

The input is the leased [installed-source backup](work/before_rework/mm7_m394.glb). The older MM7 export has a different hash and a different far-LOD chain. The backup also contains the installed cooked GLB, its 12 external textures and the three original actor rows. Searching every mounted world's actor manifest found only the MM7 rows. The [binding inventory](review/after/bindings.json) records the source search.

The MM9 project converted `SEAMONSTER.abc` into `source/seaM/seaM.glb`. The build verifies the ABC against that conversion's receipt. Bone01, Bone06 and Bone07 carry the body, chest and head. Bone08 drives the lower jaw. The seven rear donor joints run from Bone02 through Bone05. The fitted fork joint preserves the turn between the peduncle and the caudal fin. Bone15 and Bone26 supply the two pectoral rotations at reduced amplitude. The joint centres follow transverse sections of the installed shark. Its lip hinge, head-look axes and local jaw-socket frame remain usable by the original binding. Vertex positions, indices, weights, UVs, all variant materials and all twelve texture images are verified against the backup.

The installed shell used a separate face normal on essentially every near triangle. The pilot smooths curved skin with angle-weighted normals across coincident UV-seam positions. A dihedral cutoff keeps the two sides of the thin fins and the lip edges apart. Separate teeth and gum pieces retain their normals. The twelve maps, including the 2K base paint, remain byte-identical. The original sprite's gills form a short band over the pale belly. The paint resolves that band as finer, darker parallel lines. The exact count is difficult to establish consistently across the original views. The teal, lavender and red skin regions and the pale undersides are visible side by side in the native sheet.

## Motion and placement

| MM7 role | MM9 source | Fitting decision |
| --- | --- | --- |
| Standing | standwater | Close the loop and retain the original fin-height envelope. |
| Walking and run | swim | Remove the amphibian's habitual body pitch. Scale translations by the shark-to-donor body length. Map one donor cycle onto the 38-frame MM7 swim. |
| Both attacks | Hattackwater1 | Map the authored 0.480 s bite to 0.593 s. Adapt forward travel to the MM7 shark's lunge. |
| Hit | wincewater1 | Couple the sideways recoil to a body roll, then recover to level. |
| Death and Dead | diewater2 and the MM7 death | Fit the donor's early convulsion to the body, fins and tail. The skull and jaw follow the native roll together, settling into the installed belly-up corpse. The last Death surface coincides with Dead. |

The three actors have speed 200, model scale 125.85 and a 2.0 m swim stride. One cycle therefore covers 251.7 world units. The installed 1.5× gait cap stops the animation from keeping up at the 400-unit pursuit speed. The staged [three-row binding patch](export/actors.patch) permits 2.05×. The measured rates are 1.01× for wandering and 2.01× for chasing. The stride, attack events, look chain and socket definitions stay intact.

The Shoals is an underwater map. Its sharks use MM7's flying actor movement under the surface. The MM9 body-box lift belongs to its amphibian. The pilot uses MM7's fin-to-actor-origin height. The review save equips a knight with the native Wetsuit and checks it before capture. The matched role and forced-LOD stills use three fixed actors. The normal-speed video uses separately spawned mobile actors, with start and end positions from the engine log. The party and underwater map are the same in both runs. AI positions can diverge between runs.

Across all three skins, the lowest fin in the swim cycle ranges from 0.05 to 2.13 world units above the actor origin. The installed range was 0.35 to 2.11. The settled corpse rests at 0.00 in both versions. During the 48-frame, 30 fps recording the Giant Shark travelled 287 units, the Piranha Shark 603 and the Dragon Shark 494. [Floor audit](review/after/floor.json) · [Engine movement and capture timing](review/game/motion.json)

## Mesh, paint and playback checks

| Measure | Installed | Pilot |
| --- | ---: | ---: |
| Attack motion relative to the MM9 non-humanoid median | 0.79 | 0.91 |
| Attack head surface exceeding Standing deformation | 9.4% | 8.3% |
| Death head deformation above Standing at LOD0 | 8.1% | 8.2% |
| Near shell faces with flat normals | 100% | 0.39% |
| Visible triangles, LOD0 / 1 / 2 / 3 | 6,291 / 3,144 / 1,573 / 785 | 6,291 / 3,144 / 1,573 / 785 |
| Near UV atlas use / surface on fragments | 58.3% / 3.8% | 58.3% / 3.8% |
| Median near texel density per body length | 1,601 | 1,601 |

The bite opens to 40.3° during the wind-up. At impact it has closed to 6.1° and the snout has advanced 0.57 m from its resting position. It reaches 0.60 m of total extension during follow-through and returns to its starting reach at 1.267 s. The separate jaw socket follows this motion. [Contact samples](review/after/bite.json) and [normal-speed viewer clips](review/playback) cover the opening, contact and recovery.

The near and far atlases pass the face-to-chart check on their own maps. LOD1 shares the near atlas. Its 448 triangles flagged against the LOD0 paint charts are present in the installed mesh as well. The pilot retains those UVs. The [chart audit](review/after/chart-diff.json), [forced-LOD game captures](review/shoals-lods.jpg) and [switch-size measurements](review/after/switches.tsv) let the reviewer inspect this particular limitation. All 12 texture files in the private cook match their backed-up counterparts by SHA-256.

The worst silhouette change across three views was 0.5%, 1.2% and 1.9% at the successive LOD switches. Mean RGB differences on a 0–255 scale were 2.9, 3.0 and 3.2. The inherited far masks use RGB. Every shark skin defines one ramp, so only the red mask channel contributes to recolouring. All three skins retain their individual ramps at each LOD. The runtime captures show the three tiers together at each switch distance. [Low shadows](review/game/after/switches-1) · [High shadows](review/game/after/switches-3)

The 48 fps attachment audit found zero detached parts at every LOD. All eight colour and shadow meshes had zero inverted closed components. At most 0.03% of shadow samples extended more than one world unit beyond a colour mesh, and none extended beyond two. [Attachment reports](review/after) · [Winding](review/logs/winding-all.txt) · [Shadow distances](review/after/shadows.json)

## Reproduction

Run from the repository root with the pilot lease active. The viewer checks use the repository's review server at `127.0.0.1:8912`. On a fresh machine, run `python3 -m http.server 8912 --bind 127.0.0.1` from that root in a separate terminal. The pilot uses the shared heavy-slot wrapper for the model build, browser, game, animation audits and Blender. Blender goes through the repository's headless four-thread creature wrapper.

```sh
p=level_generation/creatures/mm7_m394_rework_codex
bash "$p/scripts/reproduce.sh"
python3 "$p/scripts/receipt.py"
```

The [staged source](export/mm7_m394.glb), [editable motion scene](work/mm7_m394_motion.blend), private runtime model under `work/stage/cooked/worlds/mm7/models/` and comparison pages all come from the fitted source. The Blender scene is a motion-editing copy of the active skinned surface. The GLB and the build script are authoritative for engine LOD extras and tier materials. The two private asset roots supply local model and binding overrides and read the rest of the game data from the development packages.

The [hash receipt](work/hashes.json) identifies the source, donor, engine binary, candidate, cook and captured evidence. The [before](review/before) and [after](review/after) folders hold motion, floor, gait, UV, contact and attachment measurements. The [regression logs](review/logs) include the 647-binding check, MM7 model validation, the wetsuit setup and the Shoals underwater scenario. The local animation catalogue and the MM9 donor's water, bite, wince and death clips were available for the entire pilot. Paid jobs and credits spent were both zero.

The compiled actor regression suite has no shark-specific case. The staged engine passed the common case for 647 bindings on 185 models, loaded all 276 MM7 bindings on 71 models, and passed the Shoals underwater scenario. The live comparison switched clips and skins 21 times with zero browser errors. Its 27 matched stills cover all three skins, and its six normal-speed recordings cover every named clip.

## Installation on 2026-12-03

Installed the approved body, verified the twelve referenced textures against the reviewed desktop cook, and applied the pursuit rate to all three Shark tiers. The live game passed the Shoals underwater scenario. The install receipt lists the resulting bindings and hashes. [Install receipt](review/installed/receipt.json) · [Shoals scenario](review/installed/shoals.log)
