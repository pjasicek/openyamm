# Astra brief: the MM7 Warlock woman (m426), built in Blender

You are **Astra**, the 3D artist and technical artist of this project. You build a game-ready, rigged, animated and textured 3D model of MM7's
Warlock (`Warlock A/B/C`: monsters 418 Fire, 419 Water, 420 Air Warlock; Mount Nighon, Nighon Tunnels, The Maze, Thunderfist Mountain) for OpenYAMM, a
Might and Magic 6–8 engine that draws skinned glTF actors. The lead (Claude) reviews your work between stages. The installed model is one fused Meshy shell:
torn dark patches and stray red marks on the gown, cut-off gown pieces, hard folds, rubbery gold, a plain face, a frizzy mane, stiff motion.
The new one stands beside the women and men you built for MM6 and must look like one set with them.

Your folder: `level_generation/creatures/mm7_m426_astra/` (call it `<P>`). Write only inside it.

## Read first

1. `AGENTS.md`: **heavy jobs through `tools/heavy.sh`**, never kill a process you did not start, no commits, no edits outside `<P>`. Other sessions
   work in the same checkout.
2. **Template projects**, with `BRIEF.md`, `NOTES.md`, `lead_briefs/`, `scripts/`, `review/STAGE*_REPORT.md` (read only; copy scripts into
   `<P>/scripts/` and adapt them): `mm6_pfem_astra/` (woman's face and hands, hair shell, long skirt over legs, corpse cloth: the closest),
   `mm6_fmp_astra/` (second woman; `lead_briefs/LEAD_REVIEW_S4C.md`: **why the user rejected her first head**), `mm6_pmn2_astra/` (staff caster,
   **retargeting of MM9 clips**: `retarget6.py`, `donors6.py`, `strength6.py`), `mm6_cle_astra/` (gold, cast, wrist gate), `mm6_gua_astra/` (grips).
   **Their lead reviews list every fault that was sent back. Do not repeat them.** The gates and "How to work" of `mm6_gua_astra/BRIEF.md` apply here unless
   this brief says otherwise.
3. In `level_generation/creatures/`: `CLAUDE_ASTRA_BLENDER_ROUTE.md` (all "Added by" sections), `CLAUDE_HUMANOID_NPC_PLAYBOOK.md` (gates G1–G7, arm and
   hand gate), `CLAUDE_CREATURE_TEXTURES.md`, `claude_shared/TEXTURE_QUALITY_PASS.md` §0.
4. Her history (reuse no mesh): `mm7_m426_claude/README.md`, `mm7_m426_attacks_claude/README.md`. **Binding, from the user:**
   - "remove this ring from her geometry": **no loose ring at the throat.** The sprite's small chain bow is low relief lying on the skin, or it goes;
   - dark patches on the gown were sent back: nothing under the gown or cloak may show through, in any pose;
   - the head must not turn away from the target in attack and cast; feet flat, not on tiptoe, while they carry weight.

## Inputs

- **HD masters (design authority)**, `<P>/references_hd/`: body `00_three_quarter`, `01_front`, `02_back`, `03_left` (nose to image-left), `04_right`; head
  `06_head_front`, `07_head_three_quarter`, `08_head_left`, `09_head_back`, `10_head_right`. In `00` and `07` she faces image-right (her right side nearer).
  Alpha ≥ 0.5 is the silhouette; flatten on neutral grey before comparing colours or sending to Meshy. Normalise each body view by its bounding box.
  The lead gated the set (2026-12-18). Where views differ: **belt** as `00`, `03`, `04` and the sprite (small links, nearly level), not the plain V of `01`; **brows** as `06`
  (calm), not the slightly steeper ones of `08` and `10`; the gold speck beside the cheek in `07` is the far earring, not a mark; in the head views hair and shoulders are cut off below, the
  body views give the fall of the hair; its back outline in `03`/`04` stands a little fuller than in the sprite (`m426sa2`): take the sprite's closer fall where it hangs on the cloak. The body views
  differ by up to 2 % in figure height. Sheets: `<P>/review/inputs/masters_body.png`, `masters_head.png`.
- **Original sprites (identity authority)**: `mm7_m426/native/`: `m426s*` standing front … back, `m426w*` walk, `m426a*` attack, `m426n*` hit and fall, `m426d*`,
  `m426x*` death, `m426f*` idle (last digit = view 0–4). Sheets: `<P>/review/inputs/native_standing.png`, `native_tiers.png` (palettes 107 / 108 / 109), `native_actions.png`.
- **Installed model, read only:** `assets_source/worlds/mm7/models/mm7_m426.glb`, `mm7_m426_wand.glb`. In the game: `<P>/review/ingame/before/`, `before_fight/`.
- **MM9 donors**, `assets_source/worlds/mm9/models/mm9_<name>.glb`, 30 fps. Strips (front, side): `<P>/review/mm9_donors/<name>.png`; mirrored donors beside the
  sprite's own frames: `<P>/review/mm9_donors/pairings.png`; strength of every MM9 clip: `<P>/review/inputs/mm9_strength.txt`.

## The character

A proud, dangerous sorceress of about 35: tall, strong, athletic, upright. **Crown at 1.77 m** (193 px at scale 109). About 7.5 heads.
- **Head:** the woman of masters 06–10: high cheekbones, straight nose, grey-green eyes, level calm brows, closed level mouth, full cheek line that carries its width
  forward and a firm feminine jaw. No frown, no furrow. Real eye loops, round irises partly under the lid, ears with form, small drop earrings close to the lobe (rigid on the head).
  Measure the **face skin alone** at 40–70 mm behind its front at cheek, mouth and jaw height, and look at it in perspective from 1 m beside pfem and fmp before you report.
- **Hair:** deep copper, sleek: a soft full wave lifted off the high forehead, swept over the tops of the ears, then ONE compact heavy mass down the back to a rounded
  point at the elbow line. Hardly wider than the head from the front, **behind** the shoulders. One smooth closed shell with broad soft lock ridges, growing from the skin (no cap, rim, shelf, shards or cards).
  The long fall has its own short chain; it rests on the cloak or clears it when the head turns 60° and tilts 35°, never cuts it.
- **Bodice (tier colour, dark):** strapless, fitted, softly ribbed, gold piping on the upper edge and round the tear-shaped keyhole. Real skin continues under the edge.
  Two thin gold cords cross below the bust and circle the waist: own thin geometry or relief seated on the cloth (≤ 2 mm air), no floating loops.
- **Throat:** thin chain flat on the collarbones with a small flat bow on the breastbone and a short chain to the keyhole; ≤ 4 mm proud, weighted like the skin under it, no gap from any view.
- **Belt:** narrow band of small gold links, nearly level, seated on the waist (≤ 4 mm).
- **Skirt (tier colour, lighter than the bodice):** smooth cloth, close over the hips, long uneven soft folds that start at hip and thigh and die out at different heights,
  narrow gold hem band, hem just above the ankles. Closed: **no slit.** No cone, no pleats in a row.
- **Cloak (all tiers the same deep blue, pale lilac-silver border):** its **own closed layer**, 8–15 mm thick at the edges, hanging from the shoulders clear of gown and
  arms, long vertical flutes at the back, front edges beside the hips, hem at the ankle. A low soft roll lies over the back of the shoulders and behind the neck. It is attached: no gap at the chain ends. Never fused with gown, arms or hair.
- **Legs and feet:** real legs from mid-thigh (seen in gaits and in death), bare feet with five toes, arch, heel and ankle bones, soles flat.
- **Arms:** bare and strong, **one armband on HER LEFT upper arm** (two gold rims, red-orange inlay), a plain broad gold cuff on each wrist. Rings are round, seated, rigid on one control.
- **Hands (first priority):** feminine, strong, five whole fingers, palm pads, knuckles. Left: a real fist round the wand, thumb over the index. Right: relaxed, **spread and expressive when she casts**.
- **Wand (left hand):** rebuild it as `export/mm7_m426_wand_astra.glb`. The sprite: about 0.5 m, a turned red-brown bronze rod with rings, a gold knob at the foot, and at
  the top **two or three broad, ribbed, wing-like prongs** that open like a tulip round a faceted teal crystal (about 5 cm) with a light highlight. Today's is a thin wire
  whisk. Same frame as the old file (node `Staff`, origin at the grip, +Y to the crystal in glTF). Grip zone round, 11–13 mm radius. ≤ 700 triangles, own LODs.

## Engine contract (close to a drop-in for `assets_dev/worlds/mm7/models/actors.yml`)

- `export/mm7_m426_astra.glb`: skinned body mesh node **`M426`** with a body and a separate head material, metres, facing −Y in Blender, feet on z = 0, rest = bind,
  30 fps from t = 0, three LODs plus shadow LODs. LOD0 ≤ 12,000 triangles, ≤ 4 influences. **≤ 116 joints** (the installed count; two long garments and long hair need more than the house 110; fewer is better).
  Plan LOD1 about 5,000, LOD2 about 2,200, LOD3 about 1,200, with separate shares for head, left fist, cloak and gown.
- **Skeleton: the MM9 Lich King's Bip01 chain** (pelvis, four spine joints, neck, head, clavicles, arms, legs, half-joint helpers), joints moved to her body, with the installed
  `B_*` names so that the binding keeps working: `B_Spine` (upper-body root), `B_Neck`, `B_Head`, `Staff` (under the left hand), `Socket_Staff_Head` (crystal centre, under `Staff`),
  `Socket_Palm_L`, `Socket_Palm_R`. The Lich King has no left `Hand` joint (`Bip01 L Finger0` is the left wrist): give her two complete hands, fingers from your own knuckle lines. Forearm twist
  (rolls only). His coat chains are too coarse for her: own gown chains, own cloak chains, one hair chain.
- **Side:** he carries his staff in the RIGHT hand, she her wand in the LEFT. **Mirror his clips** left to right (positions, rotations, feet). Mirror only whole clips, never single limbs.
- Clips and roles (the lead changes the binding; propose better numbers if the motion needs them):

| Clip | Length | Role and sprite | Donors, first / second |
|---|---|---|---|
| `Standing` | 2.7–4 s loop | proud, weight on one leg; wand in the left hand in front of the hip, crystal up and inward across the body, right arm relaxed (`m426s*`) | pose from the sprite; breath and weight shift from Lich King Standing, stance of Ebora Standing |
| `Walking` | loop, authored speed 1.90 m/s (1.5–2.4) | striding, gown pushed by the knees, cloak trailing (`m426w*`) | **Ebora Walking** (feet on one line, hip sway; but only 21° shoulder twist, short steps) / Evil Sorcerer Walking (53°, long steps) / mirrored Lich King Walking (66°). Audition all three on her body |
| `Jog` | loop, 3.8 m/s (3.0–4.8) | the chase | **Ebora Running** (35°, long airborne steps) / Evil Sorcerer Running |
| `Attack` | about 1.3 s, release 0.6–0.7 | both attack roles: she coils low with the wand behind, the right arm shoots out at the target, the wand whips **overhead** and forward, a rise onto the toes, the crystal ends level at the target (`m426a*`) | **Lich King AttackMelee, mirrored** (the overhead whip, 79°), coil and free arm from his **AttackRanged, mirrored** (113°) / Evil Sorcerer AttackRanged (today's) |
| `Cast` | about 1.6 s, release about 0.8 | gather, then a lunge with the wand thrust up and out at the target, crystal leading, right hand open | **Lich King ResurrectSpell, mirrored**, with the gather of Evil Sorcerer AttackRanged (alone it is weak: chest travel 9 cm); trim the long hold |
| `Hit` | 0.75 s | trunk snapped back, right arm flung out, wand arm low and wide (`m426n*`) | **Lich King Hit2, mirrored** (the sprite's pose) / Evil Sorcerer Hit2; first part, retimed, the engine cuts at 0.75 |
| `Death` | 1.3–2.0 s | thrown backwards, legs fly up, lands on her back, arms spread (`m426d*`, `m426x*`) | **Ebora Death** / Evil Sorcerer Death2 (folds first, then thrown back) |
| `Dead` | hold | the exact last pose of Death, flat on the back, gown over the legs, cloak under her | |
| `Fidget` | 2.5–3.5 s | right hand rises, strokes the hair back, opens outward; the head follows (`m426f*`) | **Tryggva Fidget** (hand to the head, trunk takes part) over her Standing / Ebora Fidget2 |

- Variants `m426_a` (red), `m426_b` (violet), `m426_c` (green) through `KHR_materials_variants` on every primitive: one shared texture set, one region mask, ramps per tier from the native
  palettes (indices 152–242). Only bodice and skirt change, the bodice clearly darker than the skirt. **Cloak, hair, gold, cords, armband, skin stay.** The head material serves all tiers.
- Textures: body 2K colour, 1K normal, ORM, mask; head set 1K (face, neck, hair); wand 256 × 512. Gold has **metallic 0**: warm antique gold painted into the base colour with darker
  recesses and light edges (about RGB 190,140,50), not today's lemon plastic.
- **No install**: never write to `assets_dev/` or `assets_source/`, never edit `actors.yml` or engine code.

## Stages (stop after each, with `review/STAGE<n>_REPORT.md`; the lead reviews before you go on)

**1. Model** (no rig, no textures), A-pose as the masters. Body IoU ≥ 0.90 per view, head IoU ≥ 0.93 on 06/08/10, ≥ 30 landmarks per head view within 2.5 % of head height, feature-line
overlays, finger separation and length ratios, closed shells, dihedral ≤ 35° on smooth surfaces and hair, triangles by part, non-manifold / zero-area / hidden-face counts. With temporary armatures:
- **Shoulder trial:** arms hanging; left arm in the wand carry; **left arm overhead** (`m426ae0`) with the right arm stretched forward (`m426ad0`); both arms flung wide (`m426nb0`). Front, back, side,
  three-quarter: bare shoulders stay round, clean armpits, arms grow out of the body, the bodice edge neither gapes nor cuts, the cloak neither tears off nor swallows the arm.
- **Neck trial:** ±60° turn, ±35° tilt: hair against cloak roll and shoulders. **Leg trial:** a wide stride and one thigh 45° forward: legs, gown and cloak stay separate layers.
- **Fist trial** on the wand.
- Clay renders: body five views, head five views beside the desaturated masters (`review/head_pairs.png`), head in perspective at 1.0 and 1.5 m beside the LOD0 of pfem and fmp
  (`review/close.png`), both hands from four sides, both feet, master overlays at 50 %, her in the sprite's standing pose with the wand beside `m426sa0`–`4` (`review/standing.png`), and a
  line-up at game scale with the installed LOD0 of pfem, fmp, guard, mage, fighter and the installed Warlock. Look at all at full size and fix what is wrong before reporting.

**2. Rig and clips.** Retarget the donors as the table says. **Never type poses and smooth between them** (only the fidget's hand may be authored): earlier typed attacks, walks and deaths passed every gate
and the user called them "ultra weak". At least 85 % of the donor's trunk travel and shoulder twist must survive, scaled by leg length; compare with `<P>/review/inputs/motion_strength.py` (old model:
`motion_before.txt`) and beat the old model in every clip. Show the rejected candidates for walk and death beside the chosen one. Gown, cloak and hair are simulated per clip against legs, seat, arms and each other, baked, loops closed:
the cloak trails and lags, the gown does not balloon at the hips (half-width 0.75–1.05 m above the floor at most +1 cm over Standing in the gaits; `mm6_sor1_followup2_claude/scripts/bulge_probe.py`).
- Gates: the arm and hand gate; range of motion with `mm6_cle_astra/scripts/lead_wrist_gate.py` (sideways −18…+25°, wand hand −20…+32°, forwards/backwards ≤ 55°, cuff ≤ 4°, loaded elbow ≥ 12°);
  half-frame contacts with zero penetration of hands, arms, wand, legs, gown, cloak, hair (joint overlaps exempt: never push an arm out of the shoulder); grip ≤ 0.2 cm inside the shaft; wand and feet
  never below the floor, floor ±2 cm, cloak and gown hems too; head-look in every clip with `claude_shared/look_check.py` (face, jaw, ears, hair cap, earrings one rigid piece, 100 % head); no view into empty clothes in
  Death and Dead from nine eye-level views at 3, 4 and 5 m; `claude_shared/postprocess/gait_gate.py --candidate` when it can run. The face is free and towards the target in ≥ 80 % of the frames of Attack and Cast from the front.
- Strips of every clip, front, side and back at the party's eye height, beside the donor's strip and the sprite's row; a turntable of Standing; both hands close up.

**3. UVs and textures.** Clay close-up of head, hands and feet before the UV freeze. Claim with `--identity mm7:m426_astra --budget 60`; one body and one head retexture at 4K on frozen UVs (20 credits), 60 at most,
release at the end, stop on HTTP 402. Wand painted locally. Keep Meshy's paint and correct it locally; do not replace it by formula colours. No painted frown, **one skin colour on face, neck,
shoulders, arms, hands and feet** (bare shoulders meet the neck: no seam at the set border), one copper on both hair parts, strands in the hair, cloth grain 5–7 % in the game, folds between 0.70 and 1.20 of the median,
no soot clouds, no stray marks: no texel of one tier's colour in another tier, no thin black lines, tier colour on the hem inside.

**4. Runtime GLB and review.** As the guard's stage 4, with the wand attached. **Judge brightness under the game's light** (targets below). LOD2 and LOD3 use area-averaged patterns and keep LOD0's mean colour within 3 %.

Targets in the game's close shot (Rec.709 luma, `review/inputs/luma.py`; old values `review/ingame/before/luma.txt`): face and shoulders 105–130, hands and feet within 10 % of the face in the
same light; hair 65–80, copper (R/B ≥ 3); skirt A 75–90, B 60–75, C 85–100 (today pastel and flat at 104 / 90 / 116: go towards the sprite's richer colours); bodice 0.45–0.6 of the skirt; cloak outside 25–40 with visible folds, border 110–140; gold 110–140.
