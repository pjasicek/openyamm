# MM7 Devil Worker, Warrior and Captain · first correction

**Installed December 3, 2026 after user review.** MM7 Devil Worker, Devil Warrior and Devil Captain now use source `24274f88d38c` and desktop cook `6c579ae86e0d`. All 16 texture sidecars and the three original binding rows match the reviewed package. The user accepted the measured walking and reduced-eye tradeoffs. The production replay showed all three skins and ranged combat. MM7 accepted all 276 descriptors; the cross-world actor regression passed all 647. [Installed receipt](review/installed/installed.json) · [Post-install validation](review/installed/signoff.json) · [Three tiers in game](review/installed/three-tiers.jpg) · [Live ranged combat](review/installed/combat/ranged.mp4).

**Hold promotion.** The revised right claw clears the stepping foot and calf throughout the sampled Attack on all four colour and four shadow meshes. The common gate’s wrist roll, rotation step, angular acceleration and arm penetration checks now pass. It still reports 123 failures, down from 393 on the archived parent and 686 on the installed body. The remaining six classes are foot yaw, free-palm orientation, raw Walking knee bend, resting sole height, floor penetration and reduction ratio. The coordinator retains the lease. [Review summary](REPORT.md) · [Measurements](review/revision1/RESULTS.md) · [All original failures](review/revision1/failure-reconciliation.json)

[Authoritative source](export/mm7_m178.glb) SHA-256 `24274f88d38c51e3bc6671a4a4808edcbca00dc7b2fdda4eab2410712af4a634`. [Private desktop cook and 16 texture sidecars](export/desktop/worlds/mm7/models/) SHA-256 `6c579ae86e0d64508e1fe68a937d2838e8bbaab1e9599b413cb69ecc2ffe7d29` for the body. The package totals 9,213,596 bytes. The two immutable generations are the [installed baseline](work/before_rework/) and the [coordinator’s archived parent](work/review1-before/). Meshy jobs and debits for this correction are zero.

[Served comparison](http://127.0.0.1:8912/level_generation/creatures/mm7_m178_rework_codex/review/viewer/) · [Side-by-side game movement at 1×](review/revision1/game-side-1x.mp4) · [Matched indoor and outdoor captures](review/revision1/matched-game.jpg) · [Attack at 1×](review/motion.mp4) · [Face, knee, claw and tail](review/details.jpg)

## Gate decision

The final Attack/MM9 ratio is 1.32 and the worst deformation above Standing is +11.0 pp. Near atlas coverage is 63.4% with 0.6% fragmented area. The near corpse rests 0.25 mm above the floor. All 64 fitted bone segments maintain their lengths, and the winding audit found zero inverted closed parts. MM7 accepted 276 descriptors on 71 models, the 647-binding regression passed, and the viewer exercised 33 role/tier switches without an error.

Of the original 393 failures, 283 clear and 110 persist. The 13 newly failing rows are twelve raw Walking knee rows and the colour3 right foot in Attack. Maximum raw Walking bend is 103.1° against 60°. The colour3 foot penetrates 2.017 mm at 0.1042 s against a 2 mm limit. The reduced left sole reaches 10.688 mm against 10 mm. The greatest yaw and palm readings are 83.96° and 146.97°. The higher LOD ratios preserve the accepted silhouette within the original triangle budget. All six classes remain open. [Exact poses](review/revision1/gate-poses.jpg) · [Thresholds, times and original/revised mesh readings](review/revision1/failure-reconciliation.json)

At real game speed the worst grounded Jog marker spans 72.4 mm across submitted frames, down from 204.9 mm. The Captain’s transform/pose timing discrepancy accounts for that 72.4 mm. Walk2 reaches 54.3 mm in game, compared with 48.3 mm for the parent. Continuous-clip Walk2 improves to 10.1/9.6 mm, and both Jog toe spans stay under 1 mm. All eight meshes have measurable toe and pad plants. Maximal flight clearance is 36.6 mm on Jog colour0 and 49.1 mm on colour3. [Twelve paired game passes and actual world travel](review/revision1/RESULTS.md#actual-game-travel) · [Normal-speed film](review/revision1/game-side-1x.mp4)

## Original body and donor

The three MM7 descriptors share the installed wingless body. The upright crest, short muzzle, armour, teeth, yellow eyes, long curled digits, toe pads, rear spurs and upturned spiked tail come from the MM7 mesh. Its standing height is 1.761 m. The fitted right hand spans 33.5% of standing height, compared with 16.7% on the 2.686 m Lesser Demon. The native claw hangs below the knee. The accepted body and head masters, Smart Topology, two paint returns, reduction and h12 gait provide the source surface and performance. [Sources and history](work/revision1/parent-readme.md) · [Native attack and fall](review/native.jpg) · [Matched MM9 geometry and poses](review/donor-poses.jpg) · [True-handed rig and individual joint fit](review/fit.json)

Hattack1 supplies right-hand, shoulder, finger, jaw and tail motion for the native overhead lunge. The recoil, face-first fall, jaw and eight-joint tail retain the parent fit. All four digits per hand keep their phalanges. The neck and head support 40° yaw and 20° pitch. There are ten named clips. Walk2 and Jog drive wander and chase. Walking and Running remain available as raw clips. [Game binding and reach at each phase](review/contract.json)

## First correction

The foot solve uses the actual skinned pad and two fitted leg segments. It constrains the contact vertex in signed forward travel, rolls the toe around its support point and reserves the flight interval for unloading. The knee follows the native forward bend. Only reduced sole patches that lost support in reduction receive local geometry correction. The walk keeps its lurch and the run keeps the parent’s arm and tail rhythm. [Toe and pad tracks for colour and shadow meshes](review/revision1/contacts.json) · [Normals, floor, stride and game-rate motion](review/after/)

The attacking wrist uses smoothed world orientation and distributed shoulder and forearm twist. Its outward arc and late elevation clear the stepping foot during follow-through. The rear leg load, lead step, crouch and right overhead release come from the MM7 action. Melee, ranged and cast share Attack with the 0.886 s marker. The charge follows claw_r on B_R_Hand, local offset [0, 0.12, 0]. The private tests use native fire attacks and spells for descriptors 220, 221 and 222. [Palm arc](review/palms.jpg) · [Ranged fire](review/fire.jpg) · [Signed nearest surfaces](review/revision1/signed.json)

Palettes 44, 45 and 46 give the Worker its ochre hide, the Warrior teal and the Captain red. The inherited hide/plate dark-end gains are 0.86/0.91, 0.88/0.93 and 0.76/0.87, tapering to 0.98 for highlights. The source paint and ORM/normal maps are reused. The correction transfers original painted eye IDs across the reduced surfaces and feathers palette exclusion near the eyelid. The cooked sampler rematches reordered triangles by all three positions and UVs, then tests held-out visible samples and actual pixel centres against the decompressed BC7 mip chain. The far materials retain 512 and 256 pixel maps. At 72 px the crest, body and tail still distinguish the three tiers. The four long fingertips and individual teeth merge in distant views. [Palette and eye comparison](review/revision1/eyes.jpg) · [Eye filtering and neighbouring texels](review/revision1/cooked-eye-sampling.json) · [Matched sizes](review/sizes.jpg)

## Reproduction

Run from the pilot directory with the current lease in the environment. The two inputs are the coordinator’s immutable parent source and the actual installed backup. The commands reuse the project’s private scratch, pinned game, selected release profile and existing archived parent captures. The release search can be reproduced with `scripts/heavy.sh 16 python3 "$p/scripts/revision_release.py"` after building the gait source.

```bash
p=level_generation/creatures/mm7_m178_rework_codex
scripts/heavy.sh 4 python3 "$p/scripts/revision_gaits.py"
scripts/heavy.sh 4 python3 "$p/scripts/revision_eyes.py" "$p/work/review1-before/source/mm7_m178.glb" "$p/work/revision1/eyes.glb"
bash scripts/revision_finish.sh
```

The finishing script stages the authoritative source, cooks the referenced OYTEX maps and runs the final geometry, game and browser checks. Blender runs headless at four threads with a 16 GB cap. The game cap is 6 GB. All heavy jobs use the shared slot guard. To reproduce the archived-parent runtime comparison separately, use `scripts/heavy.sh 6 bash "$p/scripts/revision_passes.sh" parent`. [Cook and texture hashes](review/after/cook.json) · [Immutable parent and baseline hashes](review/revision1/immutable.json) · [Final evidence receipt](review/revision1/handoff.json)
