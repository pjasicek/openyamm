# Astra Blender route: a hand-modelled humanoid driven by a lead (Claude)

> **Who models:** a Claude subagent by default; Astra only when the user asks for it (user, 2026-12-23). Gates and lessons below hold for both. Start: [lead guide](astra_prompts/ORCHESTRATOR.md), step 3.

> **How to texture (since the December wave):** [paint-over texturing](PAINT_OVER_TEXTURING.md), not one Meshy paint of the whole figure. It replaces the Meshy part of stage 3 below.

The second humanoid route, beside the [humanoid NPC playbook](CLAUDE_HUMANOID_NPC_PLAYBOOK.md)'s default (Meshy
Smart Topology body plus a source-frame rig). Here an agent **models the body in Blender from scripts**: geometry,
rig, weights and clip fitting. Meshy only paints it, on frozen UVs. Claude is the lead: it writes the briefs, looks at
every full-size render, adds gates, and does the install and the in-game check.

Reference project: `mm6_pfem_astra/` (MM6 New Sorpigal peasant woman, PeasantF1 A/B/C, 2026-12-17/18). User verdict
"very good", and installed over `mm6_pfem.glb`. Its `README.md`, `BRIEF.md`, `NOTES.md`, `lead_briefs/` and `scripts/`
are the template. `review/` and `work/` are not in git. Research behind the route:
`mm6_pfem_astra/research/AGENT_BLENDER_HUMANOID_PIPELINES.md` (tools, MPFB2, weight transfer, Blender 5.x pitfalls).

Ready-made session prompts for every other MM6–MM8 humanoid, with a shared lead guide and an in-game capture script:
[astra_prompts/](astra_prompts/README.md).

## When to use it

- When the Meshy body would be wrong in ways that are hard to repair: faces, hands, layered garments such as a bell
  skirt, a bodice or puffed sleeves, hair, braids. You need clean topology and deformation more than raw detail.
- When you have time for several lead review rounds. The worker is slow but steady.

## Roles and commands

- **Worker:** Astra, `codex exec -m gpt-6.3-astra -c model_reasoning_effort=xhigh`. Keep one Codex session for the
  whole model and resume it each round, so it keeps its own scripts and decisions in context:

  ```sh
  level_generation/creatures/claude_shared/codex_slot.sh codex exec -m gpt-6.3-astra -c model_reasoning_effort=xhigh \
      -c approval_policy=never -s danger-full-access -o <project>/astra_last_message_s1.md "<prompt>" > <log> 2>&1
  level_generation/creatures/claude_shared/codex_slot.sh codex exec resume <session id> "Read <brief>.md and do it." \
      -m gpt-6.3-astra -c model_reasoning_effort=xhigh -c approval_policy=never -c sandbox_mode=danger-full-access \
      -o <project>/astra_last_message_<round>.md > <log> 2>&1
  ```

  Run it in the background with `nohup`. The `-o` file stays empty until the run ends, so wait until it is non-empty.
- **Lead:** Claude writes each round's brief as a file and passes only its path in the prompt. Then it reviews the
  renders the round produced, at full size, next to the HD masters.

## Steps

1. **HD masters** (`references_hd/`, the usual [HD master references](CLAUDE_HD_MASTER_REFERENCES.md)). Codex image
   generation works from the native bitmaps. Ask for an A-pose for the modelling views, plus four 1254² head views
   (front, three-quarter, left, right) and a hero shot in the native pose. These are both the modelling target and the
   Meshy inputs. Gate them yourself: the same person in every view, left and right correct, five fingers.
2. **`BRIEF.md`**: the engine contract and four stages. Each stage ends with `review/STAGE<n>_REPORT.md`, and the worker
   stops there.
   1. **Model.** Built from scripts in an A-pose, facing −Y, in metres, with a triangle budget. Gate: per-view silhouette
      IoU ≥ 0.90, landmarks ≤ 3 %.
   2. **Rig and clips.** Named donors in this order: MM9 or LoMM ([donor index](claude_shared/anim_library/donors/DONORS.md)),
      the bought RPG set, Mixamo, hand-made ([rule](ANIM_LIBRARY.md)). Run the arm and hand gate on every clip.
   3. **UVs and Meshy.** UVs with `claude_shared/uv_atlas.py` (PartUV charts, seam pass, sparrow packing; [texture quality pass, section 0](claude_shared/TEXTURE_QUALITY_PASS.md)),
      no fallback line in its report, frozen. Then Meshy-7 retexture at 4K with
      `enable_original_uv`, run through `tools/run_creature_meshy.sh`. Then the texture quality pass, tier ramps and a
      separate 1K head set.
   4. **Runtime GLB.** LODs from `lod_repair_claude`, KHR variants, floor audit, a review viewer. **No install.**
3. **Lead review after every stage.** Write `lead_briefs/LEAD_REVIEW_<stage>.md` as a numbered list: the fault, the view
   it shows in, the fix, and the gate that must now pass. Then resume the session with it.
4. **Install (lead).** Run the gait gate and fix the clip if it fails. Install with `tools/install_model.py`, rebind
   `actors.yml` (new skeleton names, scale, clips, strides, impact). Do an in-game check with the three tiers side by
   side, plus forced `debug.model_lod=2/3` (`mm6_pfem_astra/scripts/ingame.py`).

## Gates the lead had to add (passing numbers did not mean a good model)

Stage 1 passed its IoU and landmark gates, yet had a flat face, slot eyes, mitten hands and a helmet of hair. What
fixed it:
- **Head:** head-only IoU ≥ 0.93 on the four head views, at least 30 landmarks per view, and feature-line overlays
  (brows, lids, lips) drawn on the HD master.
- **Hands:** a finger-separation test, with each of the ten tips in its own component after cutting the base rings.
  Close-ups must show whole digits.
- **Hair:** one smooth closed shell with rounded lock ridges, a continuous band and a separate braid. Gate: 0 open
  edges, adjacent-face dihedral ≤ 35° inside the hair, about 1,600–2,200 triangles. Strand-by-strand attempts gave
  crumpled foil and then shards.
- **Cloth in death:** Death and Dead must lay the skirt down. Gate: no lining or cut-leg pixels in nine eye-level
  views at 3, 4 and 5 m.
- **Contacts:** every clip sampled at half frames (624 poses here), with zero hand, leg or garment penetrations.
  Not at joints: on the MM6 fighter this gate pushed both arms, built as separate closed shells, out of the shoulders, and the raised axe arm
  hung in the air beside the body (the user found it in the game). Arm and torso are one welded surface, or the arm root sits deep inside the
  body. Check raised arms textured, from the front, with the background showing: no landscape between arm, chest and shoulder plate.

## Lessons

- **Interrupt before a freeze.** When a round goes wrong ahead of a step that is hard to undo (the UV freeze, a Meshy
  submit), stop your own Codex process (SIGINT on its checked PID; the blend file survived) and resume with a new brief.
- **The user's eye wins.** Temple curls that passed every gate still had to go. Ask for a clay close-up of the head and
  hair before UVs, so removing parts stays cheap.
- **Meshy paint needs a review round.** Typical faults: a painted frown (furrows, heavy brows), an orange seam where the
  1K head set meets the 2K body set, hair darker than the master, hem bands with ragged edges, flat dark shoes. Fix them
  in the paint step rather than with a new draw.
- **Trust the house stride measurement, not the worker's.** Astra reported a 1.41 m run stride where `stride_audit`
  measured 1.23 m. Run `claude_shared/postprocess/gait_gate.py --candidate` before installing; it caught the fault.
- **Meshy HTTP 402** ("free plan") means the plan lapsed. Keep the uploads frozen, ask the user, and do a local
  projection paint only as a review stopgap.
- **Review viewers need HTTP.** They load three.js and GLBs, so open them from a server on the repository root, not
  `file://`.

### Added by the guard (`mm6_gua_astra/`, Guard A/B/C, 2026-12-18)

- **Judge brightness in the game.** The guard passed every lit Blender render and came out a third to a half darker than the
  old model in New Sorpigal. Shoot the old model first (`scripts/lead_ingame.py before`), then give the worker mean luma
  targets per tier at the same camera and let it reinstall that one model to measure (`scripts/game_mail.py`).
- **Measure skin and hair there too, not only cloth.** The male peasant's tunic landed within 10 % of its target, while his face
  came out a sixth darker than the old one and his copper hair lost its colour. Give Astra a luma and a saturation target for each.
- **Look at the turned head from where it looks.** `claude_shared/look_check.py <glb>` renders twelve engine head turns as the party
  sees them. Face, jaw, ears and hair need 100 % head weight; the male peasant's jaw followed the neck and sheared in the game
  although every collision gate passed.
- **Fine patterns (mail, weave) do not survive the far LODs.** They turn into speckles. LOD2/LOD3 take the area-averaged
  colour, normal and ORM, with the LOD0 mean kept within about 3 %.
- **Look at a held weapon from the front.** A blade edge-on to the viewer makes a halberd a spear. Roll it about its own shaft
  on the weapon joint, and re-run the contact, grip and blow-direction checks.
- **An existing binding is a contract.** Keeping node, joint and clip names, durations and scale made the install a drop-in.
- **Update the model's regression case with the install** (`HeadlessOutdoorDiagnostics.cpp`): the pfem case kept the old
  clip list and failed afterwards.
- **Save the worker's PID from inside the launch** (`bash -c 'echo $$ > pid; exec ...'`) and wait with `tail --pid`.

### Added by the cleric (`mm6_cle_astra/`, Cleric A/B/C, 2026-12-18)

- **Gate the range of motion, not only contact.** Grip, stretch and intersection gates all passed while the casting wrist folded
  73° sideways and the staff wrist 74°; the user saw it at once. Run `mm6_cle_astra/scripts/lead_wrist_gate.py` on every clip:
  sideways −18…+25° (staff hand −20…+32°), forwards/backwards ≤ 55°, cuff ≤ 4° off the forearm, a loaded elbow never under 12°.
- **The twist joint only rolls.** If it takes a share of the wrist's bend, a cuff or bracer tilts and the arm bends twice.
- **The hand follows the forearm.** Never blend the hand's direction on its own clock against the elbow's path. Level a staff
  with the whole arm, and tilt it less if the wrist cannot follow.
- **Gold needs metallic 0 in the engine.** Metallic texels find nothing to reflect and turn dark brown: paint the gold into the base colour.
- **Cap the far levels: about 2,000 triangles at LOD2 and 1,000 at LOD3.** One ratio for the whole body wastes them on the dense
  head; give the head its own, lower share (10 % and 5 %) and reserve the fist round a held staff (`mm6_cle_astra/scripts/far6.py`).
  Compare posed renders at the switch size (`far6_poses.py`, `far6_score.py`): the standing-pose score hides cloth and leg faults.
- **A suite run during installs proves nothing.** Other sessions swap models mid-run; compare the model files before and after.

### Added by the mage (`mm6_pmn2_astra/`, PeasantM2 A/B/C, 2026-12-18)

- **Do not gate cloth on the sprite's dark and light percentiles.** They contain the sprite's own shading, so the paint gets
  soot-like clouds. Gate the mean, hue and saturation, and limit folds to 0.70–1.20 of the region's median.
- **Then gate the grain too.** Clean folds without it look like plastic in the game. Measure the old model's fine grain in the
  close shot (pixel minus the mean of its four neighbours, as % of the mean); `mm6_pmn2_astra/review/inputs/luma_after.py`
  has the crops. The old mage had 6–8 % on wool and 15 % on suede, the first Astra paint 1–3 %.
- **One gain per tier is not enough when regions sit at different angles to the light.** The mantle lies flat under the sky and the
  trousers stand in shade: matched in neutral light, the blue mantle came out 1.4× too light and the trousers right. Measure
  each dyed region per tier in the game.
- **Retarget real clips; do not let the worker compose them from poses.** The first scripted walk, attack and death passed every
  contact, floor and timing gate, and the user called them "ultra weak". Retargeted MM9 clips were "much better": Lich King AttackMelee
  (staff strike) and ResurrectSpell with Evil Sorcerer AttackRanged (cast), `dookmilitia` Death and Hit2, guard Walking and Running.
  Tools in `mm6_pmn2_astra/review/inputs/`: `mm9_donor_scan.py` (strength of every MM9 clip), `mm9_donor_strips.py` (pictures),
  `motion_strength.py` (old model against new). Gate strength: shoulder twist, chest travel and weapon speed at least the old model's.
- **Check the level counts against the house targets before the first install.** Locked neck seams and extra weights left 7,072 / 3,836 /
  2,516; 4,500 / 1,900 / 1,000 with separate shares for head, hands and belt looks the same at the switch sizes. LOD0 went from 11,988 to
  9,000 with no visible loss; at 8,000 the beard and pouches turned angular.
- **Look at armholes and elbows with your own close-ups** in the raised-arm poses; the contact gates pass with a leather web
  under the arm or a crumpled elbow.

### Added by the fighter (`mm6_figc_astra/`, FighterChain A/B/C, 2026-12-18)

- **A tight distance limit can ruin a rigid part.** To keep 15 mm at the neck and 25 mm underneath, the worker bent the steel shoulder
  plates by 36 mm and shrank them by a third. Plates are rigid: one control, weight 1, bend ≤ 1 mm, size as accepted
  (`mm6_figc_astra/review/shoulder_fault/plate.py`). Let them sink into the mail unseen, and test for see-through gaps instead of distance.
- **Give steel a spread as well as a mean.** With only a mean luma the paint came out as flat plastic, then as smoky clouds. Ask for the same
  pattern size and contrast as a part that already looks right, and a standard deviation in the game of about 10-15.
- **Ask for whole-body movement in stage 2 from the start:** trunk turn, lean, hip drop and knees folding in death. The first attack moved only the arm.
- **Actions come from captured clips, MM9 first.** Without a named donor Astra types a few arm poses and smooths between them. It passes every contact
  gate and looks lifeless. MM9 has the pairings: clan soldier (one-handed weapon and tall shield), guard (polearm), dwarf, highwayman, skeleton warrior.
  This includes the walk, run and fidget: the fighter's typed walk turned the shoulders 4° (clan soldier 23°). Compare with
  `mm6_figc_astra/review/motion_fault/gait_cmp.py`, and look at the swing's speed curve for a dip before the blow (`axe_edge.py`).
- **Match the donor's blow to the weapon.** An axe or hammer chops down and ends in front, a sword may cut across. The fighter's first donor (clan soldier, sword) left the
  axe pointing out to his right with its flat to the player. Rank donors with `mm6_figc_astra/review/motion_fault/donor_chop.py` (the MM9 dwarf suits axes and hammers), and check
  path, haft and edge until the recovery (`axe_path.py`), not only at the moment of impact. Compare with the last frames of the native attack.
- **A rigid plate must follow its limb in the same frame and lie on it.** Measure lag and rim distance in every clip
  (`mm6_figc_astra/review/shoulder_fault/plate_sync.py`), and look at the moments after the blow, not only at the raised arm.
- **Try the far-LOD ratios, do not fix them.** 35 / 20 % was never compared; LOD2 at 25 % scored and looked the same. Check that thin dyed parts
  survive: below 20 % LOD3 lost the sash entirely, although the outline and colour gate passed.

### Added by the swordsman (`mm6_nobl_astra/`, Nobleman A/B/C, 2026-12-19)

- **Look for one-frame jumps, not only peak speeds.** Where two donor clips were joined, the whole body moved 33 cm within 1/30 s in the attack and 24 cm in
  the hit. The peak table passed and the strips did not show it. `mm6_nobl_astra/review/inputs/lead_jumps.py <glb> Attack Hit Death` prints hips, chest,
  head, hands and blade tip per 1/60 s: a single step several times faster than its neighbours at the **hips** is a bad join.
- **Judge hair from 35° above as well.** A fringe that looks right from the front stood out over the forehead like a cap. The player looks down on short bodies.
- **Compare cloth panels in Standing, not in the bind pose.** The cloth solve had spread a tapering front panel into a square box.
- **Set face brightness in the game, not in the studio.** A face raised to look right beside its neighbours in the studio came out about 30 % too bright in
  the game's morning light. Gold with a correct studio hue came out pale cream. Give targets as in-game luma and saturation.
- **Have three counts per far level tried at the true switching size** (450 / 180 / 72 px, seven poses, next finer level beside them). From a 12,000-triangle
  body, 3,600 / 1,400 / 1,100 (30 / 12 / 9 %) looked the same as 5,041 / 2,341 / 1,283. Below 1,100 the cape's light cord broke and the tunic showed through
  at the back, so thin trims set the LOD3 floor, not the outline (`mm6_nobl_astra/review/lods_4c/`).
  Cut the face separately: those counts smeared an eye and bent the moustache. 248 / 120 triangles back, on the close-up model's own eye, lip and moustache
  points, gave a cleaner face than the heavier levels had. Final 3,848 / 1,520 / 1,100 (`review/lods_4d/faces.png`).

### Added by the MM7 peasant man (`mm7_m352_astra/`, Human1 Male A/B/C, nine looks, 2026-12-19)

- **Judge the face at 60-80 px, in the game, before accepting the head paint.** At 1000 px he was calm. At 4 m the brow, the socket
  shadow and the lash line melted into one slanting dark bar and all nine looks scowled. Have Astra render every look at
  70 px beside the master at the same height, and compare with the old model's head in the same game shot.
- **Ask for two brow versions, not one corrected number.** "30-35 % less high, inner ends up" overshot to thin, worried brows.
  Two versions between the last two, tried in the game, settled it in one round. The inner end is level with the brow's middle:
  lower scowls, higher worries.
- **Grade the face from the raw paint and keep its detail.** Smoothing the skin turned a good Meshy face into plastic. Gate: at
  least 85 % of the raw map's high-frequency energy on cheek, nose, temple and lower lid.
- **Blend dyed hair over the finished skin colour, with the mask as alpha.** A blend through neutral grey left a pale rim round beards
  and hairlines in every look. Include the tuft under the lip and the moustache's lower edge in the mask.
- **Measure a candidate in the game without installing it:** `mm7_m352_astra/review/inputs/test_candidate.sh <run> [glb]` cooks it
  into a hard-linked copy of `assets_dev` under `output/` and runs all looks, LODs, the fight and the head turns there.
- **The lead can cause faults too.** Narrow hair tips and front shoulder locks, asked for in a review, became spikes and straps.
  Check a correction against the sprite and the masters before sending it.

### Added by the sorcerer (`mm6_sor1_astra/`, Sorcerer A/B/C, 2026-12-19)

- **Paint warm colours 0.12-0.20 more saturated than they should look.** The game's morning light is cool: gold at saturation 0.50
  read as straw, skin at 0.32 as grey. In the game aim at gold 0.62-0.72 (hue 36-42°) and skin 0.40-0.46 (hue 18-23°).
- **Gold with fine lengthwise lines reads as wood.** Broad reflections, a light edge and dark gaps make it metal.
- **Gate the tip of a stiff wing or crest, not only its root.** The shoulder wings passed the root gate and hung backwards in
  the air in the strike. Limit the tip's direction against Standing, in the chest's frame.
- **Gate poses on time too.** A strike that stood still overhead and a death that knelt for 0.6 s passed every contact check.
- **Choose the look limits by eye.** Zero contact allowed only ±15° against the high collar; at ±40° with little downward pitch
  the beard simply settles into it, and he still looks at the party.
- **`gait_gate.py` needs `--candidate <export>` after the install as well.** On the cooked file alone it prints only the targets
  and exits 0: no "measured" lines means nothing was checked.
- **An open coat needs an inner robe.** From the party's eye height within 4 m one looks through the slit and under the back hem
  at bright ground, and it reads as a hole (the user saw it at once). Judge slits at 0.9-1.6 m looking down, against a bright
  floor, and gate them with rays from the eye (`review/STAGE6_REPORT.md`).
- **Look who else attaches the old props** (`grep` in `assets_dev`, layers included) before reusing a file name.

### Added by the Warlock (`mm7_m426_astra/`, Warlock A/B/C, 2026-12-19)

- **Gate the faces of the lower levels.** Mean colour and silhouette gates passed while LOD1, which the game shows from about 5 m, had a snarling mouth. Compare each
  level's face with LOD0 in the same pose and light (450, 300, 180 px), forbid collapses across UV borders in the face, and check every triangle's texture lookup against LOD0.
- **Gate the feet in attack and cast, not only in walks.** The strike stood on tiptoe with both feet for half a second and passed floor and contact checks.
  `review/inputs/lead_feet_probe.py <glb>` prints sole angles and "both heels up" per clip.
- **Measure head height and neck against master and sprite before the rig** (crown to chin, chin to collar, as shares of the body). A head 7 % too small made her hulking; scaling it about the
  crown after the UV freeze still worked, UVs and weights kept.
- **Let rendered pictures choose the far collapses.** `scripts/sequence6.py`, `select6.py` and `screen6.cpp` render the textured figure in ten poses and six views and drop every collapse that changes
  the picture beyond the gate. Result 2,500 / 1,014; a robed, cloaked body with a visible lining could not go to 1,900 / 800. This is not the shared `decimate_tex.py` (LOD0 only, see `LOD_PLAYBOOK.md`).
- **A reach target makes the worker lengthen the weapon.** Fix the weapon's length in the same gate.
- **The MM9 Lich King fits a wand carrier** for attack and cast, mirrored for a left-handed one. Run and death came from Ebora, the walk
  from a 57 / 43 % blend of Ebora and the Evil Sorcerer.

### Added by the druidess (`mm6_dru1_astra/`, Druidess A/B/C, 2026-12-19)

- **Judge a cloak from the front, in the game, before the UV freeze.** Painted folds on a smooth sheet passed every gate and looked like
  a flat board behind the legs. Model the folds (here seven, 16-20 mm deep at the waist, 36-41 mm at the hem), a rolled front edge and
  the lining's own folds.
- **A thin strip between two cloth layers gives dark dots.** The narrow return behind the rolled edge had grazing normals and took
  foreign colour from the mips: single black pixels in a row, in the game only at some distances. Give the roll and the return one flat dye patch, a flat
  normal map and smooth vertex normals. Padding a chart may only write texels outside it: the first repair also changed texels inside,
  which gave the edge a saw-tooth pattern.
- **A pixel test for dots does not see a pattern.** The repair passed 180 views and left saw-tooth shading along the edge. Also gate
  evenness along the edge, and let the older version fail or pass the same test to prove that it measures something.
- **Look at each repair enlarged beside the version before it,** not only at the place that was sent back.
- **The MM9 Evil Sorcerer fits an unarmed caster** for attack and cast (chosen from six auditions).
- **Before the install, stand the model beside pfem in the game** (`lead_ingame.py --ids <a>,595,<b>`), from the front at about 2 m. The
  user rejected a version that had passed every gate: crooked elbows, weak chin and mouth, flat chest. It had been compared only with
  the old model and the sprite.
- **A modelled face that still looks like a doll after two rounds: transplant pfem's whole face** (mesh, paint, normals), then
  make it another person with small, broad changes (length, jaw, brows, eye colour, expression). Ratio gates on mouth and cheek width
  made the face worse; if ratios are measured, use the pupil distance as the unit.
- **Long front hair can hide the bust.** Shorter locks and scale rows that follow the form showed it from the front.
- **After a transplant or a shortened lock, look for straight seams** in hair, throat and forehead at 5x in the game.
- **Check LOD2 and LOD3 faces after every change to the head paint,** beside the version before. The seam repair washed out the far
  eyes although its step gates passed; LOD2 starts at 200 px body height, which is how the party first sees a creature.

### Added by the MM7 elven woman with staff (`mm7_m322_astra/`, 2026-12-19)

- **Keep skin detail when matching the head and body.** A nearly uniform base and 0.045 normal strength
  hid the seams but made the elf look like clay. Compare the raw maps against the model at 1 m.
  Keep local colour and relief where they align, fading them out at displaced edges such as straps.
  Check both light directions. The mean jaw-to-neck difference stayed near one level out of 255
  after restoring cheek colour, collarbones, skin detail and local highlights.
- **Check an uneven face without lighting.** Compare a straight-on flat colour render with its reflection
  and measure the paired landmarks on the mesh. Here the eye positions matched, but one brow was darker
  by 23 levels out of 255. Filtering the difference between the two sides let us correct the broad shadow
  while keeping each side's own skin detail. Check both profiles with the head tilted up as well. This
  revealed a pointed fold under the hair that was hidden in the neutral pose.
- **Preview a replacement with an extra mount.** For a model keeping its game path and skins, put the candidate in
  `<scratch>/source/worlds/mm7/models/mm7_m322.glb`. Cook only that path with `tools/heavy.sh 8 python3 tools/cook_models.py`
  and `--profile desktop --source <scratch>/source --output <scratch>/cooked --only worlds/mm7/models/mm7_m322.glb`.
  Add `--extra-mount <scratch>/cooked` to an isolated run. The game uses the installed bindings with the candidate's
  model and textures. This let us match the nine hair colours before installing anything.
- **Bring back the archived sprites for comparison shots.** With `debug.actor_models=false`, MM7 peasants appeared
  as red markers outdoors and were invisible indoors. Adding
  `--extra-mount assets_legacy/sprites_mm7_monsters_20261021/assets_dev` to the sprite run restored the original
  graphics at both MM6 test locations without changing the live asset tree.

### Added by the MM7 elven man (`mm7_m332_astra/`, 2026-12-19)

- Check the elbow from behind in Standing and measure the centres of consecutive skin loops against the animated
  pivot. A sideways kink survived the collision tests. Centring the loops and spreading the bend across them
  cut the worst arm edge stretch from 5.31× to 2.62× during the fall.
- For a long ponytail keep the scalp and tie rigid on the head. Check the loose length against the upper back
  during additive head turns, then against the floor through the landing. The last frame alone misses the
  moment the hair first meets the floor.
- **Check relief on skin patches.** Leather grain raised the average on the body atlas while the shoulder's
  normal map was flat. Sampling by surface and position caught it. Check the game material flags too. A zero
  `openyamm_specular` disabled every highlight on this elf. With `openyamm_specular_mask=true` and strength 1,
  red controls local strength and green controls roughness. Leave the cloth matte. See `review/STAGE5_REPORT.md`.

### Added by the MM7 peasant woman in a laced dress (`mm7_m342_astra/`, 2026-12-19)

- **Long loose hair in head turns.** All gates passed while the hair beside the face stretched like a rubber band in
  the `look_check.py` sheet. The cause was a blend between `Head` and the spine chains at cheek height, where it can be
  seen. Weight the hair beside and behind the face 100 % to the head down to below the jaw and the ear lobes, so the
  hand-off to the chains happens behind the neck. Gate it by measuring, at every look sample, the edge stretch and
  shear of hair triangles in front of the shoulders' front plane (this model: 1.000×, under 0.001°, limits 45 / 20).
- **Read the clay head from 35° above.** The crown can be a smooth bald dome while the side and back waves look right.
  The front-on gates and look sheets do not show it.
- **Meshy may answer HTTP 403 `moderation_unavailable`** before it creates a task. No credits are taken, and the same
  request sent again went through.

### Added by the MM7 peasant woman with veil (`mm7_m372_astra/`, 2026-12-19)

- **Hanging (trumpet) sleeves: gate the outline against the old model, not only the lining.** Lining-only gates failed
  three times. A front-only limit turned the mouths backwards, so the lining showed from behind as dishes. A 25 % limit from all
  four sides then folded each bell flat into a stump ending at the wrist; the user saw the hand "bent the wrong way" from the
  side, though the wrist bones were straight. A free rebuild gave a puffed sleeve and a bell like a fin. What worked:
  - arm-and-sleeve outline IoU ≥ 0.80 against the old model in four views (it was made from the sprite);
  - the bell point hangs 350-450 mm below and 0-80 mm behind the wrist;
  - lining at most 30 % from the front and back and 45 % from the sides (the sprite shows it as a strip along the edge);
  - no rim or lining over the wrist skin within 40 mm, in eight views;
  - a bell stretch limit relative to the accepted version, since the bell-only p90 is high even when it looks fine.

  Check the side view in the game, at the player's eye height, before every install.
- **A weak donor Hit: retarget the installed model's own Hit** when it was fitted to the sprite. Convert it through world
  space and gate the peak angles (upper arms, chest and head back) and the hand speed against the installed clip.
- **In-game skin came out 15-20 % darker than the offline prediction** (cheek 102-112 against a predicted 133). Test the
  export in the game from a hard-linked copy of `assets_dev` before the install (`review/inputs/test_candidate.sh`,
  `place_copy.py`: temp file and rename, so nothing is written through to `assets_dev`), then lift by the measured
  ratio. One paint-only round fixed it.
- **A face reads older at 60-80 px** from dark under-eye hollows, heavy brow ends and a tan skin, although it looks fine at
  1 m. Compare the master, the old model and the new face at 60 and 80 px (`s3/small_faces.png`) before stage 4.

## Cost (pfem)

Nine Astra rounds, about 18.4 M tokens and about 5.5 h of Astra wall time. The worst rounds were 2–3.4 M tokens each:
Meshy processing, the stage 4 LODs and viewer, and the run fix. Meshy used 20 credits for one body and one head draw.
Result: 11,476 triangles, 103 bones, LOD 5,738 / 2,868 / 1,434, 2K body and 1K head texture sets, eight clips, three
tiers.

### Added by the MM7 guard (`mm7_m406_astra/`, 2026-12-19)

- **Meshy paints a cellular "lizard skin" on plate steel and glove leather.** Removing it with only a fine-scale ceiling
  overshot: the plates came out as one even light grey, plastic beside the helmet in the game. In one brief, give both
  a fine-scale ceiling (pixel minus 4-neighbour mean ≤ 1.5× the helmet dome) and a mid-scale spread (sd 8-16 % of the
  mean at a 2-6 cm blur), plus game targets (greave Y 95-115, sd 10-18). Use a part that already reads as metal as the
  material reference.
- **Brass that is right in the studio is flat yellow plastic in the game.** The knee cops passed hue and saturation and
  read Y 145-160 in the morning light. Lowering the base colour value by 28 % with a dark rim hollow and broad
  highlights brought them to Y 108-128 with sd ≥ 15. Give brass a luma ceiling and a spread, not only a hue.
- **Meshy cut a cloth hem into a regular sawtooth.** Gate the hem: the step between neighbouring hem vertices is at
  most 6 mm away from the flute curve. Move only hem vertices so the topology and the frozen UVs stay.
- **Fixed luma boxes stop fitting when the stance changes.** A new idle moved the sword and hands into the old boxes.
  Have the worker measure interior boxes per surface in the same screenshot as well, and judge from those.
- **In-game checks right after an install can race another session's cook.** "model image was not found …oytex"
  came from another session installing two MM7 models at the same minute. The file came back seconds later and
  a rerun was clean. Rerun before you suspect the model.
- **Check the eyes of a hand-painted face in the game at 3×, not only on the studio portrait.** Meshy's eyes missed
  the openings, so Astra painted its own: a flat near-white almond filling the opening, a small iris at one end and
  mirror-gloss roughness. The studio portrait passed; in the game the user saw pale bands and a sideways stare.
  Brief eye repaints with a centred iris (42-50 % of the opening, ±6 % from the middle, top under the lid), a shaded
  off-white sclera (≤ 1.45× the lid skin), lash lines and skin roughness (`mm7_m406_astra/lead_briefs/LEAD_REVIEW_S5.md`).
- **Gate the shoulder skin, not only the plates.** The guard passed every rigid-plate and arm gate with 82 % single-
  influence vertices: the shoulder cap jumped from clavicle 1.0 to an arm helper 1.0, clavicle weight reached 0.6 of
  the upper arm (donor: 0 past 0.3) and two counter-turning helper rings carried skin. The cross-body follow-through
  ballooned the deltoid into a slab with a crease (×105 triangles); the user saw it in the game. Before install, run
  `mm7_m406_astra/review/inputs/stretch_spots.py` on both shoulders in every clip (no triangle within 25 cm > 3×,
  a handful > 2×) and require 2-4 influences and steps ≤ 0.25 in the shoulder blend zone.
