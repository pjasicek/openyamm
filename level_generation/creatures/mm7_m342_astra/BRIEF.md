# Astra brief: the MM7 human peasant woman in a laced dress (m342), built in Blender

You are **Astra**, the 3D artist and technical artist of this project. You build a game-ready, rigged, animated and textured 3D model of MM7's human village woman
(`Peasant Human1 FemaleA/B/C A/B/C`, monsters 349-357, 71 of them placed by hand on five maps, plus four named women in the World of Xeen) for OpenYAMM, a Might and Magic 6-8
engine that draws skinned glTF actors. The lead (Claude) reviews your work between stages. Today she has an odd clay-like face, stringy hair, a stiff tube of a skirt without
folds and dark stains on the cloth. She must look like one set with your MM6 peasant women (pfem, fmp), the druidess and the MM7 peasant man (`mm7_m352`).

Your folder: `level_generation/creatures/mm7_m342_astra/` (call it `<P>`). Write only inside it.

## Read first

1. `AGENTS.md`: **heavy jobs through `tools/heavy.sh`**, never kill a process you did not start, every helper you start (Chrome, server, Blender) ends on every exit path, no commits, no edits outside `<P>`.
   Other Astra sessions work in other `*_astra/` folders: read there, never write.
2. **Template projects** (`BRIEF.md`, `NOTES.md`, `lead_briefs/`, `scripts/`, `review/STAGE*_REPORT.md`):
   - `mm6_pfem_astra/` first: **your peasant woman** (bare face and shoulders, hair shell, bodice, long skirt, civilian clips). Start from her scripts.
   - `mm7_m352_astra/`: the MM7 man. Same world, **nine looks on one mesh**, an MM9 skeleton with its clips retargeted, ramps from the MM7 ACT palettes, the in-game candidate test
     (`review/inputs/test_candidate.sh`).
   - `mm6_dru1_astra/`: modelled cloth folds, bodice and chest, the pfem face transplant, thin cloth edges without dark dots.
   - `mm6_fmp_astra/`: a woman's face that the user rejected first (`lead_briefs/LEAD_REVIEW_S4C.md`: measure the face skin alone).
   Copy scripts into `<P>/scripts/` and adapt them. Their lead reviews list the faults found there: **each one counts as a gate here from the start.**
3. `level_generation/creatures/CLAUDE_ASTRA_BLENDER_ROUTE.md` (all "Added by" sections), `CLAUDE_HUMANOID_NPC_PLAYBOOK.md` (gates G1-G7, arm and hand gate), `CLAUDE_CREATURE_TEXTURES.md`,
   `claude_shared/TEXTURE_QUALITY_PASS.md` section 0.
4. Her history, for solved problems and the user's word only, **no mesh from there**: `mm7_m342_rework_codex/README.md` (installed), `mm7_m342_texpass_claude/README.md` (the user on 2026-11-01:
   faces seamless, one skin tone across face, neck and hands in every look, hair not flat or smeared, eyes not blocky), `mm7_m342_claude/README.md` (the user on 2026-10-20: feet on the floor, a
   natural walk, not "walks very funny").

## Inputs

- **HD masters (design authority), `<P>/references_hd/`**, alpha = silhouette. Body A-pose `00_three_quarter`, `01_front`, `02_back`, `03_left` (camera on HER left, she faces image-left), `04_right`;
  head 1254² `06_head_front`, `07_head_three_quarter`, `08_head_left` (mirror of 10), `09_head_back`, `10_head_right`. **The lead's rulings in `references_hd/MASTERS_READY` overrule the pictures**
  (hair volume, hoop size, back lacing, dagger).
- **Original sprites (identity authority):** `mm7_m342/native/`; enlarged in `<P>/review/inputs/`: `native_standing.png` (front ... back), `native_actions.png` (fidget 4, death 4 + corpse, hit 6 frames
  front and side), `native_walk.png`, `native_tiers_grid.png` (349 ... 357, each front, side, back).
- **The game today:** `review/inputs/before_nine.png` and `before_faces.png` (in each row the ids stand right to left: 349-351, 352-354, 355-357), `review/ingame/before_a|b|c/`, `before_fight/`,
  `before_look/`, `before_lod2/`. Brightness in the game: `review/inputs/luma_before.txt` (`review/inputs/luma.py <run>` repeats it on a new run).
- **MM9 donors** (the user wants MM9 as the source of rig and motion before anything else): sheets with the sprite on top in `review/mm9_donors/pick_hit.png`, `pick_death.png`, `pick_fidget.png`,
  `pick_gait.png`; numbers in `review/inputs/mm9_female_strength.txt` and `installed_strength.txt`. Files, read only: `assets_source/worlds/mm9/models/mm9_<name>.glb` and the female library
  `mm9_peasantf8_claude/source/mm9_lib/pfemale.glb` ("pf").
- The installed model, read only: `assets_source/worlds/mm7/models/mm7_m342.glb`.

## The character

A sturdy, handsome village woman of about 30, upright and calm. **Standing height floor to crown: measure the installed model's `Standing` frame 0 and match it within 1 %** (about 1.70 m;
the binding scale 102.77 stays).

- **Face:** masters 06-08, 10. Oval face with a real jaw and chin, grey-blue eyes, strong level brows, straight nose, full closed lips, calm and serious. **No smile, no frown, no doll.** Round irises
  (24 segments or more) partly under the upper lid, lids with thickness. Cheeks carry their width forward: gate the **face skin alone** 40-70 mm behind its front at cheek, mouth and jaw height
  (`mm6_fmp_astra/lead_briefs/LEAD_REVIEW_S4C.md`). Ears with form, the lobes free for the hoops. Start from pfem's head scripts and topology and make her **another woman** (longer face, stronger
  brows and jaw, fuller lips). If the face still looks like a doll after two lead rounds, transplant pfem's face as the druidess did.
- **Earrings:** gold hoops (MASTERS_READY 2), own closed shells, 100 % head bone, metallic 0 with the gold painted in.
- **Hair:** long, thick, wavy, centre-parted, behind the ears and shoulders down to mid-back in a tapered V (sprite `m342sa4`), a few locks just touching the collarbones. One smooth closed shell
  with broad, rounded, uneven wave ridges, 1,600-2,400 triangles, adjacent-face dihedral 35° at most; uneven tapered ends; grows out of the skin at the hairline. No helmet, no beret rim, no
  sawtooth, no foil, no caves, no stringy cards. It must read as heavy wavy hair from the side, from behind and **from 35° above**.
- **Chemise (white, fixed):** bare shoulders and upper chest; a gathered frill along the square neckline above the bodice; puffed sleeves from below the shoulder to just below the elbow, gathered
  into a frilled cuff. Sleeves are full but read as cloth over an arm, with soft lengthwise folds (the sprite's white stripes).
- **Bodice (tier colour):** fitted, with straps over the shoulders, square neckline, **eight pairs of gold grommets with a crossed cord in front, and back lacing from the waist to the shoulder
  blades** (MASTERS_READY 3). Real bust and waist: the druidess's flat chest was sent back. The **upper-arm bands** (tier colour) sit round the upper arms below the shoulder, off-shoulder.
- **Overskirt (tier colour):** from the waist to about 10 cm above the floor, **open in front** from the belt down (a slit that widens to about 25 cm at the hem, as master 01), full and heavy.
  **Model the folds**: 12-16 uneven, diagonal-to-vertical folds, 15-25 mm deep at the hip, 35-50 mm at the hem, a slightly wavy hem, real thickness at the hem and along the slit (a turned edge,
  one flat dye patch on the narrow return, as the druidess's lesson). No rings, no tube, no stamped pattern, no dark stains.
- **Petticoat (white, fixed):** shows in the slit and 8-12 cm below the overskirt all round, with a ruffled hem. Inside and under it, stockinged legs to the hip, modelled fully: nobody sees
  into empty clothes in the Death and on the corpse.
- **Belt and dagger:** MASTERS_READY 5. Belt rigid on the pelvis; dagger rigid on its own joint under the pelvis or a thigh-follow helper, so it swings slightly and never cuts the skirt.
- **Arms and hands:** bare forearm with a real wrist, natural female hands with knuckles, thumb and little-finger pads, five separate fingers, relaxed curl; skin continuous with the chest under
  the sleeves (no ends or holes visible from any camera).
- **Shoes:** black leather ankle shoes, low heel, thin sole, turned top.

**Nine looks** on one mesh (names `m342_aa` ... `m342_cc`, palettes `assets_dev/worlds/mm7/textures/pal343.act` ... `pal351.act` in that order; check every region against `native_tiers_grid.png`):

| Skin | Dress | Hair | | Skin | Dress | Hair | | Skin | Dress | Hair |
|---|---|---|---|---|---|---|---|---|---|---|
| `aa` | green | dark brown | | `ba` | red | black | | `ca` | khaki | dark red |
| `ab` | yellow-olive | ginger | | `bb` | blue | pale blonde | | `cb` | white | grey |
| `ac` | brown | golden blonde | | `bc` | purple | white | | `cc` | black | ash blonde |

Two recoloured regions: **dress** (bodice, upper-arm bands, overskirt, its hem return and inside) and **hair**. **The brows follow the hair's ramp at about 60 % of its value**, so the white-haired
and blonde women do not get black brows and the black-haired one keeps dark brows. Skin, chemise, petticoat, lacing, grommets, belt, dagger, earrings and shoes stay the same in every look.
Note `cb` (white dress) and `cc` (black dress): the dress paint must keep its folds from black to white.

## Engine contract (the installed model, keep it a drop-in)

- `export/mm7_m342_astra.glb`: one skinned body mesh node named **`M342`** plus the head material set, metres, facing −Y in Blender, feet on z = 0, rest = bind, 30 fps from t = 0, three LODs plus
  shadow LODs (`M342_LOD1`, ... `M342_Shadow`, `M342_LOD1_Shadow` as installed).
- **Skeleton: MM9's peasant woman, `mm9_peasantf1.glb`** (`FHP *` names, hierarchy, rest rotations, its skirt chains `xfr*`, `xrt*`, `xbk*` and their `_a` partners), as the installed model.
  Move the joints to your body. The binding uses `FHP Spine1`, `FHP Neck`, `FHP Head`. Keep three bones per finger, add twist and half-joint helpers, hair 3 chains of 2-3 joints under the head
  and a dagger joint. **At most 116 joints** (the installed one has 111; the skirt chains are the reason), at most 4 influences. Clips of `peasantf1`/`pf` play on it directly; other donors convert
  through world space.
- Clips, exact names and the binding roles: `Standing` (standing, cast), `Walk2` (walking), `Walking` (attack_melee and attack_ranged: **the same motion as Walk2**, the sprite has no attack),
  `Jog` (run), `Hit`, `Death`, `Dead`, `Fidget`. Loops in place. One-shots start from and return to Standing frame 0. **No attack clip, no weapon in the hand.**
- Variants through `KHR_materials_variants` on every primitive: one shared texture set plus region mask and ramps from the native palettes; separate 1K head set.
- LOD0 at most 12,000 triangles (a ceiling: reduce until it shows). LOD1 / 2 / 3 about 5,200 / 2,400 / 1,250 to start (a wide skirt and long hair need more than the house 4,500 / 1,900 /
  1,000); **try three counts per far level at the true switch size** (450 / 180 / 72 px, seven poses) as the swordsman did, cut the face separately, and check each level's face beside LOD0.
  Grommets and the buckle are geometry in LOD0 and LOD1 (no hidden bottoms), paint further away. The petticoat hem and slit stay readable in LOD3.
- **No install** unless a lead review allows it by name: never write to `assets_dev/` or `assets_source/`, never edit `actors.yml` or engine code. List the binding values that must change.

## Stages (stop after each with `review/STAGE<n>_REPORT.md`; the lead reviews before you go on)

**1. Model** (no rig, no textures), A-pose as 01. Body IoU 0.90 or better per view against 01-04, head 0.93 on 06/07/08/10 (hair below the shoulders may be masked; report both); 30 landmarks per
head view within 2.5 % of head height; feature-line overlays (brows, lids, lips, ears, hairline, hoops); face-skin cuts (above); finger separation and length ratios; closed shells; dihedral 35° at most
on skin, hair and smooth cloth; triangles by part; non-manifold, zero-area and hidden-face counts. **Shoulder, sleeve and bodice: no gap at the armpit in any pose; the chemise sleeve grows out of
the bare shoulder as one welded surface.** Trials on a temporary armature, with pictures:
- arms hanging, 60° forward, straight out to both sides at shoulder height and over the head (the Hit and the Death do that): round shoulder, whole armpit, no web, no shelf, the puffed sleeve
  stays a sleeve, the upper-arm band stays on the arm;
- both hands together in front at belt height (the Fidget); elbow 110°; a leg stepping 45° forward and 35° back inside the skirt (folds follow, no leg through), knees raised 70° as in the fall;
- head turned 60° and pitched 35° up and down: face, jaw, ears and hoops turn as one rigid piece; hair slides over the shoulders without cutting into them, no hole at the nape.
- Clay: five body views, five head views, both hands (back, palm, side), shoe, belt with dagger, bodice front and back lacing close-up, sleeve and cuff, hem and slit, 50 % overlays of every master;
  **`review/head_pairs.png`** (06-10, your clay beside the desaturated master); **`review/close.png`**: her head in perspective from 1.0 m and 1.5 m at eye height and from 35° above, front and 25°
  to both sides, beside `mm6_pfem`, `mm6_dru1` and `mm7_m352`; `review/standing.png`: the sprite's standing pose beside `m342sa0` and `sa2`; a line-up with pfem, fmp, dru1, the MM7 man
  `mm7_m352` and the installed m342, each scaled to its height in game units. Ask yourself whether it is the woman of the masters before you report.

**2. Rig and clips.** **Every action comes from the MM9 clips below; typed poses are forbidden. Mixamo and library clips only if you can show on her that no MM9 clip works.** Transfer pelvis
travel and turn, whole spine, clavicles, neck and legs with foot locking, then fit hands, skirt and hair. At least 85 % of the donor's trunk travel and shoulder twist must survive, scaled by leg
length; low-pass jitter, not energy. ("hof" = `mm9_peasanthof1.glb`, Bip01 rig; "pf" = the female library; `peasantf1` = the skeleton's own clips.)

| Clip, length | First donor | Second, or mixed in | What must come across (sprite) |
|---|---|---|---|
| `Standing` 2.5 s | `peasantf1` Standing (= pf stand1) | hof Standing for a breath in the chest | `m342sa*`: upright, knees nearly straight, feet hip width, arms hanging a little off the skirt, hands not in the skirt |
| `Walk2` = `Walking` 0.9-1.1 s | `peasantf1` Walking (= pf Walk, 29° shoulder twist) | hof Walking (22°, longer stride) | easy upright stride, support knee nearly straight and over the foot (knees track over the feet), heel strike, arms counter-swing, skirt swings with the legs |
| `Jog` 0.6-0.8 s | **hof Running** (0.6 s, hands 7 m/s) | ebora Running (0.7 s, 35°) | a woman running for her life: lean, push-off, drive, the hem lifting to show the shoes. The installed Jog (pf run, 17°) is too weak |
| `Hit` at most 0.75 s | **hof Hit** (2.7 s: both arms flung out level, trunk back): keep the jolt and the arms-out beat, shorten the recovery | pf Wince2 for a deeper lean back | `m342na-nf`: arms fly out wide (one higher), chest and head bend back, then she comes forward again |
| `Death` 1.5-1.9 s | **hof Death** (1.5 s: knees buckle, arms up, thrown on her back) | pf Die1 (the installed fall, 1.87 s) | `m342da-dd`: bent back with arms up, then on her back, legs up for a moment with the skirt falling over them, arms spread |
| `Dead` 1.0 s | last pose of Death, held | | flat on her back, arms spread, skirt lying on the legs, nothing below the floor, no view into empty clothes |
| `Fidget` 2.5-3.0 s | **hof Fidget** (hands brought together in front at the waist, wringing) | pf Fidget3 (the installed one) | `m342fa-fd`: head bowed, both hands together at the belt, fiddling, then back |

- **The engine plays a Death to its end** and cuts a Hit at about 0.75 s.
- Audition first and second donor on her own body and keep the stronger at 4-6 m; say why. Strength table (`mm6_pmn2_astra/review/inputs/motion_strength.py`, the FHP names as in
  `review/inputs/mm9_female_scan.py`): donor, installed, yours. Yours must not be below the installed woman's in any clip.
- Hands in the Fidget touch without fingers through fingers (gap 5 mm at most). Wrist limits: `mm6_cle_astra/scripts/lead_wrist_gate.py`. One-frame jumps: `mm6_nobl_astra/review/inputs/lead_jumps.py`.
  Feet: `mm7_m426_astra/review/inputs/lead_feet_probe.py` (no tiptoe in Standing, Fidget or Hit).
- Cloth: overskirt and petticoat follow the legs (no leg through, at most 5 cm off the thighs in the gaits), the slit opens with the stride and shows the petticoat; skirts settle over the legs in
  the fall; sleeves keep their puff with raised arms; hair lags slightly and lies on the shoulders and the floor; the dagger swings a little late. Damped, no ringing in Standing, loops seamless.
- **Gait:** the game wanders at 1.36 and chases at 2.72 model units/s. Authored speed 1.28 for Walk2/Walking (0.91-1.82 allowed) and 2.57 for Jog (1.82-3.63 allowed); check with
  `claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m342.glb --candidate <glb>`.
- **Gates:** arm and hand gate and half-frame contacts in every clip (joints exempt: a raised arm grows out of the shoulder); shoulders level within 1 cm in Standing; knees within 4 % of leg length
  of the hip-ankle line seen from the front; floor ±2 cm; no sliding foot; `claude_shared/look_check.py` (head set rigid on `FHP Head` within 0.1 mm, hair chains excepted, twist in the neck; the
  binding allows 60° / 35°: lower it only if the hair or the neckline creases, and say so); Death and Dead from nine eye-level views at 3, 4 and 5 m without a view into empty clothes.
- Deliver strips of every clip (12 frames, front and side; Standing and the gaits also from behind) in rows sprite / donor / installed / yours, an mp4 per clip, a turntable, the line-up.

**3. UVs and textures.** Clay close-up of head, hair and hands first. `uv_atlas.unwrap`, `texture_quality.py` (atlas 65 % or more, stretch p90 1.5 at most, fragments 3 % at most), then frozen. Claim
with `tools/creature_workspace.py claim --project <P> --identity mm7:m342_astra --owner astra --state creature_3d_progress.json --budget 60`; one body and one head retexture (meshy-7, 4K, original
UVs, PBR) through `tools/run_creature_meshy.sh` (body 01, 03, 02, 04; head 06, 08, 09, 10), 60 credits at most, release at the end, stop on HTTP 402. Correct the paint locally, do not replace it by
formula colours. Traps:
- calm painted face, no furrow, no scowl at 60-80 px (judge every look at 70 px beside the master, as the MM7 man), eyes clear, one skin colour over face, neck, chest, arms and hands, no seam at
  the head set's border; lips natural, not glossy; hair with strands and form in every look, not a blob: black hair keeps a visible sheen and form in the game, white hair keeps shading;
- **the ramps must work from black to white:** paint hair and dress so that the value range survives white, pale blonde and near-black ramps. Check all nine, close up;
- dress wool with visible grain (4-8 % fine grain in the game), folds at 0.70-1.20 of the median; **no dark patches or stains**; tier colour on bands, slit edge, hem return and inside too, none on
  lacing, grommets, chemise, belt or skin; gold metallic 0 with the gold painted in (grommets, buckle, dagger fittings, hoops); white linen not blue-grey, with soft fold shading.

**4. Runtime GLB and review.** Export, LODs, variants, floor audit, gait gate, reimport parity, viewer with all nine looks checked with `claude_shared/check_viewer.mjs`, proposed binding. Far levels use
area-averaged maps, mean per region within 3 % of LOD0. **Brightness in the game decides**: measure your candidate with your own copy of `mm7_m352_astra/review/inputs/test_candidate.sh` (cooked into
a hard-linked copy of `assets_dev` under `output/`, never into `assets_dev`) and `review/inputs/luma.py`. Targets per look from `luma_before.txt`: dress (skirt box) within ±10 % of the old luma and
±0.08 saturation; sleeve 175-205; cheek 110-125 luma with saturation 0.38-0.46 and hue 18-23°; hair hue and value as the native tier (the old hair readings are noisy).

## How to work

- Blender 5.3.1 `/snap/bin/blender` headless through `tools/heavy.sh 16 ... --background --factory-startup --threads 4 --python-exit-code 1`, everything from scripts in `<P>/scripts/`, `rebuild.sh`
  replays the chain, causes fixed and replayed, never a hand-patched export.
- **Passing numbers do not mean a good model.** Open every review picture at full size beside the master and the sprite before you call a step done, and fix what you see.
- Keep reports short: what you did, gate numbers, pictures, open problems. Keep `NOTES.md`.
