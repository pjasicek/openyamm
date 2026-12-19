# MM6 Thug, Ruffian and Brigand — A3 rollout

**Installed and verified on 2026-12-02.** FighterLeath A/B/C are MM6 IDs 538/539/540, palettes 733/734/735. Each uses the 1.70 m body, its own skin and the matching variant of the separate spiked mace. Meshy spend was **0 of 35 credits**.

[Open the before/after viewer](http://127.0.0.1:8912/level_generation/creatures/mm6_fgt_rework_codex/review/viewer/?role=standing&t=0.2#mm6_fgt) · [All three tiers](review/tiers.jpg) · [Faces, shoulders and grip](review/details.jpg) · [Phase-locked gait movie](review/head_bob/walk-run.mp4) · [Indoor](review/game/in.jpg) · [Outdoor](review/game/out.jpg) · [Short report](REPORT.md)

## Installed rollout

The [body source](export/mm6_fgt.glb), [mace source](export/mm6_fgt_mace.glb), [three actor rows](integration/mm6_actors.yml) and [desktop cook with its texture sidecars](work/stage/cooked/worlds/mm6/models/) match the reviewed handoff. The source and cooked body were installed through `tools/install_model.py`. The authoritative and runtime mace hashes already matched the reviewed attachment. The three MM6 rows each received the fitted spine, neck and head bone names under the shared MM6 binding lock. Nine lines changed. The 19 referenced desktop texture sidecars matched the staging cook.

The installed MM6 validator loaded 173 descriptors on 59 models with zero refusals. The cross-world regression loaded 647 descriptors on 185 models with zero failures, and the focused Thug, Ruffian, Brigand and mace game regression passed. Winding passed for both installed sources. The installed floor, stride, Standard and MAW gait, motion and texture measurements reproduced the reviewed results. The historical comparison roots below use the original and the reviewed cook.

[Install receipt](review/installed/install.json) · [MM6 validator](review/installed/validator.log) · [All bindings](review/installed/regression.log) · [Three tiers and mace](review/installed/thug-regression.log) · [Winding](review/installed/winding.log) · [Floor](review/installed/floor.json) · [Stride](review/installed/stride.json) · [Standard gait](review/installed/gait.json) · [MAW gait](review/installed/gait_maw.json) · [Motion](review/installed/mm6_fgt.json) · [Texture](review/installed/texture.json)

| File | Baseline SHA-256 | Candidate SHA-256 |
|---|---|---|
| Source body | `7fd95239ed5d5300a9f4c9c92533929331df705135e643e93131df022b85ef96` | `4116609d1cb386c57e9b35dcca75ba590e558d61c755f2f3a68fb367e7259232` |
| Cooked body | `ef7ceb7ab1685ef27f3070d8de582398cd9bb71be4111fee3c917ba7ad90c8d2` | `e8341f1ed862bfce1f80cdf1878273c55855e8b5158e680e12f465b33123976f` |
| Source mace | `f64c40976a5bc522e1c67bd941cab98cfc254444996e699bf84ffd5953beadc2` | `f64c40976a5bc522e1c67bd941cab98cfc254444996e699bf84ffd5953beadc2` |
| Cooked mace | `e7a5071a9121de994d7171f1bc36a983cd4fb820e4864737149c4d9500758a9a` | `e7a5071a9121de994d7171f1bc36a983cd4fb820e4864737149c4d9500758a9a` |

The [handoff receipt](review/gates/handoff.json) covers the four source/cook pairs and individual desktop texture files. The [input manifest](review/gates/input_sha256.txt) includes native attack frames, HD masters, body and head paints, HIGHWAYMAN.abc, FIGHTERBASE.abc and the true-handed merged donor. The [coordinator’s backup](work/before_rework/) is the starting geometry and rollback.

## Why this attack

The native six-frame sequence lifts the fighter’s anatomical right wrist toward his left shoulder, sweeps the mace out to his right, then returns to low guard. The original MM6 frames and the three-dimensional donor poses are compared in the [native/ROM sheet](review/donor.jpg). Positive X runs toward the fighter’s anatomical left in this test.

| True donor clip | Lateral mace velocity at comparison cue | Action |
|---|---:|---|
| Highwayman Hattack1 | +9.36 m/s | Left dagger leads, then the right hand cuts inward. |
| Highwayman Hattack3 | −8.99 m/s | Crossed right hand unwinds outward. The 0.300 s effect cue falls within that sweep. |
| FighterBase Hattack2 | +1.78 m/s | Primarily an overhead stroke. |
| Clan Soldier Hattack1 | +18.40 m/s | Single-handed cut travels inward. |

The right upper arm, forearm, chest and checked wrist use Hattack3. The lower-body step comes from the fitted fighter. The free left hand balances beside the sheath. The donor’s separate 0.450 s left-weapon attack has no corresponding MM6 action. Hit uses FighterBase wince1. The native backward fall retains the opening fingers and right-side tumbling mace. The contact cue maps to **0.853 s** in the 1.340 s attack. The measured fastest outward sweep is 0.8542 s at 6.94 m/s. Hit lasts 0.750 s and Death 0.625 s. The full phase and space measurements are in the [donor trajectories](review/gates/donor.json) and [fitted socket trace](review/gates/socket.json).

## Body, paint and equipment

The fit keeps the fighter’s limb lengths, face, gloves, hair, scarf, belt and left-hip sheathed blade. The true-handed donor supplies the joint axes and spine hierarchy. Each hand retains five fingers with three joints per finger, plus arm twists. Four shoulder components were reseated so the curved steel and copper clear each other while the caps stay on the sleeve. The remaining 6,374 LOD0 triangles retain their exact rest-space corner positions.

The near atlas transfers the revision 3 colour, metal/roughness, tangent-space normal and tier region masks. Subpixel luminance detail comes from the retained body and head paint returns. The new UV charts put extra area on the face. LOD1 uses a dedicated 1040 × 512 texture set in the previous UV layout. LOD2 and LOD3 retain their reduced materials. Native tier contrast remains visible on both body and attachment. The [approved reference sheet](review/approved-masters.jpg) and [historical fighter notes](../mm6_fgt_claude/README.md) identify the original art.

| Measurement | Baseline | Private candidate |
|---|---:|---:|
| Attack motion / MM9 biped reference | 1.247 | 1.116 |
| Worst regional deformation above Standing | Hit arm +12.7 pp | Death arm +10.7 pp |
| Hit maximum above Standing | +12.7 pp | +1.6 pp |
| Near atlas occupied | 50.4% | 75.0% |
| Surface on fragmented UV islands | 14.5% | 0.1% |
| Colour and shadow triangles, body | 6,871 / 3,435 / 1,717 / 859 | 6,871 / 3,435 / 1,717 / 859 |
| Mace LOD0 / LOD2 / LOD3 | 974 / 400 / 132 | 974 / 400 / 132 |

The four cooked LOD0 texture files grow from 4.28 MB to 8.61 MB. At LOD1 they shrink from 4.28 MB to 1.24 MB. LOD2 and LOD3 reference the exact original four files at each level, totaling 685,939 and 187,523 bytes respectively. The body GLB itself grows from 2,696,452 to 2,733,320 bytes. These are desktop file sizes. The new atlas has 95 islands, median density 1,579 px/m and 90th-percentile stretch 1.30. The motion gate measures amplitude, participating body share and speed. The new strike remains above the 0.90 target and deliberately retains the original weight transfer. [Motion before](review/gates/before/mm6_fgt.json) · [Motion after](review/gates/mm6_fgt.json) · [Atlas and per-bone density](review/gates/texture.json)

## Hands, weapons and floor

Across 2,935 sampled poses covering all nine clips, exact triangle tests found zero steel/copper crossings and zero mace crossings with the body or free parts of the gloves. At the support samples both copper caps touched the underlying arm or sleeve. The widest steel/copper seam was 5.98 mm. Held handle contact is expected. The complete handle enters the collision test once clear of the releasing hand. Held hand-to-socket displacement differs by at most 0.00026 mm from the original fitted transform. Released mace world motion differs by at most 0.0010 mm after mapping the shorter death phase. The lowest spike clears the floor by 11.56 mm during Death and 11.73 mm on the corpse.

A separate [face and hair clearance test](review/gates/face-clearance.json) found zero crossings with the lateral shoulder plates across 2,037 candidate poses above the original fighter’s jaw cutoff. The 48 Hz arm gate found zero hand samples over 1 cm into the body. The attack wrist reaches 58.0°, with an all-clip maximum of 58.8°. Worst finger edge stretch is 3.20×. The shared floor check passes all tiers with the original scale and zero offset. Body and mace have zero inverted closed parts. [Crossings](review/gates/contacts-candidate.json) · [Hands and fingers](review/gates/hands.json) · [Floor](review/gates/floor.json) · [Winding](review/gates/winding.log) · [All-clip glove and mace views](review/socket.jpg) · [All-clip outfit views](review/outfit.jpg)

**LOD1 tier colours (fixed 2026-12-18).** The LOD1 region mask lost its fabric, leather and copper channels when it was shrunk as RGBA, so all three tiers were green at LOD1 (a player reported Thugs and Brigands changing colour as they move; the fault is visible in the original forced-LOD captures). `scripts/fix_lod1_mask.py` rebuilt that one image in `mm6_fgt.glb` and in the derived `kg_ns_fgt.glb`; `scripts/paint.py` now shrinks each channel separately.

## Gaits and points for review

Standard chase deliberately plays Walking. Standard wander A/B/C plays at 0.81/0.89/0.98× and chase at 1.63/1.79/1.95×. MAW chase uses Sprint. Raw Running remains available in the file. The October 22 selection and October 31 Sprint rollout determine this mapping. The generic rate audit flags fast Standard chase and MAW wander on each tier.

The Thug’s largest 1/48 s crown step fell from 18.0 to 7.1 mm at Standard chase, from 43.6 to 7.3 mm in raw Running, and from 34.1 to 15.7 mm at MAW chase. All three gaits have smaller skinned crown, chest and pelvis excursions and smaller worst real-time steps and accelerations at every tested tier speed. The raw Running head pitch and MAW Sprint’s larger swing are intentional.

Walking has up to 3.3 mm of loaded-sole drift and 30.6 mm at the wider 3 mm heel/toe contact margin, down from 336.7 and 369.8 mm. The independent toe-joint estimator yields 1.334 m versus the measured sole stride of 1.593 m and 1.602 m binding. It marks this estimate untrusted. Neither bound stride is flagged or doubtful. The worst absolute floor penetration in any gait is 0.33 mm. [Gait comparison, boot paths and thresholds](review/head_bob/README.md) · [Standard](review/gates/gait.json) · [MAW](review/gates/gait_maw.json) · [Stride report](review/gates/stride.json)

## Runtime and review evidence

New Sorpigal and Agar’s Laboratory use the private desktop cook and full actor bindings. Each camera is repeated against the archived cook. The parked parties summon all three actor IDs, with shots of Standing, Walking, Attack, Hit, Death and Dead. The outdoor tour also forces each LOD with shadows on. At this camera the outdoor figures appear Brigand, Ruffian, Thug from left to right. Indoors they appear Thug, Ruffian, Brigand. The viewer sheets use a shared camera and normalized animation phase, including different original and new Hit/Death lengths. Real-time game captures are sampled during playback.

- [Tier/pose comparisons](review/tiers.jpg), [face, shoulders and grip](review/details.jpg), [feet, fall, corpse and multiple attack angles](review/motion.jpg).
- [New Sorpigal](review/game/out.jpg), [Agar’s Laboratory](review/game/in.jpg), [forced-LOD game captures](review/game/candidate/out/lod/), [full-resolution viewer shots](review/shots/).
- [All-binding regression](review/gates/regression.log), [three tiers and mace regression](review/gates/thug-regression.log), [MM6 descriptor validator](review/gates/validator.log), [viewer check](review/gates/viewer.json).
- [Front, side and three-quarter LOD renders](review/lods/candidate/), [switch scores](review/lods/scores.tsv), [mesh analysis](review/lods/static.json), [bind-pose shadow comparison](review/lods/shadow.json).

At 450, 180 and 72 px the candidate outline changes were 0.9%, 3.0% and 7.0%, with colour differences of 7.6, 9.0 and 9.4. The baseline measured 0.9%, 2.7% and 6.5% at 7.3, 9.0 and 9.3. All transitions are within the production limits. The largest bind-pose shadow protrusion share over one game unit was 1.75% (LOD3 shadow against LOD1 colour). Inspection of the [matched outdoor LOD captures](review/game/lods.jpg) showed intact silhouettes, shoulder caps and tier colours. A [solo Thug at shadow qualities 1 and 3](review/game/shadows.jpg) showed the released weapon beside the right hand, clear of the legs and body. I found no new self-shadow blotches on the lit leather or plates. The [normal convention check](review/gates/normals.log) retained all maps.

## Credits and reproducibility

Original MM6 FighterLeath frames and palettes, and MM9 Highwayman/FighterBase/Clan Soldier donor motion, come from the local game archives. The prior OpenYAMM fighter projects supplied the approved HD art, body, head, tier paints, five-finger gloves, reduced meshes and mace. The October h01 rollout supplied the Sprint. This candidate used the local true-handed MM9 conversion and available animation library. No paid job ran.

The private build order is layout, paint transfer, donor fit, shoulder seating, then gait correction. Staging and verification use the [project scripts](scripts/). Heavy jobs use the project heavyslot wrapper. Desktop cook, comparisons and gate outputs stay in this project.
