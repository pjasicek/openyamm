# MM7 elven man · A07 · monsters 340–348

One Astra session, requested gpt-6.3-astra xhigh. Session ID 01a28d7d-438f-7102-847f-9b1562c908d6. The launcher writes astra_s1.pid and astra_run_s1.log.

| Step | State | Evidence |
|---|---|---|
| Before | Live rows checked, all groups captured including fight tours | review/ingame/before_* |
| References | Original m332 sprites and selected October HD views | references_hd/, review/inputs/ |
| Model | Shape revised after lead review, original in work/stage1_original | review/STAGE2_REPORT.md |
| Motion | Lead accepted the Stage 2B arms and seven actions | work/stage2.blend, work/candidate.glb, review/STAGE2B_REPORT.md |
| Textures | Lead accepted Stage 3, 20 of 60 credits | work/stage3.blend, review/STAGE3_REPORT.md |
| Delivery | Lead accepted Stage 4. Astra exited after astra_s4.pid | export/mm7_m332.glb, work/stage4.blend, review/STAGE4_REPORT.md |
| Stage 4 install and game review | Installed 2026-12-19, all nine skins checked in game | review/ingame/, work/before_install/ |
| Stage 4 checks | All-world validation and focused binding case passed. Full actor suite 191 passed, 2 failed outside m332 | review/validation.log, binding.log, actors.log |
| Stage 5 | Installed revised skin, highlights and hair on 2026-12-19. The worker recorded in astra_s5.pid exited. Awaiting user review | export/mm7_m332_s5.glb, work/stage5.blend, review/STAGE5_REPORT.md |
| Stage 5 review | All nine variants checked, 84 captures in 21 tours. All-world and focused checks passed | review/s5/live5_*.png, review/s5/validation_recheck.log, review/s5/binding.log |

In the textured master, change the scene custom property **Monster ID** from 340 to 348 to preview each palette.
Keep the Stage 4 master linked to `textures/final/`. The accepted Stage 3 master uses `textures/graded/`.
The delivery report lists the offline replay, portable models, viewer instructions, binding changes and checks.

Use the native nine hair and hose palettes. The right hip sheath stays on the belt. The game uses Standing for attacks and casting.
Follow ../astra_prompts/ORCHESTRATOR.md and ../astra_prompts/mm7/A07_mm7_m332.md. Keep all other actors intact.

## Installed version · Stage 5

The user flagged the waxy skin after Stage 4. The m322 and m342 sessions recommended restoring local colour
and relief, baking contact shadows and varying the highlights by material. See `lead_briefs/LEAD_REVIEW_S4_PAINT.md`.
I accepted the revised paint for installation after checking it with the original bindings in a private game mount.
The cheeks have more colour. The throat and collarbones read in daylight, even as the head turns. The dark and
white hair retain distinct locks. The planes under the jaw and at the ears remain visible up close.

The revision reused the two saved 4K returns and cost zero additional credits. For replay see
`review/STAGE5_REPORT.md` and `scripts/stage5.sh`. The current viewer is `review/s5/viewer/index.html`.
The original Stage 4 source, rows and receipts are in `work/before_s5/`. Use `export/mm7_m332_s5.glb`
with `tools/install_model.py --world mm7 --name mm7_m332.glb` for the current model.

I verified that all 1,438 non-image buffers, all eight masks, the colour ramps and the nine actor rows match
Stage 4. Only 24 images and two highlight settings changed. The installed model and all 32 texture files
matched the private cook byte for byte. Standard and MAW play both gaits at 1×. Floor contact passed all nine.
The viewer loaded all 280 combinations of actions, variants and detail levels. See `review/s5/gait.log`,
`gate.json` and `viewer_check.json`.

The installed comparisons are in `review/s5/`. Start with `live5_face.png` and `live5_light.png` for the
previous and revised portraits. The same daylight cheek samples read 128–141 before and 128–142 after.
`live5_history.png` shows all nine variants before the rebuild, at Stage 4 and at Stage 5. See `live5_gaze.png`
for head turns, `live5_distances.png` for automatic and forced detail levels, and `live5_fight.png` for the
fall and landing. Original frames and tour files are in the `review/ingame/` folders containing `live5`.

The shared executable was rebuilt during the first all-world check. Both builds accepted 1,382 descriptors
on 420 models, zero refused. The newer build passed the focused MM6–8 case with all 647 descriptors on 185
models. The installed model hashes stayed constant. The full actor suite ran at Stage 4 only, as recorded below.

## Stage 4 · Model and motion retained in Stage 5

The MM9 peasantm1 skeleton is fitted to the new elf with added finger, twist and hair controls. Standing and
Walking come from peasantm1. Jog and Hit use nobleman Running and Hit. The fall uses highwayman Death2 and
holds its last frame in Dead. Fidget mirrors the pmale library's fidget1 toward the right hip.
The new timings follow MM9 cadence. The old model's 5.1 s idle, 1.167 s walk, 0.76 s jog, 9.433 s fidget
and 3.633 s death are now 3, 0.9, 0.8, 3.367 and 1.1 s. Hit and Dead remain 0.5 and 1 s.

The installed model is `worlds/mm7/models/mm7_m332.glb` under both `assets_source` and `assets_dev`.
The original source and nine rows are in `work/before_install/`. Use the source through `tools/install_model.py`.
The new rows in `assets_dev/worlds/mm7/models/actors.yml` differ only in walk and run strides (1.224, 2.184 m).
Scale remains 102.62, yaw −π/2, look 45°/25°. The installed models, backup and master hashes are recorded
in `creature_3d_progress.json`. Both 4K retextures succeeded for 10 credits each. Expiring query parameters
were omitted from the receipt URLs. The paid tasks need no rerun.

## Stage 4 lead review

- At 1.75 m the old model measured 530 mm across the shoulders, 324 mm at the waist and 203 mm at the thigh.
  The new one measures about 504, 300 and 158 mm. I accepted the narrower outline. Front, back and aligned
  three-quarter body overlap fell to 88.9–89.6% against the heavier HD views. The near ear extends further
  in the three-quarter portrait. See `review/STAGE2_REPORT.md` for the missed landmarks.
- The head, ears and tie rotate together. The tail below the tie bends clear of the waistcoat. A shallow
  crease at the raised left arm and local stretching in the tail at landing remain visible in close inspection.
  The eyes soften at the first distance switch. At the farthest switch fingers and laces blend together.
- The runtime colour and shadow levels have 11,936 / 4,502 / 1,902 / 1,034 triangles. 97 joints, at most
  four weights. Winding passed, zero inverted closed parts. The floor audit passed all nine. Standard and MAW
  both play Walking and Jog at 1×. The 12 independent head turns are in `review/look_final.png`.
- The viewer passed 280 switches. A3 played all seven actions at normal and half speed. Software recording
  captured only three video frames for Hit at 1×. The six timed samples and half-speed pass show the recoil.
  See `review/STAGE4_REPORT.md` for replay and `review/viewer/index.html` for the local viewer.

### In-game evidence under review/ingame

| Sheet | Check |
|---|---|
| comparison.png, before_after.png | Whole figures and close pairs on Emerald Island |
| nine.png, gaze.png | 340–348, native hair and hose colours, head tracking |
| head.png | Grey hair, ear shapes, jaw and low tie on 343 |
| distances.png | Automatic and forced LOD1, 2 and 3 at the same camera |
| fight.png | 343 with keep_corpses on, from standing to rest |
| sprites.png | Matching cameras in New Sorpigal and Agar's Laboratory. Original sprites via an isolated archive mount |

With the same 09:00 lighting, sampling equivalent patches on the two different silhouettes gave cheek luma
111–118 → 128–141 and throat 148–151 → 138–151. I kept the closer skin match, quieter cloth and detail in the
white hair (245 → 217). The nine hair readings in ID order were 54, 133, 201, 112, 147, 217, 178, 162 and 90.
Hose read 65, 48, 44, 43, 68, 67, 33, 94 and 103 after removal of the bright mottling.
The model retains the prior installed height, about a fifth taller on screen than the legacy sprites.

Each group of three has close, near, mid, fight and gaze tours. The civilians run away. The normal settings
turn the body into a loot bag. For the unobstructed death sequence I moved off the dock and enabled
`video.keep_corpses` just for that run. Each capture directory has its tour and logs. A first warmup failed
on a missing texture for m342 during another install. Its texture became available and all m332 tours reran
without a model error. Artistic acceptance remains with the user.

## Stage 4 validation on 2026-12-19

The normal game binary and both installed m332 hashes stayed unchanged throughout validation. No game code
changed. This family has no separate regression case.

- All-world actor validation accepted 1,382 descriptors on 420 models, zero refused.
- `mm6_mm7_mm8_actor_models_build_every_binding` passed separately and in the suite, 647 descriptors on 185 models.
- The actor suite passed 191 of 193 cases. `every_map_loads_and_builds_its_actor_models` reported missing models
  or textures on 42 MM9, 14 Hesper and 51 Xeen maps. No MM6, MM7 or MM8 maps were in the failure list.
  `hostile_actor_uses_long_party_acquisition_despite_short_relation` also failed in isolation. Its test fixture
  sets actor 53 to monster 184 and checks party acquisition. Neither failure names or tests an m332 binding.
