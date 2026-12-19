# Astra brief: the MM6 druidess (dru1), built in Blender

You are **Astra**, the 3D artist and technical artist of this project. You build a game-ready, rigged, animated and textured 3D model of MM6's
druidess (`Druidess A/B/C`: Druid, Great Druid, Grand Druid, monsters 517-519) for OpenYAMM, a Might and Magic 6-8 engine that draws skinned glTF
actors. The lead (Claude) reviews your work between stages. User request (2026-12-18): rebuild her the way the peasant woman (`mm6_pfem_astra/`) and the
guard (`mm6_gua_astra/`) were made. She is an adult spell caster, a hostile monster the player fights, and stands in the same game as those models: same skin
quality, hand quality and scale, but clearly another person.

Your folder: `level_generation/creatures/mm6_dru1_astra/` (call it `<P>`). Write only inside it.

## Read first

1. `AGENTS.md`: **heavy jobs through `tools/heavy.sh`**, never kill a process you did not start, every helper you start (Chrome, server, Blender) ends on
   every exit path, no commits, no edits outside `<P>`. Other Astra sessions may be working in other `*_astra/` folders: read there, never write.
2. **Template projects** with `BRIEF.md`, `NOTES.md`, `lead_briefs/`, `scripts/`, `review/STAGE*_REPORT.md`: `mm6_fmp_astra/` (newest woman: head,
   hands, jaw and the perspective gate), `mm6_pfem_astra/` (bare face, hair shell), `mm6_pmn2_astra/` and `mm6_cle_astra/` (casters, mantle, **retargeting MM9
   clips**, wrist gate), `mm6_figc_astra/` (raised arms, rigid plates). Copy scripts into `<P>/scripts/` and adapt them. Their lead reviews list the
   faults found there: do not repeat them. "Gates carried over" and "How to work" of `mm6_gua_astra/BRIEF.md` apply unless this brief says otherwise.
3. `level_generation/creatures/CLAUDE_ASTRA_BLENDER_ROUTE.md` (all "Added by" sections), `CLAUDE_HUMANOID_NPC_PLAYBOOK.md` (gates G1-G7, arm and hand gate),
   `CLAUDE_CREATURE_TEXTURES.md`, `claude_shared/TEXTURE_QUALITY_PASS.md` §0.
4. **Her history** (reuse no mesh): `mm6_dru1_claude/README.md` (six user reviews), `mm6_dru1_reduce_claude/README.md`, `mm6_dru1_anim_claude/README.md`. What the
   user objected to there, binding: eyes that are not eyes; triangle patches and cracks on the skin; hips and trunk swaying too much in the walk; a cloak that flaps
   erratically; thighs or heels through the cloak; a belt that sways; the front panel sinking into the thighs in the walk; a black area under the hood above the
   forehead; a hood darker than the cloak; black dots on the cloak; a weak punch ("she is magic user"); a slow death.

**What is wrong with the installed one** (`<P>/review/ingame/before/`, `before_fight/`, `before_look/`): a hard, mask-like face; hair as two flat ropes; shoulders with
corners and no deltoid; smooth doll limbs without knees; pointed, bent shoes; scales that are blurred dots; a light rim along the panel; torn slits in the cloak hem; a
cloak that hangs off the shoulders so that it seems not to be worn.

## Inputs

- **HD masters (design authority)**, `<P>/references_hd/`, transparent, alpha = silhouette. Body A-pose: `00_three_quarter`, `01_front`, `02_back`, `03_left` (camera on
  HER left, she faces image-left), `04_right` (faces image-right). Head 1254²: `06_head_front`, `07_head_three_quarter`, `08_head_left`, `09_head_back`, `10_head_right`.
  The head set shows a faint vine pattern and a drawn seam on the hood: ignore the pattern, the cloth is plain velvet-like wool as in 01-04.
- **Original sprites (identity authority):** `mm6_dru1/native/` (`dru1sta0-4` standing front … back, `dru1wk*` walk, `dru1at*` attack, `dru1wi*` hit, `dru1fi*` fidget, `dru1dy*`
  fall) and `mm6_dru1/native_variants/*_722|723|194.png`: A green, B rose, C blue.
- **MM9 motion donors**, chosen with the user: see stage 2. Strips in `<P>/review/mm9_donors/`, numbers in `<P>/review/inputs/mm9_donor_scan.txt` and `motion_installed.txt`.

## The character

A tall, fit, stern woman of about 35. **1.686 m** from floor to the top of the hood in Standing (266 px x 0.7 = 186 game units at 110.4 units/m).

- **Face:** masters 06-08, 10: oval with a firm jaw and broad cheekbones, straight nose, full closed lips, hazel-green eyes, strong brows. **Severe and composed, not
  furious:** no furrows between the brows, brows slope only a little, mouth level. Round irises (≥ 24 segments) partly under the upper lid, lids with thickness, ears only as
  far as the hair shows them. One closed skin from face to chest and shoulders. Full cheeks that carry their width forward: gate the **face skin alone**, 40-70 mm
  behind its front, at cheek, mouth and jaw height against 06 (the method and table are in `mm6_fmp_astra/lead_briefs/LEAD_REVIEW_S4C.md`).
- **Hair:** dark brown, centre parting, long loose waves (**no braids**) that frame the face, pass in front of the shoulders and end on the upper chest, as 01 and 06.
  Smooth closed volumes with broad, rounded wavy ridges and tapered, uneven ends; each side one main mass with two or three lock ends, not a rope, no cards, no shards. It
  grows from the skin at the hairline and fills the hood opening: never a dark hole between hair and hood.
- **Hood and cloak (tier colour):** two separate layers. The **hood** stands off the hair with a soft rolled edge and a deep fold at the nape, opening as in 06/08, pointed
  a little behind (08, 10). The **cloak** is gathered under the hood, lies **on** both shoulders and closes round the base of the neck behind the hair, so it is visibly worn;
  it falls in uneven broad folds to mid-calf, open in front, boots showing below. Real thickness at every free edge, lining modelled, a gently wavy closed hem without slits.
- **Bodice (dark brown scale leather):** sleeveless, plunging V neckline **no deeper or wider than in 01**, closed high back. It is one garment with the **hip
  piece**: cut as in 01/03/04, closed at the back under the cloak, and a tapering front panel with a point at lower-thigh height. The panel is its own layer with closed edges about
  5 mm thick, 5-15 mm in front of the body. Scales are texture and normal map, with the overlapping rows only hinted at in the silhouette. Nothing more revealing than the sprite:
  coverage in every pose of every clip is at least that of 01, the skin is smooth and neutral, the leather is thick enough to show no anatomy through it.
- **Belt:** wide red-brown leather with gold rims and a point above and below, one round centre medallion with a simple spiral and two smaller studs a side.
- **Arms:** bare, natural, toned: round deltoids, soft elbows with form. Gold **armlets** with a simple raised scroll on both upper arms, red-brown **bracers** with gold rims at
  both ends. The wrist is visible below the bracer. A thin gold **torc** at the base of the neck.
- **Hands:** natural woman's hands, five separate fingers, palm pads, nails, soft relaxed curl. Her hands are the centre of every spell.
- **Legs:** bare from hip to knee with real anatomy: thigh taper, kneecap, hollow of the knee, calf. **Boots:** red-brown, knee-high, with a turned-down pointed cuff with
  small gold studs, a few folds at the ankle, rounded toe, sole and a low block heel.

## Engine contract (keep it, so the install is close to a drop-in)

- `export/mm6_dru1_astra.glb`: one skinned body mesh node named **`Druidess`** (plus head material set), metres, facing -Y in Blender, feet on z = 0, rest = bind, 30 fps from
  t = 0, three LODs plus shadow LODs. Joint names `B_Pelvis`, `B_Spine`, `B_Spine1`, `B_Spine2`, `B_Neck`, `B_Head`; nodes **`Socket_Palm_Left`** and **`Socket_Palm_Right`** in
  front of the palms (spell glow and missiles start there).
- Clips, exact names: `Standing` (loop), `Walking` (loop, in place), `Jog` (loop, in place), `Attack`, `Cast`, `Hit`, `Death`, `Dead`, `Fidget`. One-shots start from and return to Standing
  frame 0. Today's lengths: 2.0 / 0.8 / 0.7 / 1.333 / 1.267 / 0.5 / 1.0 / 1.0 / 1.0 s.
- Variants `dru1_a` (green), `dru1_b` (rose), `dru1_c` (blue) through `KHR_materials_variants` on every primitive: one shared texture set + region mask + ramps from the native palettes.
  Only hood and cloak change, outside, lining and edges.
- LOD0 ≤ 12,000 triangles (a ceiling), ≤ 110 bones, ≤ 4 influences. LOD1 / 2 / 3 about 5,000 / 2,200 / 1,200 (cloak and bare legs need more than a peasant). Body 2K colour + 1K normal/ORM +
  1K mask; head set 1K (face, hair, neck; the hood may move to the body set if the cloth then matches better).
- **No install** unless a lead review names it: never write to `assets_dev/` or `assets_source/`, never edit `actors.yml` or engine code.

## Stages (stop after each, with `review/STAGE<n>_REPORT.md`; the lead reviews before you go on)

**1. Model** (no rig, no textures), A-pose as 01. Body IoU ≥ 0.90 per view against 01-04; head IoU ≥ 0.93 on 06/07/08/10; ≥ 30 landmarks per head view within 2.5 % of head height;
feature-line overlays; finger-separation test and finger ratios; closed shells; dihedral ≤ 35° on skin, hair and smooth cloth; triangles by part; non-manifold / zero-area / hidden-face
counts. Arm and torso are **one welded surface**. Trials on a temporary armature, with pictures:
- **Shoulders and hips:** arms hanging; both raised 70° forward; both raised overhead 150°, as the spells need; each from front, side and back. Thigh lifted 60°, knee bent 90°, kneeling, from
  front, side and back. Round deltoid, whole armpit, smooth groin and buttock line, no candy-wrapper, no crease shards, bodice and hip piece stay seated.
- **Neck:** head turned 60° and pitched ±35°: face, jaw, hair above the chin and hood turn as one rigid piece; hair below the chin stays on the chest; no hole between hood and cloak.
- **Layers:** cloak against raised arms and a leg stepping back 35°; panel against a thigh lifted 45°. This checks the topology can follow.
- Clay renders: body five views, three-quarter from behind without the cloak, head five views, both hands (back, palm, side), boots, belt, cloak from above, 50 % overlays of every master;
  **`review/head_pairs.png`** (06-10, your clay beside the desaturated master); **`review/close.png`**: her head in perspective from 1.0 m and 1.5 m at eye height, front and 25° to both
  sides, beside pfem and fmp; a line-up with pfem, fmp, the guard and the mage `pmn2` at true relative scale. Ask whether it is the woman of the masters before you report.

**2. Rig and clips.** Three bones per finger, upper-arm and forearm twist, cloak chains (about 10 x 4 joints, denser at the back), 3-4 joints for the front panel, 2 x 3 for the hair
lengths on the chest. Face, jaw, hood and hair above the chin 100 % head bone. Belt rigid on the pelvis.
**Retarget the MM9 clips below; typed poses are forbidden.** Transfer pelvis travel and turn, whole spine, clavicles, neck and legs with foot locking, then fit arms and cloth. At least
85 % of the donor's trunk travel and shoulder twist must survive, scaled by leg length. Sources read only: `assets_source/worlds/mm9/models/mm9_<name>.glb`. The user's choice of donor is
the **Evil Sorcerer**; the second choices are the lead's. Audition both on her body, side by side with the installed clip, and keep the stronger one at 4-6 m.

| Clip | First | Second | Must survive / adapt |
|---|---|---|---|
| Attack | `evilsorcerer` AttackRanged (1.7 s) | `ebora` AttackRanged, `lich` AttackMelee | both arms flung up, then the whole body thrown forward out of bent knees, palms leading at the enemy. Trim gather and recovery to 1.3-1.45 s, impact 0.6-0.85 s |
| Cast | `evilsorcerer` AttackRanged2 (2.0 s) | `lich` AttackRanged, `monk` AttackRanged2 | clearly **different** from Attack: coil sideways, gather, lunge with the hand thrown at the enemy. Cut it before he sinks to the floor. 1.25-1.5 s |
| Walking | `ebora` Walking | `evilsorcerer` Walking, raised out of his crouch | upright, purposeful; calm pelvis (the user rejected hip and trunk sway twice), arms swing from the shoulder; no high-heel feet |
| Jog | `ebora` Running | `evilsorcerer` Running | lean, push-off, drive; cloak streams behind |
| Hit | `evilsorcerer` Hit | `lich` Hit, `evilsorcerer` Hit2 | jolt within 0.12 s, trunk snapped aside, arm flung out; trimmed to ≤ 0.75 s |
| Death, Dead | `lich` Death2 (spins and lands **face down**: the cloak covers her as in `dru1dyf0`) | `evilsorcerer` Death2 | jolt within 0.1 s, on the floor by 0.9 s, 1.0-1.3 s in all (the user wanted it fast); ends prone under the cloak, not on her back; Dead holds its last pose |
| Fidget | `evilsorcerer` Fidget2 (arms folded) | gesture of `dru1fi*` (hand to the hair), retargeted from a library clip | small; no hand through hair, hood or chest |
| Standing | `evilsorcerer` Standing, closed to her narrow stance | `ebora` Standing | upright, feet 0.12-0.22 m apart, arms hanging close, hands open and curled, cloak close round the legs as `dru1sta0` |

- Cloak and panel: simulated or solved per clip, calm, damped, no flapping, no ringing in Standing; loops seamless. At half frames: no leg, boot, arm or hand through cloak or panel; panel never in
  the thighs and at most 5 cm off them in the gaits; cloak stays on both shoulders with raised arms.
- Gates: arm and hand gate; wrist gate (`mm6_cle_astra/scripts/lead_wrist_gate.py`, limits in the route guide); raised arms grow out of the shoulder; floor ±2 cm; no sliding foot; look
  samples (60° / 35°) in every clip and `claude_shared/look_check.py`; Death and Dead from nine eye-level views at 3, 4 and 5 m: no lining from inside, nothing under the floor, nothing exposed.
  Strength table with `review/inputs/motion_strength.py`: installed, donor, yours. Walk authored speed 1.21-1.93 m/s (aim 1.5), Jog 2.42-3.86 (aim 3.1): `claude_shared/postprocess/gait_gate.py`.
- Deliver strips of every clip (12 frames, front and side; gaits and Standing also from behind) with installed / donor / yours under each other, an mp4 per clip, turntable, line-up, impact times.

**3. UVs and textures.** Clay close-up of the head first. `uv_atlas.unwrap`, `texture_quality.py` (atlas ≥ 65 %, stretch p90 ≤ 1.5, fragments ≤ 3 %). Claim with `tools/creature_workspace.py claim
--project <P> --identity mm6:dru1_astra --owner astra --state creature_3d_progress.json --budget 60`; one body and one head retexture at 4K on the frozen UVs through
`tools/run_creature_meshy.sh` (body 01, 03, 02, 04; head 06, 08, 09, 10), 60 credits at most, release at the end, stop on HTTP 402. Correct the paint locally; do not replace it by formula colours. Traps:
- one skin colour over face, neck, chest, arms, hands and legs, with soft natural variation, no cloak-green or leather patches, no seam at the set border, no painted furrow or frown;
- scales: crisp overlapping dark leather scales with small dull-copper studs, readable at 2 m; no blurred dots; no light rim on the panel;
- gold: metallic 0, the gold painted into the base colour; boots, belt and bracers one red-brown leather; hair with strands and soft highlights;
- hood and cloak one cloth of one brightness, folds at 0.70-1.20 of the median, visible wool grain, no black dots, no clouds; lining a little darker, never black; **no green left in B or C**.

**4. Runtime GLB and review.** Export, LODs planned from LOD0 (`lod_repair_claude` chain), variants, floor audit, gait gate, parity with the master, viewer checked with `claude_shared/check_viewer.mjs`, a proposed
binding. Far levels use area-averaged maps, mean per region within 3 % of LOD0; hood, hair, panel and belt stay readable. **Brightness in the game decides.** The installed model at the camera of `before/01-close.png`
(`review/inputs/luma.py`): A in the sun: thigh Y 154 sat 0.40, hair 85 / 0.37, cloak 69, hood 81, scales 33, boot 37. Keep skin and hair there ±8 %, cloak and hood ±10 %, and lift the scales and
boots by a quarter, as they read nearly black. The lead gives exact targets per tier with stage 3 and measures again in the game.

## How to work

As in `mm6_gua_astra/BRIEF.md`: Blender 5.3.1 `/snap/bin/blender` headless through `tools/heavy.sh 16`, everything from scripts in `<P>/scripts/`, `rebuild.sh` replays the chain, causes fixed and replayed, never a
hand-patched export. Look at every review picture yourself at full size, beside the master, before you call a step done. Keep reports short: what you did, gate numbers, pictures, open problems.
