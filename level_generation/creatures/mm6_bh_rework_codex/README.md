# A15 · MM6 Flying Eye on EVILEYETERROR

**Installed for MM6 and Xeen on December 3, 2026.** The accepted Flying Eye mesh now performs the MM9 eye's aerial bite, recoil, flight and fall. Attack motion measures **1.089× the MM9 nonhumanoid median**, up from **0.726×**. Near-atlas coverage is **62.1%**. All five bindings still use their original skins and scale policy. The project spent **0 of 45 credits**.

[Interactive before/after viewer](http://127.0.0.1:8912/level_generation/creatures/mm6_bh_rework_codex/review/viewer/?tier=0&role=attack_melee&t=0.561333&view=three-quarter#mm6_bh) · [Candidate GLB](export/mm6_bh.glb) · [Native, donor and fitted bite](review/donor_motion.jpg) · [All native tiers](review/roles.jpg) · [Eye, teeth and underside](review/details.jpg) · [MM6 and Xeen game captures](review/game/consumers.jpg)

## Geometry, fit and motion

The source backup is byte-identical to the source before installation and the preceding far-LOD repair export. The five selected HD masters establish the single central eye, curled horns, exposed teeth and forked chin fringe. The original sprites show the socket flare during the bite and the breakup on death. Palette 669 is brown with a yellow-green iris, 670 is blue/purple, and 671 is green. The paid November paint, pupil-edge notch, face mask and fitted ivory teeth all descend from the approved MM6 asset. [Five masters and native directions](review/references.jpg) · [Native palette comparison](../mm6_bh_claude/references_hd/native_palettes.png) · [Original geometry repair](../mm6_bh_reduce_claude/README.md) · [Original paint](../mm6_bh_texpass_claude/README.md)

EVILEYETERROR has 74 joints and 18 clips. The fit samples the converted Orbus's real keyframes in its first `standair` pose space. Box01 drives the MM6 central head and Box02 opens the fitted lower jaw. Fourteen articulated joints draw motion from six paired donor branches and follow the lengths of six MM6 chin points. The continuous chin skin blends into the jaw at each root and shares weights at the web between adjacent tips. The rigid eyeball follows the head. All eight colour/shadow meshes use the same fitted hierarchy. The five original joint names remain, giving 19 joints total. The fit adds no geometry. [Fit and source sampling](scripts/fit_eye.py) · [Copied donor scripts](scripts/reference/) · [Fitted joint transforms and skin checks](review/contracts.json)

| Clip | Duration | Source and adaptation |
|---|---:|---|
| Standing | 2.000 s | One `standair` cycle. Median standing clearance matches the prior body. |
| Walking / Running | 1.000 / 0.750 s | One inclusive `Fly` cycle at each native duration. Run has 1.15× deviation about the fitted pose. |
| Fidget | 1.000 s | `fidgetair1` with the original MM6 side glance. The donor's homologous joints repeat its standing motion. |
| Attack | 0.750 s | `HattackAir1` bends back, then lunges. Its 471 ms bite maps to 421 ms in MM6 clip time. |
| Cast | 0.750 s | `Rattack1` supplies the recoil/hold. Its 330 ms RangeAttack maps to 411 ms in MM6 clip time. |
| Hit | 0.625 s | `winceAir1` pitches and banks the native body. |
| Death / Dead | 1.000 s each | `DieAir1` → `fall1` → `FallDown1`, with eased joins and a grounded landing. Dead holds the final surface. |

The first and last flight poses meet. Root translation is measured relative to the donor's airborne reference, with reduced vertical travel. A constant body clearance matches the prior standing median. The diving bite's local lift belongs to Head so the upper-body layer carries it over a moving gait. The MM9 flying height is absent from the export. At donor contact, independent reconstruction of all 16 driven joint deviations agrees within **0.000002°** after applying their fitted gains. Across the bite, the maximum area-weighted RMS difference between corresponding old and new surface positions is **0.202 model units**, and the largest chin-tip difference after removing skull motion is **0.091**. [Per-clip differences, closure and floor](review/contracts.json)

## Bindings and timing

The original Head-local offset put the release point 0.228–0.250 model units from the painted pupil across Standing, Attack and Cast. The new landmark comes from rasterizing the visible eyeball and finding the centre of its dark pupil. In Head space it is **[-0.002000, 0.325824, 0.075077]**. The sampled difference between the rigid ocular surface point and the transformed socket stays below 0.000001 model units through all nine clips. Head tracking rotates both together. The viewer's magenta marker uses each side's actual binding. [Pupil landmark](review/pupil_landmark.png) · [Five-binding socket sheet](review/pupil.jpg) · [Interactive Xeen B cast and socket](http://127.0.0.1:8912/level_generation/creatures/mm6_bh_rework_codex/review/viewer/?socket=1&tier=4&role=cast&t=0.548&view=head%20close-up#mm6_bh)

The A-tier Cast shots use the common 411 ms comparison pose. Both A rows have an empty spell slot and retain their original unmarked Cast event. The five proposed records update that offset and declare the 421 ms melee bite contact. Separate wind-up and recovery rates place the donor events on the bound ranged and cast contacts. The native six-frame attack uses contact frame 3 (`baatka/bbatka/bcatka`). The gameplay traces report the action applying at **0.367 s of simulation time** under sprite timing. All five rows keep Head as their look/layer root, head release, charge glow and scale, stride policy, scale 121, per-world scale references and disintegration. Both Xeen references still point into MM6. D-243's Xeen Eye C still binds `xeen_hyd`. The proposals contain no collision or map changes. [MM6 exact patch](integration/mm6.patch) · [Xeen exact patch](integration/xeen.patch) · [MM6 complete rows](integration/mm6_actors.yml) · [Xeen complete rows](integration/xeen_actors.yml)

## Measurements

| Measurement | Approved | Candidate |
|---|---:|---:|
| Attack / MM9 “other” median | 0.726 | **1.089** |
| Attack reach p90 / participating surface / peak speed | 0.2109 H / 100% / 2.98 H/s | **0.4703 H / 100% / 4.83 H/s** |
| Worst extra bad area, audit's named living regions | Cast, head +4.6 pp | Hit, head +3.5 pp |
| Worst extra bad area including the small “other” fringe and death | Cast +69.4 pp | **Cast +9.6 pp** |
| Main atlas / fragmented surface | 53.7% / 0.1% | **62.1% / 0.1%** |
| Main equivalent texture size / p90 stretch | 1,501 px / 1.23 | **1,614 px / 1.23** |
| Colour LODs 0 / 1 / 2 / 3 | 7,341 / 3,670 / 1,835 / 917 | 7,341 / 3,670 / 1,835 / 917 |
| Shadow LODs 0 / 1 / 2 / 3 | 7,341 / 3,670 / 1,835 / 917 | 7,341 / 3,670 / 1,835 / 917 |

H is the audit's reference extent. Motion/deformation use the same 30 Hz audit and 25-donor reference as the December queue. Floor and pupil checks sample at 96 Hz. All five floor and gait contracts pass. The lowest living point is +0.00192 model units. The lowest interpolated dying point is −0.000354 (−0.064 game units at the largest tier, within the 2.5-unit tolerance). Dead settles at +0.001 and matches the final dying surface to floating-point precision. [Source audits](review/before/) · [Candidate audits](review/after/) · [Standing-relative region measurements](review/after/mm6_bh.json)

The packer moved 218 combined LOD0/1 footprints. Four ocular charts received whole-texel translations and kept their exact density. The other charts gained 1.077× linear scale. The pass reprojected colour and mask, sampled packed material classes with nearest-neighbour filtering, inverted both tangent-normal components for half-turns, and filled gutters on each map. Original vertex positions, normals, triangles, ramps and variants compare equal. The approved far UVs and eight far images compare byte-for-byte. Far-set coverage/fragmented area remains 37.3%/19.9% at LOD2 and 29.4%/37.4% at LOD3. The 55%/5% targets above describe the near atlas. [Reprojection](scripts/reproject.py) · [Accepted layout](work/packed180.npz) · [Registered paint samples](review/after/paint.json)

A registered comparison of the front eye sampled both material maps on the same MM6 surface. On the 1,680 pixels straddling the pupil edge, the largest single-channel colour difference was **0.029 on a 0–255 scale**. Across the complete visible ocular component the mean was 0.007 and the maximum was 10.47. [Pupil and edge measurements](review/after/pupil_edge.json)

## Private verification

The interactive viewer mounts the before source and candidate, applies each binding's material variant and uses one camera and scrubber for both. The five descriptor choices cover all nine clips. The verification log includes the role selector's default state, for 50 switches. [Viewer check](review/logs/viewer.json) · [Full-resolution captures](review/shots/)

Both native game consumers use separate before/after directory trees and the same camera and actor placements within each world. The private desktop cook records the candidate source hash. The shared regression, independent world validators, Xeen generator and combat fixtures run against the private candidate snapshot. Xeen Eye B's shipping monster row has zero spell chance and an empty spell slot. A separate test-only mount sets only those two cells to 100% Fireball, preserving the candidate binding, geometry, tiers, scale and maps. The ordinary Xeen combat probe also runs with the original table. [MM6 combat trace](review/logs/combat_mm6.log) · [Xeen combat trace](review/logs/combat_xeen.log) · [Native C Dispel Magic trace](review/logs/native_dispel.log) · [Xeen B spell fixture](review/logs/combat_xeen_cast_fixture.log)

| Artifact | SHA-256 |
|---|---|
| Starting source | `e344562818240fd58158f8cd679e8a38656e043987685f7f16edfcdb29d2718d` |
| Candidate source | `691d8a388f9034daec8f8561154bd02b6b825098d38d701985946e3e3e1e1ca0` |
| Approved desktop cook | `e46740a5531ad94d04b8a07462a60fa4d81723e32423e637a5dc35e792f47295` |
| Candidate desktop cook | `42412eb3286d346cca411fe4b0d585a2d3fce99dc00c779444dc5314f629812e` |
| Game binary, `build/game/openyamm` | `5c59f38363497a5efd9c96ba1d00830132746a955186e234883e79d65d8768d3` |

The project-local [build entry](scripts/final_export.sh) consumes the saved [repack](work/repacked.glb). Use `scripts/heavy.sh 6 bash scripts/final_export.sh` from this project for the lease-guarded export, cook and contract tests. The saved pack can also be replayed via `scripts/reproject.py` using the shared Sparrow Python environment and the same wrapper. Generation used the source GLB directly, so the existing glTF materials and repaired far LODs stayed intact. The pilot made no paid jobs, animation purchases, installs or ledger edits.

### Engine results

| Check on the private desktop cook | Result |
|---|---|
| Shared MM6–MM8 actor-model regression | 647 descriptors on 185 models, 0 failed |
| MM6 actor-model validator | 173 descriptors on 59 models, 0 refused |
| Xeen actor-model validator | 342 descriptors on 95 models, 0 refused |
| Xeen world generator, check mode | 33 tables, 5,675 rows, 11 other files, 0 differences and 0 stale files. The generator also reported existing missing-spawn-slot warnings for XD-18, FD-03 and FD-04. |
| Five binding, floor and gait contracts | All passed. Every named role resolves on all five skins/bindings, including the shared Attack on the ranged and melee paths. |
| Winding and attachments | 0 inverted closed parts. The body and all ten secondary components remained connected on every sampled pose at 48 Hz. |
| Focused combat | Each of the five actors produced an ordinary attack impact. Native B also cast Fireball. With a party resistance buff active, native C cast Dispel Magic three times. Xeen B produced the Cast animation and spell impact with the private spell fixture. |
| Death | The two focused headless scenarios killed all five tiers and confirmed their dead state. Desktop traces show the transition from Death to Dead, and both worlds render the disintegration particles. |
| Viewer | 50 before/after clip-selector checks across five records, 0 failures and 0 browser console errors. |

The repository's actor regression suite has no separately named beholder check. The project includes focused arena scenarios using ordinary monster AI and the native world tables. The screenshot bursts carry an engine trace timestamp for every frame. On Xeen B's spell fixture, Cast starts at 0.711 s and the Fireball impact is logged at 1.078 s. Frames 021 and 022 bracket that event at 1.046875 s and 1.101562 s. The MM6 and Xeen death close-ups show the particle burst, fall and held endpoint. [Engine run receipts, exact asset roots, binaries and twelve external image hashes per root](review/verification.json) · [Projectile and spell captures](review/game/releases.jpg) · [Death captures](review/game/death.jpg) · [MM6 death trace](review/game/mm6/death/ai_trace.log) · [Xeen death trace](review/game/xeen/death/ai_trace.log)

The full-size engine portraits use the same positions and camera within each before/after pair. Left to right, MM6 shows Flying, Terrible and Maddening Eye. Xeen shows Floating and Terrible Eye. [MM6 before](review/game/mm6_before/01-tiers.png) · [MM6 candidate](review/game/mm6_after/01-tiers.png) · [Xeen before](review/game/xeen_before/01-tiers.png) · [Xeen candidate](review/game/xeen_after/01-tiers.png) · [Xeen B spell release](review/game/xeen_cast_fixture/release/frame_022.png)

## December 3 installation

MM6 Flying, Terrible and Maddening Eye (484–486) and Xeen Floating and Terrible Eye (11570–11571) passed the installed combat and death scenarios. Mounted gameplay retained each palette and scale. The five bound records now use the approved pupil socket and a 421 ms melee impact. Xeen’s Gamma Gazer retains its own hydra model.

The canonical source and staged desktop cook matched SHA-256 after installation. All 12 referenced texture files matched individually. The winding check found zero inverted closed parts. The Xeen source family and its per-tier overrides are recorded in the install receipt.

[MM6 engine capture](review/installed/mm6/01-tiers.png) · [Xeen engine capture](review/installed/xeen/01-tiers.png) · [Installed consumer checks](review/installed/verified.json) · [Source, cook, textures and bindings](review/installed/install.json) · [Winding](review/installed/winding.log) · [Rollback assets](work/before_rework/)
