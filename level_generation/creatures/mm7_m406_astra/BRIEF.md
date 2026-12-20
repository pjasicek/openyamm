# Astra brief: the MM7 town guard and swordsman (m406), built in Blender

You are **Astra**, the 3D artist and technical artist of this project. You build a game-ready, rigged, animated and textured 3D model of MM7's
swordsman (`Swordsman A/B/C`: Swordsman, Guard, Adventurer, monsters 403-405) for OpenYAMM, a Might and Magic 6-8 engine that draws skinned glTF actors.
The lead (Claude) reviews your work between stages. He is **the guard of MM7**: 67 placed by hand in Harmondale, Fort Riverstride, Lord Markham's Manor
and more; the player meets him in every town. He replaces a Meshy-modelled guard that is in the game now: blocky, grey-skinned arms that look odd between
the plate and the cloth, a flat tabard with no mail under it, plastic legs. In the game he stands beside your MM7 peasants, the Warlock and the MM6 guard.

Your folder: `level_generation/creatures/mm7_m406_astra/` (call it `<P>`). Write only inside it.

## Read first

1. `AGENTS.md`: **heavy jobs through `tools/heavy.sh`**, never kill a process you did not start, every helper you start (Chrome, server, Blender) ends on every exit
   path, no commits, no edits outside `<P>`. Other Astra sessions may be working in other `*_astra/` folders: read there, never write.
2. **Template projects** (`BRIEF.md`, `NOTES.md`, `lead_briefs/`, `scripts/`, `review/STAGE*_REPORT.md`): **`mm6_gua_astra/`** (the closest: armour, mail, helmet, held
   weapon and grip, far LODs of mail, MM9 skeleton with joints moved to the body), **`mm6_nobl_astra/`** (one-handed sword, MM9 clips retargeted through world space, joins
   without jumps, far-LOD counts tried at the switch size, separate face cut), `mm6_figc_astra/` (rigid plates that follow their limb, arms welded to the torso, swing
   speed curve), `mm7_m352_astra/` (MM7 man's bearded face at game distance, `review/inputs/test_candidate.sh` to measure a candidate in the game without installing),
   `mm6_sor1_astra/` and `mm7_m426_astra/` (warm colours in the game's light, feet in attacks, far-level faces). Copy scripts into `<P>/scripts/` and adapt them.
   Their lead reviews list the faults found there: **each one counts as a gate here from the start.** "Gates carried over" and "How to work" of `mm6_gua_astra/BRIEF.md` apply.
3. `level_generation/creatures/CLAUDE_ASTRA_BLENDER_ROUTE.md` (all "Added by" sections), `CLAUDE_HUMANOID_NPC_PLAYBOOK.md` (gates G1-G7, arm and hand gate),
   `CLAUDE_CREATURE_TEXTURES.md`, `claude_shared/TEXTURE_QUALITY_PASS.md` section 0.
4. His history, for solved problems only, **no mesh from there**: `mm7_m406_rework_codex/README.md` (crossguard hit the knee, trousers through the hem, empty hand raised after
   death, gait and head-bob fixes), `mm7_m406_claude/README.md` (tier palettes, region mask, the tabard's coloured half).

## Inputs

- **HD masters (design authority), `<P>/references_hd/`**, alpha = silhouette. Body A-pose `00_three_quarter`, `01_front`, `02_back`, `03_left` (camera on HIS left, he faces
  image-left), `04_right`; head 1254² `06_head_front`, `07_head_three_quarter`, `08_head_left` (the right profile mirrored), `09_head_back`, `10_head_right`. `longsword_concept.png`
  is only for reference. The masters carry the sprite's blood: see "Skin" and "Tabard" below for what stays.
- **Original sprites (identity authority):** `level_generation/creatures/mm7_m406/native/` (`m406sa0-4` standing front ... back, `m406wa-wh` walk, `m406aa-af` attack,
  `m406n*` hit, `m406fa-ff` fidget, `m406da-dd` death, `m406xa` dead). Sheets: `<P>/review/inputs/sprites_0..3.png`, the standing views 4x in `stand_x4.png`.
  Tiers: palettes 70 / 74 / 409 (`mm7_m406/variants.json`, `mm7_m406_claude/textures/m406_ramps.json`): the tabard's dyed half is **green, blue and red**; everything else stays.
- **Installed body** `assets_source/worlds/mm7/models/mm7_m406.glb` (read only; copy in `<P>/work/before_install/`): grip and `Sword` joint frame, height, timing.
  **The game today:** `<P>/review/ingame/before/`, `before_fight/`, `lineup_before/` (beside the MM7 peasant man).
- **Sword, unchanged:** `assets_source/worlds/mm7/models/mm7_m406_sword.glb` (454 triangles, node `Sword`, LODs). Rise of Baa's swordsman attaches the same file, so **do not
  change or replace it**; your `Sword` joint must put it in the right hand exactly as the installed joint does (same frame relative to the closed fist and the grip).
- **MM9 donors, read only:** `assets_source/worlds/mm9/models/mm9_<name>.glb`. Strips in `<P>/review/mm9_donors/` (`attacks_front.png`, `deaths_side.png`, `fidgets_front.png`,
  frames in `f/`), numbers in `<P>/review/inputs/motion_installed_and_donors.txt` (`motion_strength.py <clips> <glb>...`).

## The character

A broad, muscular, upright man of about 35-40, a professional soldier, calm and alert. He is **the tallest human of MM7**: to the helmet dome about 10 % taller than the MM7
peasant man (`lineup_before/02-near.png`). Keep the installed model's in-game height: measure its Standing height to the helmet dome and to the spike tip, keep both within 2 % at
scale 119, report them.

- **Helmet:** steel spangenhelm with a tall slim spike, raised brass-riveted rim band and cross strips, rivets as small domes; bright worn steel. Clean metal geometry, real rim thickness.
- **Mail coif:** from under the helmet rim round the face opening, over cheeks, throat and neck, falling onto the shoulders in a short round cape with a **leather-bound lower edge**
  (head views 06-10). Mail is texture and normal detail on a smooth shell with a little thickness at its rims; the coif must read as riveted rings, not leather or knit.
- **Face:** open from brows to chin: calm, level, stern but not angry; dark brown short full beard and moustache close to the jaw (masters 06-10), level brows without furrows,
  round irises partly under the lid, real lids, nose with form, mouth calm. It is what the player reads at 3-6 m: judge it at 70 px beside `mm7_m352_astra`'s man as well as at 1000 px.
- **Mail shirt:** a **sleeveless** riveted mail shirt under the tabard, shown at the open sides of the tabard, round the armholes and at the neck under the coif. It ends at the
  armhole with a narrow leather binding that lies **on** the shoulder: the bare arm grows out of the torso under it, no shelf, no gap, no ring of a separate tube.
- **Arms (bare to the elbow):** big round deltoids, biceps and triceps with real form, clean armpits; one welded skin surface from torso to wrist cuff (the MM6 fighter's arms
  came loose as separate shells). Skin clean: no blood, scratches or dirt on the skin.
- **Vambraces and gauntlets:** steel vambraces from below the elbow to the wrist with brown leather straps and buckles (masters), a flared cuff; **articulated steel gauntlets** with
  five separate fingers, plates per phalanx on a dark leather glove, knuckle plates, thumb plate. Plates are rigid per bone. The right fist closes round the sword grip in every clip:
  fingers touching each other, thumb over the index, no air, no finger in the grip. The left hand: relaxed, curled.
- **Tabard:** sleeveless, to mid-thigh, **split down the middle: dyed half on his right, off-white half on his left**, three white chevrons across the dyed half of the chest (front
  and back, masters 01 and 02), front and back panels open at the sides below the belt, real cloth thickness at all hems, a slightly worn hem. Gathered under the belt with uneven
  diagonal folds that fade out; below the belt the panels hang and follow the thighs. Not a board, not a tube: it must have folds you see at 4 m. A few small old brownish-red
  stains on the white half only (fewer and fainter than the masters).
- **Belt:** dark brown leather, rectangular iron buckle, on the tabard with thickness.
- **Legs, full plate:** cuisses, **gold knee cops** (poleyns, round, with a side wing), greaves, sabatons with lames; brown straps behind; a dark gap under each plate edge. Every plate
  rigid on its bone with real rims; between plates the mail or the leather of the leg shows dark. Feet point nearly forward (12° at most), soles flat.
- **Sword:** see Inputs; unchanged.

**Tiers** (variants `m406_a`, `m406_b`, `m406_c` as installed; check which palette each uses in the installed GLB and the variants file): only the tabard's dyed half and its chevron
ground change (green / blue / red). Skin, beard, mail, steel, gold, leather and the white half stay the same.

## Engine contract

- `export/mm7_m406_astra.glb`: one skinned body mesh node named **`M406`** plus head material set, metres, facing -Y in Blender, feet on z = 0, rest = bind, 30 fps from t = 0,
  three LODs plus shadow LODs (`M406_LOD1..3`, `M406_Shadow`, ... as installed).
- **Skeleton: the MM9 town militiaman's** (`mm9_dookmilitia.glb`: `Bip01 *` names, hierarchy and rest rotations; move the joints to your body, as your guard did with MM9's GUARD).
  His clips then play unchanged; convert other donors through world space. Keep the `Bip01 Spine`, `Bip01 Neck`, `Bip01 Head` names (the binding uses them), his finger chains and
  his `Skirt_*` chains for the tabard panels (more joints per chain if the hem needs them). Replace `Ybasesword` by **`Sword`** under `Bip01 R Hand` in the installed frame; drop
  `Ybasedagger`. Deform-only bones in the export plus `Sword`. At most **110 joints**, at most 4 influences.
- Clips, exact names: `Standing`, `Walking`, `Jog`, `Running`, `Sprint` (loops, in place), `Attack`, `Hit`, `Death`, `Dead`, `Fidget`. One-shots start from and return to
  Standing frame 0. Durations may follow the donors; report them. Keep the Attack's blow at **0.75 s ± 0.05** (binding impact), or report the time you need.
- Variants through `KHR_materials_variants` on every primitive, one shared texture set plus region mask and ramps from the native palettes, separate 1K head set (face, beard, coif,
  helmet).
- LOD0 at most 12,000 triangles (a ceiling: helmet, gauntlets, plates and face need it, smooth plate does not). Far levels planned from LOD0 in stage 4 (below).
- **No install** unless a lead review allows it by name: never write to `assets_dev/` or `assets_source/`, never edit `actors.yml` or engine code. List the binding values that must
  change (strides, impact, look limits).

## Stages (stop after each with `review/STAGE<n>_REPORT.md`; the lead reviews before you go on)

**1. Model** (no rig, no textures), A-pose as 01. Body IoU 0.90 or better per view against 01-04, head 0.93 on 06/07/08/10; 30 landmarks per head view within 2.5 % of head
height; feature-line overlays; finger separation and ratios; closed shells; dihedral 35° at most on skin and smooth cloth; triangles by part; non-manifold, zero-area and hidden-face
counts. **Arm and torso are one welded surface; the mail and tabard armholes lie on it.** Trials on a temporary armature, with pictures (clay and a quick flat colour pass so the
parts read):
- sword arm raised overhead as in `m406aa`, and swung down across the body to his left hip as in `m406ae`; left arm thrown out sideways at shoulder height as in `m406ac`: whole armpit, round
  deltoid, mail armhole riding on the shoulder without spikes or gap, tabard shoulder strap unbroken, no background between arm, chest and armhole;
- the right fist closed round the installed sword's grip (measure its diameter), sword placed by the `Sword` joint as installed, from the front and from above;
- a deep stride as in the attack's step: cuisses, knee cops and tabard panels without gaps, the panel over the forward thigh;
- the head turned 60° and tilted 35°: coif and beard follow the head, no tear at the coif's lower edge.
Head: calm, the same man as 06-10 and `m406sa0`; look at it in perspective from 1 m and at 70 px beside `mm7_m352_astra`'s head before you report. Clay renders front, back, both
sides, three-quarter; close-ups of head (front, three-quarter, profile, back, and from 35° above), both gauntlets open and closed, an armhole from front and back, a knee; a line-up beside
`mm6_gua_astra`, `mm7_m352_astra` and the installed m406 at the same scale as in the game (height checked); an overlay of each master at 50 % over the matching render.

**2. Rig and clips.** **Every action comes from the MM9 clips below; typed poses are forbidden.** Transfer pelvis travel and turn, whole spine, clavicles, neck and legs with foot
locking, then fit sword, hands and cloth. At least 85 % of the donor's trunk travel and shoulder twist must survive, scaled by leg length; low-pass jitter, not energy.

| Clip | First donor | Second, or mixed in | What must come across (sprite) |
|---|---|---|---|
| `Standing` ~1.7-2 s | **`dookmilitia` Standing**: sword in the right hand held across the body, blade rising to his left | | `m406sa0-4`: upright, broad, feet about hip width, blade across the front and readable from the front, not through the left arm or the tabard |
| `Attack`, blow at 0.75 s | **`dookmilitia` AttackMelee**: sword up over the right shoulder, left arm thrown out, chop down in front (audition `AttackMelee3` too and say why you chose) | **a forward step and lunge** in the lower body and trunk: the installed Attack moves the chest 69 cm forward; `trellborg` AttackMelee2 for trunk energy if needed | `m406aa-af`: sword high behind the head, left arm out wide, diagonal chop from his right shoulder down across to his left, follow-through low, return |
| `Hit` ~0.75-0.9 s | **`dookmilitia` Hit2** (first part) | `dookmilitia` Hit | `m406na-nc`: head back, arms thrown out, sword stays in the hand; jolt within 0.12 s |
| `Death` ~1.1 s | **`dookmilitia` Death2**: falls straight back, sword up, lies flat | `clansoldier` Death2 | `m406da-dd`: on his back, arms spread, sword still in the right hand |
| `Dead` 1.0 s | last pose of Death, held | | a heavy armoured body on the floor, nothing below it, no view into the empty tabard |
| `Walking` ~1.0 s | **`dookmilitia` Walking** (sword carried) | trunk turn and arm swing of `clansoldier` Walking (23°) | `m406wa-wh`: purposeful, sword carried in the right hand, left arm swinging |
| `Jog`, `Running`, `Sprint` | **`dookmilitia` Running** (sword in hand) at three speeds | `clansoldier` Running | lean, push-off, drive; sword carried, never through the legs |
| `Fidget` ~2-2.5 s | **`dookmilitia` Taunt** (sword raised, left arm flexed, arms out), slowed and settled | `dookmilitia` Fidget | `m406fa-ff`: raises the sword high and flexes the left arm, then back to stand |

- **Attack strength** (`review/inputs/motion_strength.py`): installed Attack has right hand 12.2 m/s, shoulder twist 65°, chest forward 69 cm. Yours: hand 12 m/s or more, blade tip
  25 m/s or more, shoulder twist 60° or more, chest forward 40 cm or more, hips drop 6 cm or more; no dip in the speed curve before the blow. **Edge:** the blade's edge leads, at most 15°
  off its path from 0.55 to 0.80 s; the tip passes in front of him at the enemy's chest height; the blade never through his own body, tabard, helmet or left arm, and the crossguard
  never strikes the knee (it did once). After the blow it points down to his left as in `m406ae`, then returns in one arc. `mm6_figc_astra/review/motion_fault/axe_path.py`, `axe_edge.py`.
- **Joins:** `mm6_nobl_astra/review/inputs/lead_jumps.py <glb> Attack Hit Death Fidget` shows no step at the hips several times faster than its neighbours.
- **Wrists:** `mm6_cle_astra/scripts/lead_wrist_gate.py` on every clip, up to 35° for 0.1 s around the blow. The twist joint only rolls; vambraces follow the forearm.
- **Plates:** rigid, one bone, bend 1 mm at most; lag and rim distance measured in every clip (`mm6_figc_astra/review/shoulder_fault/plate_sync.py`). Knee cops on the knee in every frame.
- **Tabard:** panels follow the thighs (5 cm off them at most), no leg through a panel at half frames, no bell; in Death and Dead the panels lie down over the legs.
- **Feet:** `mm7_m426_astra/review/inputs/lead_feet_probe.py`: no tiptoe on both feet in Attack and Fidget, soles flat on the floor in Standing, no sliding foot in the gaits.
- **Gates:** arm and hand gate on every clip; grip in every clip; raised arm grows out of the shoulder (joints are exempt from the zero-contact rule); floor ±2 cm;
  `claude_shared/look_check.py` (face, beard, coif and helmet one rigid piece on the head bone; the binding allows 60° yaw / 35° pitch: propose lower limits if the coif creases);
  Death and Dead from nine eye-level views at 3, 4 and 5 m without a view into empty clothes. Strides from planted feet, compared with today's (walk 1.70 m, jog 1.99 m, sprint
  2.92 m at scale 119); `claude_shared/postprocess/gait_gate.py --candidate`.
- Deliver strips of every clip (12 frames, front and side; gaits and Standing also from behind) in rows sprite / donor / installed / yours, an mp4 per clip, the Attack from the player's eye
  (1.5 m, straight ahead) at six times around the blow, a turntable, the line-up, impact time.

**3. UVs and textures.** Clay close-up of head and gauntlets first. `uv_atlas.unwrap`, `texture_quality.py` (atlas 65 % or more, stretch p90 1.5 at most, fragments 3 % at most), then frozen.
Claim with `tools/creature_workspace.py claim --project <P> --identity mm7:m406_astra --owner astra --state creature_3d_progress.json --budget 60`; one body and one head retexture (meshy-7, 4K,
original UVs, PBR) through `tools/run_creature_meshy.sh` (body 01, 03, 02, 04; head 06, 08, 09, 10), 60 credits at most, release at the end, stop on HTTP 402. Correct the paint locally; do not
replace it by formula colours. Traps:
- face calm at 70 px (no scowl bar of brow, socket and lash line), beard dark brown with strands, one skin colour on face, neck and arms, no blood or dirt on the skin; keep 85 % of the raw
  paint's fine detail on the face (`mm7_m352_astra` lessons);
- mail reads as riveted rings in the game (coif and shirt), and turns into an even tone at the far levels, not speckles;
- steel: bright worn steel with a spread of values (game sd 10-15 on a plate), not plastic, not mirror, not black; gold knee cops and helmet rivets with metallic 0 and the gold in the base colour,
  saturation 0.62-0.72 in the game (hue 36-42°);
- tabard: wool-linen with visible grain (4-8 % fine grain in the game), folds at 0.70-1.20 of the median, no clouds, crisp chevron edges, the dyed half's tier colour also on hem insides, nothing
  dyed on belt, mail, skin or steel; the white half off-white, not paper white.

**4. Runtime GLB and review.** Export, LODs, variants, floor audit, gait gate, reimport parity, viewer with the sword on its joint checked with `claude_shared/check_viewer.mjs`, proposed binding.
- **Far levels:** try three counts per level at the true switch size (450 / 180 / 72 px, seven poses, the next finer level beside them) and cut the face separately, as `mm6_nobl_astra` stage 4c/4d did;
  a held sword, plates and the fist set the floor. Expect about 3,800-5,000 / 1,500-2,200 / 1,100-1,200. Far levels use area-averaged maps (mail especially), mean per region within 3 % of LOD0;
  compare each level's face with LOD0 at 450, 300 and 180 px.
- **Brightness in the game decides.** Measure candidates in the game without installing (adapt `mm7_m352_astra/review/inputs/test_candidate.sh` and its `lead_ingame_candidate.py` into `<P>`;
  ids 403,404,405; then `python3 <P>/review/inputs/luma.py <run>` at the camera of `review/ingame/before/01-close.png`). The old model (`review/inputs/luma_before.txt`): tabard dye red Y 100 sat 0.47,
  blue Y 82 sat 0.56, green Y 82 sat 0.20; white half Y 150-160; arm skin Y 94-97 sat 0.29; face Y 83-97; helmet Y 116-121; greaves Y 80; knee gold Y 110 sat 0.42. Targets: dye and white within
  10 % of those, green saturation 0.30-0.40; skin Y 95-110, saturation 0.38-0.46, hue 18-23°; steel helmet and greaves Y 105-125 (the greaves are too dark today), sd 10-15; gold as above.
  The lead measures again and gives exact targets per tier.

## How to work

- Blender 5.3.1 `/snap/bin/blender` headless through `tools/heavy.sh 16 ... --background --factory-startup --threads 4 --python-exit-code 1`, everything from scripts in `<P>/scripts/`,
  `rebuild.sh` replays the chain, causes fixed and replayed, never a hand-patched export.
- **Passing numbers do not mean a good model.** Open every review picture at full size beside the master and the sprite before you call a step done, and fix what you see.
- Keep reports short: what you did, gate numbers, pictures, open problems. Keep `NOTES.md`.
