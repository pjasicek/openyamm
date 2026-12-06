# A20 · MM6 Spider, Giant Spider and Huge Spider

Private pilot awaiting the user's decision. Meshy spend was 0 of 45 credits. The production source, desktop cook, twelve textures and three mounted bindings match the coordinator's backup. The verified lease belongs to `rework-a20-spider` for `mm6:spi1`. The current mounted registries have three direct consumers, all in MM6. [Inventory](review/baseline-verification.json)

[Open the matched viewer](http://127.0.0.1:8912/level_generation/creatures/mm6_spi1_rework_codex/review/viewer/#mm6_spi1) · [Temple wander and chase at 1×](review/game/comparison.mp4) · [Temple stills](review/game/temple.jpg) · [Matched poses](review/matched.jpg) · [Donor comparison](review/donors.jpg)

## Motion and appearance

Both LoMM bodies were extracted with their original key times. SPIDER's 41-node rig opens both jaws and closes them together at its 640 ms bite. SPIDER2's 49-node rig raises the forelegs asymmetrically at its 409 ms strike. SPIDER supplies the bite and recoil. SPIDER2's walk and run alternate the two support sets seen in the native views. Its gait is fitted to the accepted gait lengths, with each planted tarsus measured at its mesh tip. The five HD masters, native views and masks, palette sheet and accepted paint supply the appearance. [Raw donors](work/baseline.json) · [Native tiers](review/native-tiers.jpg) · [HD and native views](review/native-and-masters.jpg) · [Reference hashes](review/reference-sha256.json)

At 0.272 s the front tips rise to 367.1, 334.3 mm and the fangs open to 135.8 mm. At the bound 0.442 s key the tips of the two fangs are 16.2 mm apart. Both sockets reach their furthest forward position on that same sample. Their socket-to-mesh errors are 2.5, 2.2 mm. The mouth points forward and down. Both forelegs recover, and at 0.750 s the fang gap is 54.8 mm. The mounted sprite uses native contact frame 4. In the Temple the AI trace reports [0.492] s of action time. The marked-action renderer maps the clip's 0.442 s key onto that gameplay contact. [Both socket trajectories](review/after/bite.json) · [Temple trace](review/game/after/game.log)

The native fidget slot is 0.750 s in all three rows. The accepted clip was 1.000 s and now finishes in the slot. Death rolls 180° and curls the lateral toe span from 1.000 to 0.843 m. During the original tumbling arc the lowest surface ranges from -9.2 to 182.4 mm relative to the floor. The final Death mesh and held Dead mesh coincide. The settled minimum is -0.87 mm relative to the floor. [Floor](review/after/floor.json) · [Pose measurements](review/after/physical.json)

## Before and after

| Measurement | Installed | Pilot |
|---|---:|---:|
| Attack relative to MM9 non-bipeds | 0.594 | 0.989 |
| December regional excess, Attack spine | 0.1 pp | 0.3 pp |
| Largest excess including generic limb regions and all clips | 3.5 pp | 4.7 pp (Death, other) |
| Near atlas occupied | 40.9% | 61.8% |
| Surface in fragmented charts | 4.7% | 3.7% |
| Visible triangles, LOD0 through LOD3 | 5,260 / 2,629 / 1,314 / 657 | 5,260 / 2,629 / 1,314 / 657 |
| Maximum planted drift in mm, Walk2 / Run2 / Sprint | 12.89 / 29.26 / 43.53 | 0.09 / 0.56 / 0.64 |

The motion ratio uses the December median amplitude, body share and peak speed for 25 MM9 non-bipeds. Regional excess is relative to each body's Standing pose. The near atlas reuses the painted albedo, mask and material maps, with tangent normals reoriented after packing. Sampling the same surface points gives 0.79/255 base-colour error and 99.73% ramp-label agreement. LOD2 and LOD3 preserve their painted maps and triangle topology. Their vertices were adjusted to follow the finer silhouette and their shadow shells were tucked. [Paint correspondence](review/paint-fidelity.json) · [Per-tier metrics](review/metrics.json)

| Mounted name | Monster ID | Palette | Native scale | Model scale | Wander / chase speed | Planted drift in world units, Walk2 / Run2 / Sprint |
|---|---:|---:|---:|---:|---:|---:|
| Spider | 634 | 822 | 0.699997 | 130.00 | 300 / 600 | 0.012 / 0.073 / 0.083 |
| Giant Spider | 635 | 823 | 0.899994 | 167.14 | 280 / 560 | 0.015 / 0.094 / 0.106 |
| Huge Spider | 636 | 824 | 1.099991 | 204.28 | 260 / 520 | 0.019 / 0.114 / 0.130 |

The two support groups are L1/R2/L3/R4 and R1/L2/R3/L4. Strides are 0.4845, 0.6998 and 1.018 m. The minimum vertical knee offset above the hip–ankle axis across both sides is 16.63 / 14.15 / 4.99 mm respectively. The signed floor and translated toe tests sample 577 phases. A separate triangle intersection test samples 97 phases per clip. Walk2 and Run2 keep at least four tips within 10 mm of the floor. All eight tips exceed that height for 4.2% of Sprint. The proximal plates meet around the thorax. [Every leg and phase](review/after/gait-traces.json) · [Leg pairs](review/after/leg-intersections.json) · [Legs against torso](review/after/limbs-and-torso.json) · [Attachments](review/after/attachments.json)

## Switches and game checks

The comparison uses each cooked primitive's culling setting and the cooked texture mip chain. The down switches are 450, 180 and 72 projected px. The up switches are 550, 220 and 88 px. Frozen corpses use 1.5 times those sizes. Each shadow cascade was compared with every finer visible level it can draw beside. The table shows the largest outline disagreement at each down switch, and the largest colour difference for any tier on a 0–255 scale. [Switch pairs](review/switch-pairs.jpg) · [All angles and thresholds](review/switches.json) · [Signed surface distances](review/parity-and-shadows.json)

| Down switch | Installed outline / colour | Pilot outline / colour |
|---|---:|---:|
| L0 → L1 | 2.66% / 10.07 | 2.62% / 10.20 |
| L1 → L2 | 7.86% / 14.96 | 5.98% / 12.51 |
| L2 → L3 | 12.12% / 12.01 | 11.73% / 10.76 |

The largest fraction of a shadow sampled more than one game unit outside visible geometry fell from 22.20% to 4.60%. The three tier results are 1.80 / 3.27 / 4.60%. The outdoor plates show matched low and high shadow quality with real actor bindings, plus forced visible levels. The Temple movie uses native friendly wander and hostile chase at 1×, a fixed camera and 30 fps. The recorder wrote 800 installed frames and 800 pilot frames, with zero dropped. [Outdoor baseline](review/game/before/game-switches.jpg) · [Outdoor pilot](review/game/after/game-switches.jpg) · [AI speeds and positions](review/game/after/gait-rates.json)

The compare viewer passed all 36 switches. The shared Standard and MAW gait and floor checks passed. The winding audit found zero inverted closed parts. MM6 loaded 173 descriptors on 59 models with zero refusals. The cross-world regression loaded 647 descriptors on 185 models with zero failures against the private desktop cook. [Cook receipt](review/after/cook.json) · [Game regression](review/game/regression-receipt.json) · [Gate summary](review/acceptance.json)

## Review decision

The front-left tibia still intersects the second left femur in 4/97 Run2 phases and 8/97 Sprint phases, down from 22/97 and 27/97. Walk2 clears this pair. [Contact close-ups](review/shared-shoulder.jpg) · [Measured intersection spans](review/shared-shoulder-span.json)

The three palettes and size progression remain distinct in the matched views. Both fangs are visible at contact. The low- and high-quality sunlight captures show consistent shading across the abdomen. The open decision is whether the remaining front-leg contact is acceptable for this family.

Approval remains pending. Candidate source SHA-256 `7dacb55901beaf480489854fa501f8587dfc96394d420b6f7e1187d7a1f480dc`. Private desktop SHA-256 `54dec18cd6a46ddb1055111b845fcc4a464c4af880743e93fcc0a3c810c3ae54`. [Source GLB](export/mm6_spi1.glb) · [Packed editable Blender scene](work/mm6_spi1_motion.blend) · [SHA-256 manifest](review/evidence-sha256.json) · [Ed25519 signature](review/evidence.sig) · [Pilot public key](review/pilot-public.pem)

From the project directory, `openssl pkeyutl -verify -pubin -inkey review/pilot-public.pem -rawin -in review/evidence-sha256.json -sigfile review/evidence.sig` verifies the pilot evidence signature. The coordinator retains the lease. Production installation requires the user's approval.
