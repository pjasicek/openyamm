# Astra brief: the MM7 human peasant woman with veil (m372), built in Blender

You are **Astra**, the 3D artist and technical artist of this project. You build a game-ready, rigged, animated and textured 3D model of MM7's veiled townswoman
(`Peasant Human2 FemaleA/B/C A/B/C`, monsters 376-384, 40 placed by hand on three maps, and Xeen's Princess Sheewana) for OpenYAMM, a Might and Magic 6-8 engine that draws skinned
glTF actors. The lead (Claude) reviews your work between stages. Today she is a plain mask of a face in a simple gown: flat veil, painted fringe, stiff sleeves. **In this character the face
does all the work**: the veil frames it and almost nothing else of her body shows. She must look like one set with your MM6 peasants, guard, mage, cleric, druidess and the MM7 peasant man.

**Binding from the user (earlier rounds of this model):** a smeared, low-frequency texture on her was rejected. **Sharp face, sharp cloth.**

Your folder: `level_generation/creatures/mm7_m372_astra/` (call it `<P>`). Write only inside it.

## Read first

1. `AGENTS.md`: **heavy jobs through `tools/heavy.sh`**, never kill a process you did not start, every helper you start (Chrome, server, Blender) ends on every exit path, no commits, no edits outside `<P>`.
   Other Astra sessions work in other `*_astra/` folders: read there, never write.
2. **Template projects** (`BRIEF.md`, `NOTES.md`, `lead_briefs/`, `scripts/`, `review/STAGE*_REPORT.md`): **`mm6_pfem_astra/` first** (your peasant woman: face, long dress, MM9 female clips; start from her scripts),
   `mm6_dru1_astra/` (a woman's face made from pfem's, elbows, chest, far faces), `mm7_m352_astra/` (the MM7 man of the same towns: nine looks on one mesh, face at game distance, brows, `test_candidate.sh`),
   `mm6_cle_astra/` (wide sleeves, wrist gate), `mm7_m426_astra/` (MM7 woman in a gown: head height, feet in actions, far LODs by pictures). Copy scripts into `<P>/scripts/` and adapt them.
   Their lead reviews list the faults found there: **each one counts as a gate here from the start.**
3. `level_generation/creatures/CLAUDE_ASTRA_BLENDER_ROUTE.md` (all "Added by" sections), `CLAUDE_HUMANOID_NPC_PLAYBOOK.md` (gates G1-G7, arm and hand gate), `CLAUDE_CREATURE_TEXTURES.md`,
   `claude_shared/TEXTURE_QUALITY_PASS.md` section 0, `level_generation/GAME_ASSET_MODELLING_GUIDELINES.md`.
4. Her history, for solved problems only, **no mesh from there**: `mm7_m372_rework_codex/README.md` (installed: MM9 female library clips, Jog foot fixes), `mm7_m372_texpass_claude/README.md`
   (procedural eyes, mouth slit, nostrils; the robe bulge at the hips from hands pushing the skirt chains), `mm7_m372_claude/README.md` ("in the air", "walks very funny": the shoes rode the hem chains).

## Inputs

- **HD masters (design authority), `<P>/references_hd/`**, alpha = silhouette. Body A-pose `00_three_quarter`, `01_front`, `02_back`, `03_left` (camera on HER left, she faces image-left), `04_right`; head 1254²
  `06_head_front`, `07_head_three_quarter`, `08_head_left` (mirror of 10), `09_head_back`, `10_head_right`. **The lead's rulings in `references_hd/MASTERS_READY` overrule the pictures.**
- **Original sprites (identity authority):** `mm7_m372/native/`; enlarged: `review/inputs/native_standing.png` (sa0 front ... sa4 back), `native_actions.png` (fidget, death, hit, walk; the bitmap's own
  green palette), `native_tiers.png` and `native_tier_heads.png` (the six palettes 373-378 in look order). `review/inputs/native_sheets.py` makes them from the archived bitmaps and `.act` palettes.
- **The game today:** `review/ingame/before_a/` (376-378, standing right to left), `before_b/` (379-381), `before_fight/`, `before_look/`; numbers in `review/inputs/luma_before.txt` (`review/inputs/luma.py`).
- **The installed model** (`work/before_install/mm7_m372.glb`, read only): its binding is the contract below; measure its Standing frame 0 crown height in game units (scale 102.9) as your height target.
- **MM9 donors**, read only: `assets_source/worlds/mm9/models/mm9_peasantf1.glb` (the MM9 townswoman; f1-f8 share one library: Standing, Walking, Running, Fidget, Talk, Conv1, Conv3, Hit, Death,
  Cower, Dead), `mm9_ebora.glb`, `mm9_nobleman.glb`, `mm9_evilsorcerer.glb`; pfem's source of the same library with skirt and ponytail chains: `mm9_peasantf8_claude/source/mm9_lib/pfemale.glb`.

## The character

A calm, upright townswoman of about 35, slim, in a long woollen gown, a veil framing her face. **Height:** the installed model's Standing crown height within 1.5 % (measure and report it), so the binding
scale 102.9 stays. Stand her beside pfem, the druidess and the MM7 man in every line-up.

- **Face (the most important part):** masters 06, 07, 08, 10. Oval face, a little long, defined cheekbones, straight nose, firm but feminine jaw and chin, grey-green eyes, level natural brows, closed calm
  mouth with full red lips. **No frown, no worry, no forehead lines, no creases between the brows.** Round irises (24 segments or more) partly under the upper lid, lids with thickness, a real lash line, nostrils,
  philtrum, a mouth corner that turns in. Cheeks carry their width forward: gate the **face skin alone** 40-70 mm behind its front at cheek, mouth and jaw height, pupil distance as the unit
  (`mm6_fmp_astra/lead_briefs/LEAD_REVIEW_S4C.md`, route guide "Added by the druidess").
  **Start from pfem's accepted head** (`mm6_pfem_astra/work/`, her mesh, lids, eyes and mouth construction; the druidess did the same in `mm6_dru1_astra/`) and make it this woman with broad changes:
  longer face, higher and more defined cheekbones, narrower chin, straight longer nose, fuller lower lip, grey-green eyes, older by a few years in the form, not by lines. She must not read as pfem's sister.
  The ears are under the veil: no ear geometry needed beyond what holds the form.
- **Hair:** a straight fringe to just above the brows and smooth side hair to the jaw inside the veil's opening (masters), under a thin gold circlet with a small bead in the middle of the forehead.
  One smooth closed shell with fine lock ridges, growing out of the skin at the hairline; nothing of the hair behind the veil (cap only as deep as the veil hides). Hair region in the mask (tier colour).
- **Veil:** one woollen cloth with real thickness: a hood over the head, the face opening edged with a roll and **a row of dark beads** (about 22-26, gold spacers between them, as 06/07), a soft cowl round
  the neck and over the shoulders, ending at the back in a rounded point at the shoulder blades (sprite sa4). Folds modelled, not painted: three to four calm, uneven cowl folds at the front, a few long folds down the back.
  Pale tier colour (veil region), the same region as the sleeve linings.
- **Gown (tier colour):** fitted bodice with princess seams and a real bust, waist and hip (not a tube), a round neckline with **a necklace row of dark beads** (about 28-34) lying on the skin and cloth, and a long skirt
  to the floor that flares into a bell with **modelled folds** (8-12 round the hem, uneven depth, deeper at the back), plain even hem with thickness, toes of the shoes showing in front.
- **Sleeves:** fitted to the elbow, then trumpet sleeves: a wide bell from the forearm, long point to about knee height in Standing, **pale lining** (veil region) showing at the opening, real cloth thickness at the
  rim. The arm inside: forearm and wrist modelled far enough up that no camera sees an end, a hole or the inside of the sleeve as a void. Sleeve and bodice one welded surface at the shoulder.
- **Belt:** a braided gold cord round the waist, a gold ring with **a blue stone** on HER right hip, two cord ends hanging from it to mid thigh with gold ball tassels. Own two-joint chain for the cord ends.
  Gold metallic 0 with the gold painted in (route guide, cleric).
- **Hands:** slender, natural woman's hands: knuckles, thumb and little-finger pads, nails, five separate fingers, a relaxed curl.
- **Legs and shoes:** whole legs under the gown (the clips need them; the gown must never show them as stumps). Soft brown leather shoes with a thin sole and a low heel.

**Six looks** on one mesh (names `m372_aa` ... `m372_bc`, palettes 373-378 in that order; descriptors 382-384 reuse `ba`, `bb`, `bc`, so six looks cover all nine monsters). Measure each region from
`native_tiers.png` and the palette files:

| Skin | Monsters | Gown | Veil and sleeve lining | Hair | | Skin | Monsters | Gown | Veil and sleeve lining | Hair |
|---|---|---|---|---|---|---|---|---|---|---|
| `aa` | 376 | green | pale green | auburn (mauve red) | | `ba` | 379, 382 | green | pale green | blonde |
| `ab` | 377 | blue | pale blue | blonde | | `bb` | 380, 383 | blue | pale blue | auburn |
| `ac` | 378 | red | peach | brown | | `bc` | 381, 384 | red | peach | blonde |

Three recoloured regions: gown, veil (with the sleeve linings), hair. Check the beads: if their native pixels change with the palette, they get a fourth region; otherwise they stay dark green with gold
spacers. Skin, eyes, lips, gold, blue stone and shoes stay the same in every look. Brows stay a natural brown that suits all three hair colours (the blondes darker than their hair, never black bars).

## Engine contract (the installed binding; keep it so the install is a drop-in)

- `export/mm7_m372_astra.glb`: one skinned body mesh node named **`M372`** plus head material set, metres, facing -Y in Blender, feet on z = 0, rest = bind, 30 fps from t = 0, three LODs plus shadow LODs.
- **Skeleton:** the MM9 townswoman's (`mm9_peasantf1.glb` / pfem's `pfemale.glb`, `FHP *` names and rest rotations; move the joints to your body, as pfem did), so her clips play unchanged. Name the
  upper-body root, neck and head **`B_Spine`, `B_Neck`, `B_Head`** (the binding uses them). Add the thighs if the donor lacks them, three bones per finger, twist and half-joint helpers, skirt chains
  (front, sides, back; at least three joints each), sleeve chains (one per sleeve point, two joints), veil chain at the back (two joints), cord ends (two joints). Drop finger proxies, ponytail and `Bone*`.
  At most 110 joints, at most 4 influences.
- **Clips, exact names and the binding's roles:** `Standing` (standing, cast), `Walk2` (walking), `Walking` (attack_melee, attack_ranged: the same walk, or a civilian shooing walk if you can show it reads
  better), `Jog` (run), `Hit`, `Fidget`, `Death`, `Dead`. Loops in place; one-shots start from and return to Standing frame 0. No weapon, no attack clip. Installed durations: Standing 2.5, Walk2 1.0,
  Walking 1.0, Jog 0.766, Hit 0.875, Fidget 3.033, Death 1.866, Dead 1.0 s; change one only with a reason.
- **Look limits** in the binding are 60° yaw and 35° pitch on `B_Neck`/`B_Head`; the veil and its cowl must allow them, or propose lower limits from `claude_shared/look_check.py` pictures.
- Variants through `KHR_materials_variants` on every primitive: one shared texture set plus region mask and ramps from the native palettes, separate 1K head set (face, hair, circlet, face-edge beads).
- LOD0 at most 12,000 triangles (a ceiling; the installed one has 8,664), LOD1 / 2 / 3 about 4,500 / 1,900 / 1,000, planned from LOD0, the face cut separately (route guide, swordsman and Warlock).
  Beads are geometry in LOD0 and LOD1 (8-16 triangles each, no hidden bottoms), paint further away.
- **No install** unless a lead review allows it by name: never write to `assets_dev/` or `assets_source/`, never edit `actors.yml` or engine code. List the binding values that must change.

## Stages (stop after each with `review/STAGE<n>_REPORT.md`; the lead reviews before you go on)

**1. Model** (no rig, no textures), A-pose as 01. Body IoU 0.90 or better per view against 01-04, head 0.93 on 06/07/08/10 (veil included; report the face opening alone too); 30 landmarks per head view
within 2.5 % of head height; feature-line overlays (brows, lids, lips, hairline, circlet, veil opening, bead row); finger separation and length ratios; closed shells; dihedral 35° at most on skin, hair and smooth
cloth; triangles by part; non-manifold, zero-area and hidden-face counts; head height (crown to chin) and neck (chin to collar) as shares of the body against master and sprite (route guide, Warlock).
Trials on a temporary armature, with pictures:
- arms hanging, 60° forward, straight out to both sides at shoulder height (the Hit and the Death do that) and over the head: round shoulder, whole armpit, no web, no shelf; the trumpet sleeve falls from the
  arm, its lining shows, nothing to see inside but arm;
- hands on the hips (the Fidget), elbow 110°, knee 100° and a long stride under the skirt: no leg through the gown;
- head turned 60° and pitched 35° up and down: face, jaw and hair turn as one rigid piece with the hood; the cowl and neck stay whole, no hole between veil and gown, no chin through the cowl.
- Clay: five body views, five head views, both hands (back, palm, side), shoe, belt clasp with cord ends, sleeve opening, hem, 50 % overlays of every master; **`review/head_pairs.png`** (06-10, your clay beside the
  desaturated master); **`review/close.png`**: her head in perspective from 1.0 m and 1.5 m at eye height, front and 25° to both sides, beside pfem's and the druidess's heads; `review/standing.png`: the sprite's standing pose
  beside `m372sa0` and `sa2`; a line-up with pfem, the druidess, the MM7 man (`mm7_m352_astra/export/`), the guard and the installed woman, each scaled to its height in game units.
  Ask yourself whether it is the woman of the masters before you report.

**2. Rig and clips.** **Every action comes from a captured clip; typed poses are forbidden.** Render `review/s2/donors.png` first: sprite, donor and her, at least eight frames, for every clip. Transfer pelvis
travel and turn, the whole spine, clavicles, neck and legs with foot locking, then fit hands and cloth. At least 85 % of the donor's trunk travel and shoulder twist must survive; low-pass jitter, not energy.

| Clip | First donor | Audition beside it | What must come across (sprite) |
|---|---|---|---|
| `Standing` 2.5 s | `peasantf1` Standing | pfem's Standing | `m372sa*`: upright, feet close, knees nearly straight, arms hanging beside the thighs, sleeves hanging still |
| `Walk2` and `Walking` 1.0 s | `peasantf1` Walking | `ebora` Walking | `m372wa-wh`: calm, upright, the gown pushed by the knees, sleeves swinging a little late; no hip sway beyond 3 cm, no high-heel feet |
| `Jog` 0.77 s | `peasantf1` Running | `ebora` Running | a woman running away: lean, push-off, the skirt lifted by the knees, sleeves streaming |
| `Hit` at most 0.9 s | `peasantf1` Hit, shortened | `nobleman` Hit (arms thrown wide) | `m372na-ng`: folds forward with a hand at the belly, then the arms fly out, head and chest back, and she comes forward again |
| `Fidget` about 3 s | the donor whose motion is closest to the sprite: audition `peasantf1` Fidget, Talk, Conv1 and `ebora` Fidget2 | | `m372fa-fc`: the hands go to the hips (left first), she shifts her weight and looks aside, then back |
| `Death` 1.6-1.9 s | `peasantf1` Death | `ebora` Death | `m372da-dd`: thrown back with both arms flung up, lands on her back, the gown settling over the legs |
| `Dead` 1.0 s | last pose of Death, held | | on her back, arms out, the gown lying on the legs, nothing below the floor, **no view into empty clothes** |

- Strength table (`mm6_pmn2_astra/review/inputs/motion_strength.py`): donor, installed, yours; yours must not be below the installed woman's in any clip. Joins: `mm6_nobl_astra/review/inputs/lead_jumps.py`.
  Feet in every clip, not only the walks: `mm7_m426_astra/review/inputs/lead_feet_probe.py`. Wrists: `mm6_cle_astra/scripts/lead_wrist_gate.py`.
- Cloth: the skirt follows the legs (no knee or shoe through it, at most 5 cm off the leg in a stride), opens in Jog and lies down in Death and Dead; **hands and sleeves never push the skirt chains out**
  (the old robe bulged at the hips for that reason); sleeve points hang from raised arms and lag a little; the veil's back point and the cord ends swing a little late. Damped, no ringing in Standing, loops seamless.
- **Gait:** the game wanders at 140 and flees at 280 game units/s (1.36 and 2.72 m/s at scale 102.9). Check with
  `claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m372.glb --candidate <your export>`.
- **Gates:** arm and hand gate and half-frame contacts in every clip (joints exempt: a raised arm grows out of the shoulder); shoulders level within 1 cm in Standing; floor ±2 cm; no sliding foot;
  `claude_shared/look_check.py` (face, hair, circlet, beads of the opening and hood front rigid on `B_Head` within 0.1 mm, the twist in the neck and cowl); Death and Dead from nine eye-level views at 3, 4 and 5 m.
- Deliver strips of every clip (12 frames, front and side; Standing and the gaits also from behind) in rows sprite / donor / installed / yours, an mp4 per clip, a turntable, the line-up.

**3. UVs and textures.** Clay close-up of head and hands first. `uv_atlas.unwrap`, `texture_quality.py` (atlas 65 % or more, stretch p90 1.5 at most, fragments 3 % at most), then frozen. The face gets the densest
texels of the head set. Claim with `tools/creature_workspace.py claim --project <P> --identity mm7:m372_astra --owner astra --state creature_3d_progress.json --budget 60`; one body and one head retexture
(meshy-7, 4K, original UVs, PBR) through `tools/run_creature_meshy.sh` (body 01, 03, 02, 04; head 06, 08, 09, 10), 60 credits at most, release at the end, stop on HTTP 402.
Correct the paint locally, do not replace it by formula colours. Traps:
- **sharp face and sharp cloth** (the user's word): grade from the raw paint and keep at least 85 % of its high-frequency energy on cheek, nose, temple, lids and lips; wool with visible grain (old model 4-6 %
  in the game, `luma_before.txt`), folds at 0.70-1.20 of the median;
- calm painted face, no frown, eyes clear with a lash line, one skin colour over face, neck, chest and hands, no seam where the head set meets the body set; **judge the face at 60-80 px** beside the master and
  the old model's head (route guide, MM7 man);
- the ramps must work from pale to dark: paint veil and lining so that their folds survive a pale green, a pale blue and a peach ramp; hair so that a blonde, an auburn and a brown ramp keep strands and form.
  Blend dyed hair over the finished skin with the mask as alpha (no pale rim at the hairline). Tier colour on the hem inside, the sleeve linings and the veil's inner side too, none on beads, gold or skin.

**4. Runtime GLB and review.** Export, LODs, variants, floor audit, gait gate, reimport parity, viewer with all six looks checked with `claude_shared/check_viewer.mjs`, proposed binding. Far levels use
area-averaged maps, mean per region within 3 % of LOD0; **compare each level's face with LOD0** at 450, 300 and 180 px (route guide, Warlock and druidess). **Brightness in the game decides**: the lead gives
targets per look from `luma_before.txt` and measures again in the game.

## How to work

- Blender 5.3.1 `/snap/bin/blender` headless through `tools/heavy.sh 16 ... --background --factory-startup --threads 4 --python-exit-code 1`, everything from scripts in `<P>/scripts/`, `rebuild.sh` replays the
  chain, causes fixed and replayed, never a hand-patched export.
- **Passing numbers do not mean a good model.** Open every review picture at full size beside the master and the sprite before you call a step done, and fix what you see.
- Keep reports short: what you did, gate numbers, pictures, open problems. Keep `NOTES.md`.
