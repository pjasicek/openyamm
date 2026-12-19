# Astra brief: the MM6 sorcerer with staff (sor1), built in Blender

You are **Astra**, the 3D artist and technical artist of this project. You build a game-ready, rigged, animated and textured 3D model of MM6's
sorcerer (`Sorcerer A/B/C`: monsters 631 Sorcerer, 632 Magician, 633 Warlock; Gharik's Forge, Castle Alamos, Silver Helm Stronghold) for OpenYAMM, a
Might and Magic 6–8 engine that draws skinned glTF actors. The lead (Claude) reviews your work between stages. The installed model is decent but soft:
a flat painted robe front, stiff sleeves open like buckets, thin hands, smooth lemon-yellow gold, a small face, weak motion.
The new one stands beside the peasant woman, the guard, the peasant man, the cleric, the mage and the fighter you built and must look like one set with them.

Your folder: `level_generation/creatures/mm6_sor1_astra/` (call it `<P>`). Write only inside it.

## Read first

1. `AGENTS.md`: **heavy jobs through `tools/heavy.sh`**, never kill a process you did not start, no commits, no edits outside `<P>`. Other sessions
   work in the same checkout.
2. **Template projects**, with `BRIEF.md`, `NOTES.md`, `lead_briefs/`, `scripts/`, `review/STAGE*_REPORT.md` (read only; copy scripts into
   `<P>/scripts/` and adapt them): `mm6_cle_astra/` (staff, long cloth, gold, cast: the closest), `mm6_pmn2_astra/` (staff mage, beard, **retargeting of MM9 clips**:
   `retarget6.py`, `donors6.py`, `strength6.py`), `mm6_gua_astra/` (MM9 skeleton on your body, grips), `mm6_pfem_astra/` (long skirt over legs, corpse cloth),
   `mm6_figc_astra/` (rigid plates, shoulders). **Their lead reviews list every fault that was sent back. Do not repeat them.** The gates and "How to work" of
   `mm6_gua_astra/BRIEF.md` apply here unless this brief says otherwise.
3. In `level_generation/creatures/`: `CLAUDE_ASTRA_BLENDER_ROUTE.md` (all "Added by" sections), `CLAUDE_HUMANOID_NPC_PLAYBOOK.md` (gates G1–G7, arm and hand
   gate), `CLAUDE_CREATURE_TEXTURES.md`, `claude_shared/TEXTURE_QUALITY_PASS.md` §0.
4. His history (reuse no mesh): `mm6_sor1_followup2_claude/README.md`. **Binding, from the user: the robe below the belt must hang straight at the hips in Walking and Jog.
   It ballooned out sideways like a bell there** (cause: padded thigh capsules pushing the first chain points). Measure with its `scripts/bulge_probe.py`: half-width
   at 0.75–1.05 m above the floor at most +1 cm over Standing.

## Inputs

- **HD masters (design authority)**, `<P>/references_hd/`: body `00_three_quarter`, `01_front`, `02_back`, `03_left` (he faces image-left), `04_right`; head
  `06_head_front`, `07_head_three_quarter`, `08_head_left`, `09_head_back`, `10_head_right`. In body `00` he faces image-right (his right side nearer), in `07`
  image-left. Alpha ≥ 0.5 is the silhouette; flatten on neutral grey before comparing colours or sending to Meshy. Normalise each body view by its bounding box.
  Where head and body masters differ in costume, **the body masters win** (blue-grey chest insert, cloth shoulder wings). In `06` hair hangs down beside the neck, in `08`–`10` it
  does not: 08–10 and the sprite are right, short hair combed back, ending at the nape above the collar. Eyes: brown.
- **Original sprites (identity authority)**: `mm6_sor1/native/`: `sor1sta*` standing front … back, `sor1wk*` walk, `sor1at*` attack, `sor1wi*` hit, `sor1dy*` death,
  `sor1fi*` idle. Tiers `mm6_sor1/native_variants/*_819|820|821.png` (A olive, B red, C purple). Sheets: `<P>/review/inputs/native_standing.png`, `native_tiers.png`, `native_actions.png`.
- **Installed model, read only:** `assets_source/worlds/mm6/models/mm6_sor1.glb`, `mm6_sor1_staff.glb`. In the game: `<P>/review/ingame/before/`, `before_fight/`.
- **Motion and rig donor: the MM9 Lich King**, `assets_source/worlds/mm9/models/mm9_lichking.glb` (the user's choice): a robed caster with a staff in the **right** hand and a
  free left hand, exactly this man. Second: `mm9_evilsorcerer.glb`. Strips: `<P>/review/mm9_donors/lichking_sheet.png`, `evilsorcerer_sheet.png`, and
  `mm6_pmn2_astra/review/mm9_donors/`. His project: `mm9_lichking_claude/README.md` (no left `Hand` bone: `Bip01 L Finger0` is the left wrist).

## The character

A proud court sorcerer of about 45: tall, slim, upright, cold and sure of himself. **Crown at 1.695 m** (at scale 106.121 = 179.9 game units, the sprite's height). About 7.5 heads tall.
- **Head:** long face, high cheekbones, straight strong nose, deep-set brown eyes under dark, slightly angled brows, closed level mouth. Stern and haughty, not raging: the brows come from
  the sprite, but no furrow between them, no forehead wrinkles as relief. Real eye loops, round irises partly under the lid, ears with form. Widow's peak with receding temples, hair combed back in one mass
  with broad soft lock ridges, growing from the skin (no cap, no rolled rim, no shelf). Moustache and **short pointed beard**: one smooth closed volume from narrow sideburns along the jaw to the chin point, lips visible.
  Measure the face skin alone (not with the neck) at 40–70 mm depth behind its front at cheek, mouth and jaw height, and look at it in perspective from 1 m beside two finished characters.
- **Collar:** high, stiff, upswept, open in front, standing behind the head to mid-ear height, points beside the jaw; robe cloth outside, **red and gold brocade inside**, thin gold edge. It is a signature. 4–6 mm thick, a smooth curve, no facets. Head
  turned 60° and tilted 35° must not cut it: leave room, let it follow the neck a little, report the limit you reach.
- **Robe (tier colour):** one heavy wool garment, fitted over chest and shoulders, blousing slightly over the belt, then long to just above the shoes (hem about 5–7 cm above the floor), **open in front from belt to
  hem**. Full cloth: 9–12 long, uneven, partly diagonal folds that start at the belt (some die out), an uneven soft hem, rounded flutes. No pleats in a row, no cone, no boards. The masters' skirt flares wider than the sprite's: model it as the masters, but in Standing it hangs
  steeper, hem width about 0.33 of his height, as `sor1sta0`. The slit shows about a hand's width in
  Standing, as the sprite.
- **Front bands:** red and gold brocade, about 4 cm wide, from the collar in a narrow V to the belt and on down both slit edges to the hem: own strips, 2–3 mm proud, clean straight edges, turned over the edge.
- **Chest insert:** muted grey-blue cloth between the bands, the same in all tiers. **Necklace:** gold collar with a round red gem in a setting and a small drop: real low relief.
- **Shoulder wings:** short upswept points of stiff robe cloth on the shoulder point, with a broad engraved gold rim on front, outer and back edge, 5–8 mm thick. Rigid on one control that follows clavicle and upper arm; they never detach, never sink, never cut neck or sleeve with the
  arm raised overhead. Their root sits deep in the shoulder cloth: no gap.
- **Sleeves:** full and soft, slack below the elbow, **gathered into the upper rim of the gold bracer**: the cloth blouses over the rim in a soft bag. No opening. A few diagonal folds at the inner elbow. Sleeve and torso are one welded surface at the shoulder; raised arms grow out of the robe.
- **Bracers:** engraved gold, conical, about 9 cm, round, seated on the wrist, a raised rim at both ends; rigid with the forearm.
- **Belt:** chain of about ten gold rosette medallions on a dark band, the middle one larger. Seated on the waist (≤ 4 mm), each medallion rigid.
- **Legs and shoes:** dark navy trousers (real legs from mid-thigh; seen in the slit, in gaits and in death), plain dark brown leather shoes with round toe box, instep, thin sole and low heel.
- **Hands (first priority):** elegant, strong male hands, five whole fingers, palm pads, knuckles. Right: a real fist round the staff, fingers touching each other, thumb over the index. Left: open and relaxed, and **open with spread but natural fingers when he casts** (the sprite's raised palm).
- **Staff:** rebuild it as `export/mm6_sor1_staff_astra.glb`. The sprite: a man-high and taller slim shaft (total 1.76 m) of golden brown carved wood, a few turned rings, a wrapped copper-brown binding below the grip and near the foot, small ring foot with a coloured cap, and at the top a **claw of four
  gold-bronze prongs holding a big round red gem** (about 8 cm with claw). Today's is a thin grey stick with a dark gem. Same frame as the old file (node `B_Staff`, origin at the grip, +Y to the head in glTF, −1.05 … +0.71 m); radius at the grip 12–14 mm and round. ≤ 900 triangles, own LODs. The gem is a clear
  saturated red with a highlight, never near black. Foot cap blue in A and B, orange-red in C, as the sprites. Xeen keeps the old staff file: never reuse its name.

## Engine contract

- `export/mm6_sor1_astra.glb`: skinned body mesh node **`Sorcerer`** with a body and a separate head material, metres, facing −Y in Blender, feet on z = 0, rest = bind, 30 fps from t = 0, three LODs plus shadow LODs. LOD0 ≤ 12,000 triangles, ≤ 110 bones, ≤ 4 influences.
  Plan LOD1 about 4,500–5,200, LOD2 about 1,900–2,400, LOD3 about 1,000–1,250; separate shares for head, fist and robe.
- **Skeleton: the Lich King's** (as the guard used MM9's): joint names and rest rotations of `mm9_lichking.glb` with the joints moved to your body, so that his clips carry over as local rotations. Add a proper left hand joint, drop the coat and toe joints you do not need, add fingers from your knuckle
  lines, forearm twist (rolls only), half-joint helpers, wing and collar controls, robe chains (10–12 chains × 3–4 links, the two slit edges each on their own chain). Keep the names `B_Staff` (under the right hand), `Socket_Staff_Head` (centre of the gem, under `B_Staff`), `Socket_Palm_Left`, `Socket_Palm_Right`. Say
  in the report which joints are the upper-body root, neck and head; the lead binds them.
- Clips and roles (the lead changes the binding; propose better numbers if the motion needs them):

| Clip | Length | Role and sprite | Donor, first / second |
|---|---|---|---|
| `Standing` | 2.7–4 s loop | upright, staff planted beside him in the right fist, left arm relaxed (`sor1sta*`) | Lich King Standing for the breath and weight; pose from the sprite, upright, not his stoop |
| `Walking` | loop, authored speed 1.95 m/s (1.6–2.4) | a stately stride, staff carried upright | Lich King Walking (shoulder twist 66°) / guard Walking |
| `Jog` | loop, 3.9 m/s (3.1–4.9) | the chase | Lich King Running / Evil Sorcerer Running |
| `Attack` | about 1.5 s, release 0.75 | ranged: staff held out to the right, the **left hand sweeps out, rises open beside the head with the power in it, then is thrown at the target** (`sor1at*`) | **Lich King AttackRanged** / Lich AttackRanged |
| `Strike` (new) | about 1.1 s, impact 0.55–0.65 | melee blow with the staff | **Lich King AttackMelee** |
| `Cast` | about 1.8 s, release about 0.85 | gather, then a lunge with the staff thrust up and out at the target, gem leading | **Lich King ResurrectSpell** with Evil Sorcerer AttackRanged's gather; trim the long hold |
| `Hit` | 0.75 s | recoil, free hand coming up before the face, staff thrown across (`sor1wi*`); the engine cuts at 0.75 | Lich King Hit / Hit2, first part, retimed |
| `Death` | 1.6–2.1 s | staggers, knees give way, sinks onto them, falls over forward and sideways (`sor1dy*`) | **Lich King Death2** / Evil Sorcerer Death2 |
| `Dead` | hold | the exact last pose of Death | |
| `Fidget` | 2.5–3.5 s | the thinker: left hand rises to the beard, he ponders, lowers it (`sor1fi*`) | the sprite, over Lich King Standing / Fidget for body weight; trunk and head take part |

- Variants `sor1_a` (dark olive-brown), `sor1_b` (deep red), `sor1_c` (purple) through `KHR_materials_variants` on every primitive: one shared texture set, region mask, ramps per tier from the native palettes. Only robe cloth (with wings, sleeves, outer collar, hem inside) and the staff's foot cap change. Gold, brocade, insert,
  trousers, shoes, skin and hair stay. The head material serves all tiers: outer collar cloth belongs to the body set.
- Textures: body 2K colour, 1K normal, ORM, mask; head set 1K; staff 256 × 1024 or 512². Gold has **metallic 0** and is painted into the base colour: warm antique gold with darker engraving and light edges (about RGB 190,140,50), not the lemon yellow of today.
- **No install**: never write to `assets_dev/` or `assets_source/`, never edit `actors.yml` or engine code.

## Stages (stop after each, with `review/STAGE<n>_REPORT.md`; the lead reviews before you go on)

**1. Model** (no rig, no textures), A-pose as the masters. Body IoU ≥ 0.90 per view, head IoU ≥ 0.93 on 06/08/10 (collar excluded), ≥ 30 landmarks per head view within 2.5 % of head height, feature-line overlays, finger separation and length ratios, closed shells, dihedral ≤ 35° on smooth surfaces, hair and beard, triangles by part,
non-manifold / zero-area / hidden-face counts. With temporary armatures:
- **Shoulder trial:** arms hanging; right arm in the staff carry; **left arm raised beside the head, palm open** (`sor1atd0`); both arms overhead (the strike). Front, back, side, three-quarter: wings, collar, armpits, sleeve bags, no gap, no web.
- **Neck trial:** ±60° turn, ±35° tilt against the collar and the beard. **Leg trial:** one thigh 45° forward, a wide stride, and kneeling: robe, slit, legs separate layers.
- **Fist trial** on the staff.
- Clay renders: body five views, head five views beside the desaturated masters (`review/head_pairs.png`), head in perspective at 1.0 and 1.5 m beside the LOD0 of the cleric and the mage (`review/close.png`), both hands from four sides, master overlays at 50 %, him in the sprite's standing pose with the staff beside `sor1sta0`–`4` (`review/standing.png`), and a
  line-up at game scale with woman, guard, peasant, cleric, mage, fighter (the installed LOD0s) and the installed sorcerer. Look at all at full size and fix what is wrong before reporting.

**2. Rig and clips.** Retarget the donors as the table says. **Never type poses and smooth between them** (only the beard gesture's arm may be authored): earlier typed attacks, walks and deaths passed every gate and the user called them "ultra weak". At least 85 % of the donor's trunk travel and shoulder twist must survive, scaled by leg length; compare with
`<P>/review/inputs/motion_strength.py` (old model: `strength_before.txt`) and beat the old model in every clip. Robe simulated per clip against legs, seat and arms, baked, loops closed.
- Gates: the arm and hand gate; range of motion with `mm6_cle_astra/scripts/lead_wrist_gate.py` (sideways −18…+25°, staff hand −20…+32°, forwards/backwards ≤ 55°, cuff ≤ 4°, loaded elbow ≥ 12°); half-frame contacts with zero penetration of hands, arms, staff, legs, robe, collar, beard (joint overlaps exempt: never push an arm out of the shoulder);
  grip ≤ 0.2 cm inside the shaft; wings sit and follow in the same frame; staff and feet never below the floor, floor ±2 cm; no calf, knee or heel through the robe; the hip-bulge probe; head-look in every clip with `claude_shared/look_check.py` (face, jaw, ears, hair, beard one rigid piece, 100 % head); no view into empty clothes in Death and Dead from nine eye-level views at
  3, 4 and 5 m; `claude_shared/postprocess/gait_gate.py --candidate` when it can run. The face is free in ≥ 80 % of the frames of Attack and Cast from the front.
- Strips of every clip, front, side and back at the party's eye height, beside the donor's strip and the sprite's row; a turntable of Standing; both hands close up; `review/head_game.png`.

**3. UVs and textures.** Clay close-up of head and hands before the UV freeze. Claim with `--identity mm6:sor1_astra --budget 60`; one body and one head retexture at 4K on frozen UVs (20 credits), 60 at most, release at the end, stop on HTTP 402. Staff painted locally. Keep Meshy's paint and correct it locally; do not replace it by formula colours. No painted frown or wrinkles,
one skin colour on head, neck and hands, no seam at the set border, strands in hair and beard, dense fine wool (grain 5–7 % in the game) with folds between 0.70 and 1.20 of the median and no soot clouds, crisp brocade with a readable gold leaf pattern on red that runs straight along the band, no thin black lines, tier colour on hem insides.

**4. Runtime GLB and review.** As the guard's stage 4, with the staff attached. **Judge brightness under the game's light** (targets below). LOD2 and LOD3 use area-averaged patterns and keep LOD0's mean colour within 3 %.

Targets in the game's close shot (`review/inputs/luma.py`, old values in `review/ingame/before/luma.txt`, Rec.709 luma): the old robe is nearly black and hides its folds. Robe chest/sleeve C 36–42, B 17–22, A 30–36, skirt at least 0.6 of the chest; face 105–125 (old 90–117), hands within 10 % of the face in the same light, hair 35–50, bracers and belt 120–150 in warm gold (old 190, lemon). Sprite hue and
saturation of the robe stay.
