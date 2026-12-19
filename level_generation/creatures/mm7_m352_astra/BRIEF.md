# Astra brief: the MM7 human peasant man (m352), built in Blender

You are **Astra**, the 3D artist and technical artist of this project. You build a game-ready, rigged, animated and textured 3D model of MM7's human townsman
(`Peasant Human1 MaleA/B/C A/B/C`, monsters 358-366, 122 of them placed in four towns) for OpenYAMM, a Might and Magic 6-8 engine that draws skinned glTF actors. The lead (Claude) reviews your
work between stages. He is the townsman the player meets most, and the weakest: flat tunic with stained patches, shapeless legs, painted helmet of hair, crouched stance. He must look like one set
with your MM6 peasants, guard, mage, cleric and fighter.

Your folder: `level_generation/creatures/mm7_m352_astra/` (call it `<P>`). Write only inside it.

## Read first

1. `AGENTS.md`: **heavy jobs through `tools/heavy.sh`**, never kill a process you did not start, every helper you start (Chrome, server, Blender) ends on every exit path, no commits, no edits outside `<P>`.
   Other Astra sessions work in other `*_astra/` folders: read there, never write.
2. **Template projects** (`BRIEF.md`, `NOTES.md`, `lead_briefs/`, `scripts/`, `review/STAGE*_REPORT.md`): `mm6_pman_astra/` first (your male peasant: same kind of man, same route, start from his scripts),
   `mm6_cle_astra/` (man's head with **long hair** over the shoulders), `mm6_pmn2_astra/` (beard and moustache, cloth grain, **MM9 clips retargeted**), `mm6_gua_astra/` ("Gates carried over" and "How to work" of its
   brief apply here). Copy scripts into `<P>/scripts/` and adapt them. Their lead reviews list the faults found there: **each one counts as a gate here from the start.**
3. `level_generation/creatures/CLAUDE_ASTRA_BLENDER_ROUTE.md` (all "Added by" sections), `CLAUDE_HUMANOID_NPC_PLAYBOOK.md` (gates G1-G7, arm and hand gate), `CLAUDE_CREATURE_TEXTURES.md`,
   `claude_shared/TEXTURE_QUALITY_PASS.md` section 0.
4. His history, for solved problems only, **no mesh from there**: `mm7_m352_rework_codex/README.md` (installed; note the bow-legged walk a player reported: knees must track over the feet), `mm7_m352_claude/README.md`.

## Inputs

- **HD masters (design authority), `<P>/references_hd/`**, alpha = silhouette. Body A-pose `00_three_quarter`, `01_front`, `02_back`, `03_left` (camera on HIS left, he faces image-left), `04_right`; head 1254²
  `06_head_front`, `07_head_three_quarter`, `08_head_left`, `09_head_back`, `10_head_right`. **The lead's rulings in `references_hd/MASTERS_READY` overrule the pictures.**
- **Original sprites (identity authority):** `mm7_m352/native/`; enlarged: `review/inputs/native_standing.png` (front ... back), `native_actions.png` (fidget 4, hit 6, death 3 frames), `native_tiers.png` (358 ... 366).
- **The game today:** `review/inputs/before_nine.png` (358-360, 361-363, 364-366, each row right to left), `review/ingame/before_a|b|c/`, `before_fight/`, `before_look/`.
- **MM9 donors** (the user asked for MM9 as source of rig and motion before anything else): sheets with the sprite on top in `review/mm9_donors/pick_*.png`, numbers in `review/inputs/mm9_civil_strength.txt` and
  `installed_strength.txt`. Files, read only: `assets_source/worlds/mm9/models/mm9_<name>.glb`; the townsman library `mm7_m352_rework_codex/work/01_pmale.glb` ("lib": already mirrored to true right and left).

## The character

A healthy, quiet villager of about 35, lean and strong from work. **Standing height floor to crown 1.650 m in `Standing` frame 0**, so the binding scale 105.74 stays (174.4 game units).

- **Face:** masters 06-08, 10. Long oval with a broad brow, straight strong nose, brown eyes, level thick brows, closed calm mouth. **No furrow, no scowl.** Round irises (24 segments or more) partly under the upper lid, lids with
  thickness. Cheeks carry their width forward: gate the **face skin alone** 40-70 mm behind its front at cheek, mouth and jaw height (`mm6_fmp_astra/lead_briefs/LEAD_REVIEW_S4C.md`). Ears with form, half covered by hair.
- **Beard and moustache:** a short full beard, its own low volume growing out of the skin from the sideburns over the jaw to a rounded chin, bare patch under the lower lip, moustache joined to it at the mouth corners. Soft edge to
  the cheek through the texture, no plank, no step, no shards. Own region in the mask.
- **Hair:** long and heavy, combed back from a hairline without parting, behind and half over the ears, down over the shoulders to the shoulder blades. One smooth closed shell with broad, calm, rounded lock ridges that flow from the
  brow back and down; tapered uneven ends; grows out of the skin at the hairline. No helmet, no beret rim, no sawtooth, no foil, no caves. It must look like hair from the side and behind, where the old one is a smooth cap.
- **Tunic (tier colour):** one woven garment to mid thigh. Round neckline with a low stitched band and a row of small brass domes (13-15 all round); natural sloping shoulders (sprite), sleeve seam, wide sleeves to just below the elbow
  ending in a turned-up cuff with a row of brass domes above it (10-12 each), loose enough to read as cloth with the arm inside, not as a tube. Gathered at the belt with uneven folds that fade out. **Hem cut into rectangular tabs** (about 16-18
  round the body, slightly different widths and lengths, 60-70 mm deep, stitched edge, real thickness): clean cloth tabs, not torn rags.
- **Belt:** brown leather, brass domes round the back and sides, plain steel frame buckle in front, its long end folded over at his left hip and hanging to mid thigh, with holes and a pointed tip. Own two-joint chain for the strap.
- **Trousers:** warm grey-beige wool, close-fitting with a real thigh, knee, calf and ankle; a few diagonal folds at groin, knee and ankle. **The leg shape matters: the old one has tubes.** **Shoes:** plain brown ankle shoes, turned top,
  low toe box, thin sole, low heel.
- **Arms and hands:** bare forearm with real wrist, natural male hands with knuckles, thumb and little-finger pads, five separate fingers, relaxed curl. The sleeve is open: model forearm and elbow far enough inside that no camera sees an end or a hole.

**Nine looks** on one mesh (names `m352_aa` ... `m352_cc`, palettes 353-361 in that order; check every region against `native_tiers.png` and the palette files):

| Skin | Tunic | Hair | Beard | | Skin | Tunic | Hair | Beard | | Skin | Tunic | Hair | Beard |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `aa` | green | black | black | | `ba` | teal | red | brown | | `ca` | cream | dark brown | dark brown |
| `ab` | blue | black | brown | | `bb` | near black | blonde | blonde | | `cb` | grey | brown | brown |
| `ac` | dark red | red | dark red | | `bc` | dark brown | sandy | brown | | `cc` | red | white | grey |

Three recoloured regions: tunic, hair, beard. **The brows belong to the beard's region** (the old blondes and the white-haired man have black brows). Skin, trousers, leather, brass and shoes stay the same.

## Engine contract

- `export/mm7_m352_astra.glb`: one skinned body mesh node named **`M352`** plus head material set (face, beard, neck, hair), metres, facing -Y in Blender, feet on z = 0, rest = bind, 30 fps from t = 0, three LODs plus shadow LODs.
- **Skeleton: MM9's townsman, `mm9_peasantm1.glb`** (`Bip01 *` names, hierarchy, rest rotations; move the joints to your body, as your guard does with MM9's guard). His clips then play unchanged; for the other donors convert
  through world space, their rest rotations differ. Name the spine root, neck and head `B_Spine`, `B_Neck`, `B_Head` as the installed model does (the binding uses them). Drop `Finger0/01/1/11` proxies, `Ponytail`, `Bone*`. Keep three
  bones per finger, add twist and half-joint helpers, tunic skirt chains (front left/right, sides, back; tabs ride on them), strap 2, hair 3 chains of 2-3 joints (back, left, right) under the head. At most 110 joints, at most 4 influences.
- Clips, exact names: `Standing`, `Walking`, `Jog` (loops, in place), `Hit`, `Death`, `Dead`, `Fidget`. One-shots start from and return to Standing frame 0. **No attack clip, no weapon** (the sprite has none; the binding plays Walking).
- Variants through `KHR_materials_variants` on every primitive: one shared texture set plus region mask and ramps from the native palettes, separate 1K head set.
- LOD0 at most 12,000 triangles (a ceiling), LOD1 / 2 / 3 about 4,500 / 1,900 / 1,000, planned from LOD0. Domes are geometry in LOD0 and LOD1 (12-16 triangles each, no hidden bottoms), paint further away. The tabs stay readable in LOD2.
- **No install** unless a lead review allows it by name: never write to `assets_dev/` or `assets_source/`, never edit `actors.yml` or engine code. List the binding values that must change.

## Stages (stop after each with `review/STAGE<n>_REPORT.md`; the lead reviews before you go on)

**1. Model** (no rig, no textures), A-pose as 01. Body IoU 0.90 or better per view against 01-04, head 0.93 on 06/07/08/10 (hair ends may be masked below the collar; report both); 30 landmarks per head view within 2.5 % of head height; feature-line
overlays (brows, lids, lips, beard edge, ears, hairline); finger separation and length ratios; closed shells; dihedral 35° at most on skin, hair and smooth cloth; triangles by part; non-manifold, zero-area and hidden-face counts. **Arm, sleeve and tunic: no gap at the armpit in any pose; tunic
and sleeve are one welded surface.** Trials on a temporary armature, with pictures:
- arms hanging, 60° forward, straight out to both sides at shoulder height (the Hit and the Death do that) and over the head: round deltoid, whole armpit, no web, no shelf, sleeve falls from the arm, nothing to see inside but arm;
- right hand reaching the left cuff at belt height (the Fidget); elbow 110°, knee 100°;
- head turned 60° and pitched 35° up and down: face, jaw and beard turn as one rigid piece; hair slides over the shoulders without cutting into them, no hole at the nape.
- Clay: five body views, five head views, both hands (back, palm, side), shoe, belt with strap, cuff, hem tabs, 50 % overlays of every master; **`review/head_pairs.png`** (06-10, your clay beside the desaturated master); **`review/close.png`**: his head in
  perspective from 1.0 m and 1.5 m at eye height, front and 25° to both sides, beside `mm6_pman` and `mm6_cle`; `review/standing.png`: the sprite's standing pose beside `m352sa0` and `sa2`; a line-up with pman, pfem, guard, cleric and the installed
  man, each scaled to its height in game units. Ask yourself whether it is the man of the masters before you report.

**2. Rig and clips.** **Every action comes from the MM9 clips below; typed poses are forbidden, Mixamo and library clips only if you can show on him that no MM9 clip works.** Transfer pelvis travel and turn, whole spine, clavicles, neck and legs with foot locking, then fit hands and
cloth. At least 85 % of the donor's trunk travel and shoulder twist must survive, scaled by leg length; low-pass jitter, not energy.

| Clip, length | First donor | Second, or mixed in | What must come across (sprite) |
|---|---|---|---|
| `Standing` 3.0 s | `peasantm1` Standing: breath, arms, weight | `highwayman` Standing for the legs | `m352sa*`: **upright, knees nearly straight (at most 8° bent), feet hip width, toes out at most 12°**, arms hanging a little off the body. MM9 men stand in a crouch: keep their upper body, solve the legs |
| `Walking` 0.9-1.1 s | `peasantm1` Walking (38° shoulder twist; the user accepted this walk on the old body) | `guard` Walking (41°) | easy, purposeful civilian stride, support knee nearly straight and over the foot, heel strike, arms counter-swing |
| `Jog` 0.65-0.8 s | `nobleman` Running (1.0 s, 58° twist) | `peasantm1` Running (24°) | a man running for his life: lean, push-off, drive |
| `Hit` at most 0.75 s | **`nobleman` Hit** (1.03 s; arms thrown wide, trunk back), recovery shortened, not the jolt | `lib` wince2, first 0.6 s, for a deeper lean back | `m352na-nf`: both arms fly out level, chest and head bend far back, then he comes forward again |
| `Death` 1.1-1.3 s | **`highwayman` Death2** (1.1 s; folds at the blow, arms flung up, thrown on his back) | `nobleman` Death for the landing with arms wide; `dookmilitia` Death2 is the same fall, faster | `m352da-dc`: bent back with arms out, then on his back, feet up for a moment, arms spread. Let the legs come up and drop once after the back lands |
| `Dead` 1.0 s | last pose of Death, held | | flat on his back, arms spread, head towards the far side, nothing below the floor |
| `Fidget` 2.4 s | **`lib` fidget8, mirrored left to right** (a man pushing up his sleeve) | `lib` fidget1 for the look down | `m352fa-fd`: turns head and shoulders to his left, right hand takes the left cuff at belt height and tugs it, looks at it, back |

- **The engine plays a Death to its end** (the old one was squeezed into 0.6 s for nothing). It cuts a Hit at about 0.75 s.
- Audition first and second donor on his own body and keep the stronger at 4-6 m; say why. Strength table (`mm6_pmn2_astra/review/inputs/motion_strength.py`): donor, installed, yours. Yours must not be below the installed man's in any clip.
- The right hand must touch the cuff in the Fidget (gap 5 mm at most, no finger in the cloth). Wrist limits: `mm6_cle_astra/scripts/lead_wrist_gate.py`.
- Cloth: hem tabs follow the thighs (5 cm off them at most) and open in stride and fall; strap swings a little late; sleeves hang from raised arms; hair lags slightly, lies on shoulders and floor. Damped, no ringing in Standing, loops seamless.
- **Gait:** the game wanders at 1.32 and chases at 2.65 model units/s. Authored speed 1.25 for Walking (0.88-1.77 allowed) and 2.50 for Jog (1.77-3.53 allowed); check with `claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m352.glb --candidate`.
- **Gates:** arm and hand gate and half-frame contacts in every clip (joints exempt: a raised arm grows out of the shoulder); shoulders level within 1 cm in Standing; knees within 4 % of leg length of the hip-ankle line seen from the front; floor ±2 cm; no sliding foot; `claude_shared/look_check.py`
  (head set rigid on `B_Head` within 0.1 mm, hair chains excepted, twist in the neck); Death and Dead from nine eye-level views at 3, 4 and 5 m without a view into empty clothes.
- Deliver strips of every clip (12 frames, front and side; Standing and the gaits also from behind) in rows sprite / donor / installed / yours, an mp4 per clip, a turntable, the line-up.

**3. UVs and textures.** Clay close-up of head and hands first. `uv_atlas.unwrap`, `texture_quality.py` (atlas 65 % or more, stretch p90 1.5 at most, fragments 3 % at most), then frozen. Claim with `tools/creature_workspace.py claim --project <P> --identity mm7:m352_astra
--owner astra --state creature_3d_progress.json --budget 60`; one body and one head retexture (meshy-7, 4K, original UVs, PBR) through `tools/run_creature_meshy.sh` (body 01, 03, 02, 04; head 06, 08, 09, 10), 60 credits at most, release at the end, stop on HTTP 402.
Correct the paint locally, do not replace it by formula colours. Traps:
- calm painted face, no furrow, eyes clear, one skin colour over face, neck and hands, no seam at the collar; beard edge soft; hair with strands, not a black blob: black hair keeps a visible sheen and form in the game;
- **the ramps must work from black to white:** paint hair, beard and tunic so that the value range survives a white, a blonde and a near-black ramp. Check all nine, close up;
- tunic wool with visible grain (4-6 % fine grain in the game), folds at 0.70-1.20 of the median; **none of the old dark patches and stains**; tier colour on tabs, hem insides and cuff linings too, none on brass, belt or skin; brass metallic 0 with the gold painted in.

**4. Runtime GLB and review.** Export, LODs (`lod_repair_claude` chain), variants, floor audit, gait gate, reimport parity, viewer with all nine looks checked with `claude_shared/check_viewer.mjs`, proposed binding. Far levels use area-averaged maps, mean per region within 3 % of LOD0.
**Brightness in the game decides.** The lead gives targets per look from the `before` shots and measures again after the install.

## How to work

- Blender 5.3.1 `/snap/bin/blender` headless through `tools/heavy.sh 16 ... --background --factory-startup --threads 4 --python-exit-code 1`, everything from scripts in `<P>/scripts/`, `rebuild.sh` replays the chain, causes fixed and replayed, never a hand-patched export.
- **Passing numbers do not mean a good model.** Open every review picture at full size beside the master and the sprite before you call a step done, and fix what you see.
- Keep reports short: what you did, gate numbers, pictures, open problems. Keep `NOTES.md`.
