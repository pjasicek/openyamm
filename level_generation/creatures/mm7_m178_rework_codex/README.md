# MM7 Devil Worker, Warrior and Captain

This private A11 pilot fits the MM9 Lesser Demon's joint axes and selected motion onto the installed MM7 Devil. [Coordinator report](REPORT.md) · [Interactive comparison](http://127.0.0.1:8912/level_generation/creatures/mm7_m178_rework_codex/review/viewer/) · [Measurements and gate results](review/MEASUREMENTS.md)

The source GLB is in [export](export/mm7_m178.glb). The [desktop model and external OYTEX maps](export/desktop/worlds/mm7/models/) and the [editable Blender scene](work/devil-fitted.blend) are private. The [cook receipt](review/after/cook.json) enumerates the maps the runtime body uses. The [baseline source, desktop cook, three binding rows and SHA-256 values](work/before_rework/) were supplied by the coordinator. The [contract check](review/contract.json) compares both baselines against production, resolves all world model consumers and checks the mounted files by hash. The coordinator retains the lease and owns promotion.

## Handoff decision

**Hold for rework.** The near atlas and Attack/MM9 thresholds pass. The full-body gate still records 393 failed rows, including near-LOD arm clearance and the raw gait. The right claw just touches the foot at 0.997 s. Jog's worst loaded toe slip is 178 mm and its maximum transition clearance is 109 mm, compared with 58 and 287 mm installed. Walk2 reduces loaded toe slip to 19 mm, with a 5.2 mm transition maximum. The fitted fall and dead pose clear the near triangle-pair checks. Its corpse's lowest vertex sits 0.3 mm above the floor.

The exact near-surface check finds 0.32% of eye samples above 10% palette weight, with a 95th percentile of zero. The conservatively matched LOD2 eye-boundary probe finds 6.9% above 10%. The eyes read yellow in the close-ups. The 72-pixel view retains the tier, crest and tail with little separation between individual teeth or fingertips. The measured normal convention is positive at all material resolutions. The closed-part winding check found zero inverted components. The final desktop weighs 9,171,372 bytes including 16 referenced OYTEX maps. The installed bundle weighs 9,268,806 bytes.

Each tier released its existing fire missile and native spell in the hostile range test. Reset-to-Standing, fixed-camera Temple frames show the glow following the overhead right hand. The independently sampled model-space socket stays 27.94 mm from the palm surface in both bodies. The engine accepted all 276 MM7 descriptors and passed all 647 MM6/MM7/MM8 actor bindings. [Grounded pursuit trace](review/game/after/pursuit/engine.log) · [Walk and run in the actual game](review/game/after/gait/) · [Temple wind-up and release](review/palms.jpg) · [Recorded front, side and rear](review/playback-frames.jpg).

## Body and source material

The 220/221/222 descriptors use one grounded wingless body. The hands, upcurled tail, skull and shoulder spikes, teeth, eyes, ventral plates, hooked toes and heel spurs come from the installed mesh. The five approved body and five head views, Smart Topology and existing body/head paint returns are local. Geometry follows the accepted reduction and the later h12 gait export. [Body masters](../mm7_m178_claude/references_hd/) · [Head masters](../mm7_m178_claude/references_head/) · [Meshy returns](../mm7_m178_claude/meshy/) · [Reduction review](../mm7_m178_reduce_claude/README.md) · [h12 gait](../gait_rollout_20261031/h12/README.md)

The original MM7 standing height is 1.761 m, compared with 2.686 m for the true-handed Lesser Demon. Wrist-to-tip reach is 33.5% and 16.7% of standing height respectively. The lowest native claw extends 22.4% of standing height below the knee. The donor tip is 9.7% above it. The fit keeps the MM7 pivots and mesh lengths. Arm and leg axes follow the donor, with the original hand, neck, head and ankle bases preserved for gameplay. Each hand has a thumb and three articulated fingers with three phalanges. The donor jaw drives the chin and rigid lower teeth. The native tail retains eight joints, with small motion contributions from the Lesser Demon's tail. [Per-joint fit](review/fit.json) · [Hand topology](review/finger-topology.json) · [Proportion study](review/donor-study.json) · [Donor poses](review/donor-poses.jpg)

Hattack1 has the stronger right-hand action. Its shoulder, arm, finger, jaw and tail motion is blended onto the reviewed MM7 overhead lunge. Hattack2 emphasizes the opposite hand. The native aa–ah front/side sequence sets the rear-foot load, forward left step, crouch and downward blow. The da–dd sequence sets the face-first fall. Standing, walk, run, wince1, fidget1 and die1 supplied local joint motion. Stage 2 has snake hands and wings. The Imp has a weapon socket. [Native sequences](review/native.jpg) · [Parsed donor skeletons, actions, events and sockets](work/donors.json)

## Gameplay and material decisions

A smooth right-wrist correction begins at 0.94 s and ends at 1.26 s to clear the left shin during follow-through. The fitted strike reaches its maximum right wrist speed before this correction starts. [Repair search](review/wrist-repair.json)

All three rows keep scale 107.9, yaw −π/2, Walk2 at stride 2.1506 and Jog at 2.9536. The ten named clips include raw Walking and Running. MM7 also uses Standing, Fidget, Attack, Hit, Death and Dead. Independent B_Neck and B_Head retain 40° yaw and 20° pitch look. The shared motion evaluator uses Walk2 for wander and Jog for chase. Standard and MAW results are in [Standard](review/after/gait-standard.json) and [MAW](review/after/gait-maw.json).

Melee, ranged and cast share Attack with a marker at 0.886 s. Ranged and cast charge claw_r on B_R_Hand at local [0, 0.12, 0]. The donor's jaw RangeAttack socket stays with the donor. The strike keys are retimed locally around the right wrist's peak. MM7 maps the gameplay timer to the bound marker during wind-up and follows the rest of the clip at release. The AI trace's action-time value and animation seconds are distinct clocks. The original fire missile and native Fireball, Meteor Shower and Incinerate abilities come from the installed gameplay data. [Emerald Island combat](review/game/after/combat/) · [Fire comparison](review/fire.jpg)

The Worker uses ochre/brown (palette 44), the Warrior teal/green (45), and the Captain red with brownish plates (46). The near layout projects existing colour, ORM, tangent-space normal and both region channels. The high-resolution paint adds local surface detail. Near and mid masks exclude the original ivory, eye and tooth classes. A second projection uses the actual reduced geometry to carry the original protected classes and their colour into the distant mip footprints. A one-texel guard excludes the two region channels around those physical samples. Hide and plate ramps use distinct factors for each tier. Relative near-black gains are 0.86/0.91, 0.88/0.93 and 0.76/0.87, tapering to 0.98 at the bright end. This preserves legible ridges in dark rooms while bringing the three hides closer to the native sprite values. The dedicated mid material uses a 1040 × 512 projection in the original UVs. Its RGBA palette mask is resized as four independent data channels. A screenshot hue check covers all three tiers at every forced viewer LOD. [Actual engine LOD0–3](review/engine-lods.jpg) · [Rendered tier check](review/rendered-tiers.json) · [Final material and geometry identity receipt](review/final-material-receipt.json). Distant texture sizes stay at 512 and 256. [Measured native and model luminance](review/shade.json) · [Protected masks](review/protected-classes.json) · [Distant surface projection](review/protected-surfaces.json) · [Skinned-surface feature samples](review/feature-sampling.json) · [Tier and size comparison](review/sizes.jpg)

## Verification and reproduction

Execute from this project, with the coordinator's lease token in the environment. The heavy wrapper obtains one of the shared three slots. Blender runs headless through the project wrapper at four threads. All work and mounted overrides are private. Production hardlinks are read-only inputs to the procedure. New private files replace directory entries atomically.

```bash
p=level_generation/creatures/mm7_m178_rework_codex
bash scripts/build.sh
scripts/heavy.sh 6 bash "$p/scripts/check.sh"
scripts/heavy.sh 4 bash "$p/scripts/verify_numeric.sh"
scripts/heavy.sh 16 bash "$p/scripts/blender_checks.sh"
scripts/heavy.sh 6 bash "$p/scripts/game_runs.sh"
scripts/heavy.sh 4 python3 "$p/scripts/viewer.py"
scripts/heavy.sh 4 bash "$p/scripts/browser.sh"
scripts/heavy.sh 4 python3 "$p/scripts/sheets.py"
scripts/heavy.sh 4 python3 "$p/scripts/tier_pixels.py"
scripts/heavy.sh 4 python3 "$p/scripts/contract.py"
scripts/heavy.sh 4 python3 "$p/scripts/class_correspondence.py"
scripts/heavy.sh 4 python3 "$p/scripts/ribbons.py"
scripts/heavy.sh 4 python3 "$p/scripts/report.py"
```

The viewer uses the coordinator's repository-root HTTP server on port 8912. The checker cycles all tiers and bound roles. The full raw clips, forced visual LODs, camera presets, timeline and real gait rates are available in the viewer. [Checker output](review/logs/viewer-check.json) · [Normal-speed comparison](review/motion.mp4) · [Multi-angle recordings and clock samples](review/playback/) · [Close-ups](review/details.jpg) · [Colour and shadow outlines](review/lods.jpg) · [Matched indoor/outdoor captures](review/game.jpg)

The dense audit uses stored clip keys, 541 uniform samples, additional impact samples and interval midpoints. It skins all four colour and four shadow meshes. Absolute floor, continuous loaded heel/toe/pad displacement, support and transition maxima, ankle roll, head pitch and true crown/chest/pelvis/tail excursions are in the [installed](review/before/dense.json) and [candidate](review/after/dense.json) results. Loaded displacement follows the same vertex and includes the wrapped boundary at the bound stride. Landmark speeds and accelerations use a 48 Hz game observation interval at every evaluated gait rate. The triangle audit intersects posed mesh surfaces at 501 or more times per clip plus stored keys. Its failure times refer to clip seconds. The common posture envelope comes from each installed clip plus 5% of standing height (88 mm) and 10° trunk lean. [Paired intersection audit](review/after/overlaps.json) · [Full arm, hand, foot and LOD gates](review/after/body-gates/gates.md) · [Posture limits](scripts/native-posture.json)

No Meshy job or purchase was submitted for this pilot. The local donor and paint returns covered the work. Pilot debit is 0 of 45 credits. Historical paid returns belong to the original project.
