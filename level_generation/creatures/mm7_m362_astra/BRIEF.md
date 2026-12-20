# Astra brief: the MM7 human peasant man with vest and rapier (m362), built in Blender

You are **Astra**, the 3D artist and technical artist of this project. You build a game-ready, rigged, animated and textured 3D model of MM7's second human townsman
(`Peasant Human2 MaleA/B/C A/B/C`, monsters 367-375, 44 placed by hand in four towns; Xeen's street villagers use the same descriptors) for OpenYAMM, a Might and Magic 6-8
engine that draws skinned glTF actors. The lead (Claude) reviews your work between stages. Today he has a passable outline but a doll's face, a helmet of hair and flat paint.
He must look like one set with your finished MM7 townsman (`mm7_m352_astra`) and the MM6 peasants, guard, mage, cleric, fighter and swordsman.

Your folder: `level_generation/creatures/mm7_m362_astra/` (call it `<P>`). Write only inside it.

## Read first

1. `AGENTS.md`: **heavy jobs through `tools/heavy.sh`** (Blender 16), never kill a process you did not start, every helper you start (Chrome, server, Blender) ends on every exit path,
   no commits, no edits outside `<P>`. Other sessions work in other `*_astra/` folders: read there, never write.
2. **Template projects** (`BRIEF.md`, `NOTES.md`, `lead_briefs/`, `scripts/`, `review/STAGE*_REPORT.md`): **`mm7_m352_astra/` first** (the MM7 townsman you built: same world, nine looks,
   MM9 skeleton and clips, `test_candidate.sh`; start from his scripts), `mm6_pman_astra/` (man's face, short hair), `mm6_nobl_astra/` (swordsman: blade, hair from above, cloth panels),
   `mm6_figc_astra/` (shoulder parts that must follow the arm), `mm6_sor1_astra/` (warm colours in the game light), `mm6_gua_astra/` ("Gates carried over" and "How to work").
   Copy scripts into `<P>/scripts/` and adapt them. Their lead reviews list the faults found there: **each one counts as a gate here from the start.**
3. `level_generation/creatures/CLAUDE_ASTRA_BLENDER_ROUTE.md` (all "Added by" sections), `CLAUDE_HUMANOID_NPC_PLAYBOOK.md` (gates G1-G7, arm and hand gate), `CLAUDE_CREATURE_TEXTURES.md`,
   `claude_shared/TEXTURE_QUALITY_PASS.md` section 0.
4. His history, for solved problems and user decisions only, **no mesh from there**: `mm7_m362_texpass_claude/README.md` (the user's complaints), `mm7_m362_rework_codex/README.md`
   (installed rig and clips), `mm7_m362_claude/README.md`.

## Inputs

- **HD masters (design authority), `<P>/references_hd/`**, alpha = silhouette. Body A-pose `00_three_quarter`, `01_front`, `02_back`, `03_left` (camera on HIS left, he faces image-left), `04_right`;
  head 1254² `06_head_front`, `07_head_three_quarter`, `08_head_left` (mirror of 10), `09_head_back`, `10_head_right`. **The lead's rulings in `references_hd/MASTERS_READY` overrule the pictures.**
- **Original sprites (identity authority):** `mm7_m362/native/`; enlarged: `review/inputs/native_standing.png` (front ... back), `native_actions.png` (fidget, death, hit, walk rows),
  `native_fidget.png`, `native_tiers.png` (all nine looks, front / side / back).
- **The game today:** `review/ingame/before_a|b|c/` (367-369, 370-372, 373-375, each picture right to left), `before_fight/`, `before_look/`; brightness `review/inputs/luma_before.txt`
  (`python3 review/inputs/luma.py <run>` from `<P>` measures a run with the same boxes).
- **MM9 donors** (the user's rule: MM9 first for rig and motion): `assets_source/worlds/mm9/models/mm9_<name>.glb`, read only. Strength of every MM9 civilian clip:
  `mm7_m352_astra/review/inputs/mm9_civil_strength.txt`; his donor sheets `mm7_m352_astra/review/mm9_donors/pick_*.png`.

## The character

A slim, fit young townsman of about 28 with a dandy's outfit. **Standing height floor to crown 1.70 m in `Standing` frame 0**, so the binding scale 105.62 stays (179.6 game units). Upright, chest open,
a little proud; not crouched.

- **Face:** masters 06, 07, 10. Clean-shaven (**no beard, moustache or stubble on any look: user decision**), straight strong nose, defined cheekbones and jaw, blue-grey eyes, calm closed level mouth.
  **No frown, no forehead lines** (MASTERS_READY). Round irises (24 segments or more) partly under the upper lid, lids with thickness. Cheeks carry their width forward: gate the **face skin alone**
  40-70 mm behind its front at cheek, mouth and jaw height (`mm6_fmp_astra/lead_briefs/LEAD_REVIEW_S4C.md`). Ears with form, mostly under the hair.
- **Hair:** thick, straight, swept back from the forehead without a parting, falling over the ears and ending at the nape above the collar, a few locks shorter at the temples. One smooth closed shell with broad,
  calm, rounded lock ridges flowing back and down, uneven rounded ends; grows out of the skin at the hairline at 45° at most. No helmet, no visor, no cap from 35° above, no spikes, no foil.
- **Shirt (off-white linen, not recoloured):** open laced front from the throat to mid chest (brown leather lace through 4-5 pairs of eyelets, crossing), a small turned collar standing inside the vest.
  **Puffed bishop sleeves** from the shoulder roll to a band cuff at the wrist (one brass button), full at the forearm, gathered with soft vertical folds at both ends. At most 1.9 x the arm's width
  at the widest point; they must read as cloth with an arm inside from every side, and hang from a raised arm.
- **Vest / doublet (tier colour):** fitted, to the upper thigh, with a skirt below the belt that splits at the sides and at the centre back. **White facing bands** (not recoloured): from each shoulder
  down the front edges in a V to the belt, below the belt one band on each front edge meeting at the centre, a white band round the back neck. Real cloth thickness at every edge.
- **Shoulder rolls:** padded rolls over each shoulder seam, three or four stuffed segments alternating tier colour and white, sitting on top of the sleeve head. They follow the shoulder and upper arm
  (no plate standing off a raised arm, no gap to the armhole: `mm6_figc_astra` lesson), they squash a little, they never cut into the neck.
- **Belt:** wide black leather (60-70 mm, wider and pointed at the front centre), two rows of brass domes (low, flat-topped, 12-16 triangles each), a hanger for the rapier on his left hip.
- **Rapier:** sheathed. Swept hilt (ring guard, knuckle bow, pommel) forward at his left hip, black scabbard with a steel chape, hanging back at about 30-40° so the tip is behind the left calf
  (sprite `m362sa2`, masters 03/04). On the existing joint `Belt hanger`: rigid, follows the pelvis with a small damped swing. **It must never pass through the left leg, the hand or the vest skirt
  in any clip** (gate: minimum distance and no triangle crossing at half frames).
- **Breeches:** grey-brown wool, full in the thigh, gathered into the boot tops just below the knee, a few diagonal folds. Real thigh and knee shape underneath, no tubes.
- **Boots:** black leather riding boots to below the knee with a turned-down cuff, shaped calf and ankle with a few creases, low heel, sole and welt, rounded toe.
- **Arms and hands:** natural male hands with knuckles, thumb and little-finger pads, five separate fingers with rounded tips and nails, relaxed curl. The cuff closes round the wrist: no hole.

**Nine looks** on one mesh (names `m362_aa` ... `m362_cc`, palettes 363-371 in that order; check every region against `native_tiers.png` and the palette files
`assets_dev/worlds/mm7/textures/pal<n>.act`):

| Skin | Vest and roll stripes | Hair | | Skin | Vest | Hair | | Skin | Vest | Hair |
|---|---|---|---|---|---|---|---|---|---|---|
| `aa` | violet | blond | | `ba` | violet | white | | `ca` | grey | dark brown |
| `ab` | green | brown | | `bb` | near black | blond | | `cb` | dark brown | ginger |
| `ac` | dark red | black | | `bc` | olive | ginger | | `cc` | blue | grey |

Two recoloured regions, vest (with the roll stripes) and hair; **the brows take the hair's ramp, darkened** (blond and white men get light-brown and grey brows, not black ones). Skin, shirt,
white bands, belt, brass, breeches, boots and rapier stay the same in all nine. The third mask channel stays for the brows.

## Engine contract (the installed binding; keep it, then the install is a drop-in)

- `export/mm7_m362_astra.glb`: one skinned body mesh node named **`M362`** plus head material set (face, eyes, hair), metres, facing -Y in Blender, feet on z = 0, rest = bind, 30 fps from t = 0,
  three LODs plus shadow LODs, mesh names as installed (`M362`, `M362_LOD1..3`, `M362_Shadow`, `M362_LOD1_Shadow`...).
- **Skeleton: MM9's townsman, `mm9_peasantm1.glb`** (as you did for m352: `Bip01 *` names, hierarchy, rest rotations; move the joints to his body). **Keep the installed names the binding uses:
  `Bip01 Spine1` (upper body root), `Bip01 Neck`, `Bip01 Head`, and `Belt hanger` for the rapier.** Drop proxies (`Finger0/01/1/11`, `Ponytail`, `Bone*`). Add twist and half-joint helpers,
  vest skirt chains (front left/right, sides, back), shoulder-roll helpers if needed, hair 3 chains of 2 joints (back, left, right) under the head. At most 110 joints, at most 4 influences.
- Clips, exact names: `Standing`, `Walking`, `Jog` (loops, in place), `Hit`, `Death`, `Dead`, `Fidget`. One-shots start from and return to Standing frame 0. **No attack clip** (the sprite has
  none; the binding plays Walking).
- Variants through `KHR_materials_variants` on every primitive: one shared texture set plus region mask and ramps from the native palettes, separate 1K head set.
- LOD0 at most 12,000 triangles (a ceiling), LOD1 / 2 / 3 about 4,500 / 1,900 / 1,000, planned from LOD0; the hilt and the white bands must survive in LOD2, the scabbard in LOD3.
- **No install** unless a lead review allows it by name: never write to `assets_dev/` or `assets_source/`, never edit `actors.yml` or engine code. List the binding values that must change.

## Stages (stop after each with `review/STAGE<n>_REPORT.md`; the lead reviews before you go on)

**1. Model** (no rig, no textures), A-pose as 01. Body IoU 0.90 or better per view against 01-04, head 0.93 on 06/07/08/10 (hair masked below the collar if needed; report both); 30 landmarks per head view within
2.5 % of head height; feature-line overlays (brows, lids, lips, ears, hairline); **head proportions against master and sprite** (crown to chin, chin to collar, head width, as shares of the body);
finger separation and length ratios; closed shells; dihedral 35° at most on skin, hair and smooth cloth; triangles by part; non-manifold, zero-area and hidden-face counts.
**Arm, sleeve, vest and roll: no gap at the armpit in any pose; shirt body and sleeve are one welded surface.** Trials on a temporary armature, with pictures:
- arms hanging, 60° forward, straight out to both sides at shoulder height (Hit and Death do that) and over the head: round deltoid, whole armpit, no web, no shelf, roll on the shoulder, sleeve falls from the arm;
- left hand on the hilt (Fidget), elbow 110°, knee 100°, a walking stride with the rapier beside the leg;
- head turned 60° and pitched 35° up and down: face, jaw, ears and hair turn as one rigid piece, the twist lies in the neck; the collar does not cut the jaw.
- Clay: five body views, five head views, both hands (back, palm, side), boot, belt with hanger and hilt, cuff, shoulder roll, vest skirt, 50 % overlays of every master;
  **`review/head_pairs.png`** (06-10, your clay beside the desaturated master); **`review/close.png`**: his head in perspective from 1.0 m and 1.5 m at eye height, front and 25° to both sides,
  and from 35° above, beside `mm7_m352` (yours) and `mm6_pman`; `review/standing.png`: the sprite's standing pose beside `m362sa0` and `sa2`; a line-up with m352, pman, pfem, guard, nobleman and the installed
  m362, each scaled to its height in game units. Ask yourself whether it is the man of the masters before you report.

**2. Rig and clips.** **Every action comes from MM9 clips; typed poses are forbidden, library clips only if you can show on him that no MM9 clip works.** Transfer pelvis travel and turn, whole spine,
clavicles, neck and legs with foot locking, then fit hands and cloth. At least 85 % of the donor's trunk travel and shoulder twist must survive, scaled by leg length; low-pass jitter, not energy.

| Clip, length | First donor | Second, or mixed in | What must come across (sprite) |
|---|---|---|---|
| `Standing` 3.0 s | `peasantm1` Standing (as m352) | `nobleman` Standing for a prouder chest | `m362sa*`: **upright, knees nearly straight (at most 8°), feet hip width, toes out at most 12°**, arms hanging a little off the body |
| `Walking` 0.9-1.1 s | `peasantm1` Walking (as m352; the user accepted it) | `nobleman` Walking (39°) | easy, confident stride, support knee over the foot, heel strike, arms counter-swing; **the left hand passes the hilt without touching it** |
| `Jog` 0.65-0.8 s | `nobleman` Running (58° twist, as m352) | `peasantm1` Running | a man running: lean, push-off, drive |
| `Hit` at most 0.75 s | **`nobleman` Hit** (arms thrown wide, trunk back; as m352) | `highwayman` Hit | `m362na-nf`: both arms fly out, chest and head bend far back, then he comes forward again |
| `Death` 1.1-1.3 s | **`highwayman` Death2** (as m352) | `nobleman` Death for the landing | `m362da-dd`: bent back with arms out, then on his back, feet up for a moment, arms spread |
| `Dead` 1.0 s | last pose of Death, held | | flat on his back, arms spread, nothing below the floor, rapier on the floor beside him, not through it |
| `Fidget` 2.0-3.0 s | **audition** `nobleman` Fidget2, `highwayman` Fidget2, `clansoldier` Fidget, `guard` Fidget, on his body | | `m362fa-fd`: turns head and shoulders to his left, **left hand comes to rest on the hilt**, looks round, back. Fit the left hand to the hilt (palm on the guard, fingers round the grip, gap ≤ 5 mm, no finger through it) |

- **The engine plays a Death to its end.** It cuts a Hit at about 0.75 s.
- Audition first and second donor on his own body and keep the stronger at 4-6 m; say why. Strength table (`mm6_pmn2_astra/review/inputs/motion_strength.py`): donor, installed, yours. Yours must not be below the installed man's in any clip.
- Wrist limits: `mm6_cle_astra/scripts/lead_wrist_gate.py`. One-frame jumps: `mm6_nobl_astra/review/inputs/lead_jumps.py`. Feet: `mm7_m426_astra/review/inputs/lead_feet_probe.py`.
- Cloth: vest skirt panels follow the thighs and open in stride and fall; sleeves hang from raised arms; rolls ride on the shoulder; hair lags slightly. Damped, no ringing in Standing, loops seamless.
- **Gait:** the game wanders at 1.33 and chases at 2.65 model units/s. Check with `claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m362.glb --candidate <glb>` (targets in `review/inputs/gait_targets.txt`).
- **Gates:** arm and hand gate and half-frame contacts in every clip (joints exempt: a raised arm grows out of the shoulder); rapier clearance (above); shoulders level within 1 cm in Standing; knees within 4 % of leg
  length of the hip-ankle line seen from the front; floor ±2 cm; no sliding foot; `claude_shared/look_check.py` (head set rigid on `Bip01 Head` within 0.1 mm, hair chains excepted, twist in the neck);
  Death and Dead from nine eye-level views at 3, 4 and 5 m without a view into empty clothes.
- Deliver strips of every clip on one page per clip (`review/strip_<clip>.png`: sprite / donor / installed / yours, 12 frames, front and side; Standing and gaits also from behind, at least 220 px body height),
  an mp4 per clip, a turntable, the line-up.

**3. UVs and textures.** Clay close-up of head and hands first. `uv_atlas.unwrap`, `texture_quality.py` (atlas 65 % or more, stretch p90 1.5 at most, fragments 3 % at most), then frozen. Claim with
`tools/creature_workspace.py claim --project <P> --identity mm7:m362_astra --owner astra --state creature_3d_progress.json --budget 60`; one body and one head retexture (meshy-7, 4K, original UVs, PBR)
through `tools/run_creature_meshy.sh` (body 01, 03, 02, 04; head 06, 08, 09, 10), 60 credits at most, release at the end, stop on HTTP 402. Correct the paint locally, do not replace it by formula colours. Traps:
- calm painted face, no frown at 60-80 px (render every look at 70 px beside the master), eyes clear, **one skin colour over face, neck, chest opening and hands, no seam at the collar or the head-set border,
  no grey patch round mouth and chin** (the user's complaint); grade the face from the raw paint and keep at least 85 % of its high-frequency detail; hair with strands and sheen;
- **the ramps must work from black to white:** paint hair and vest so the value range survives a white, a blonde and a near-black ramp; blend dyed hair over the finished skin with the mask as alpha (no pale rim);
- vest wool or velvet with visible grain (4-6 % fine grain in the game), folds at 0.70-1.20 of the region's median, no stains; tier colour on roll stripes, skirt insides and edges too, none on the white bands,
  shirt, belt or skin; linen shirt off-white with weave, not grey; brass and the hilt metallic 0 with the colour painted in; black leather with a light edge, not a void.

**4. Runtime GLB and review.** Export, LODs (`lod_repair_claude` chain; head cut separately and its far faces checked against LOD0 at 450 / 300 / 180 px), variants, floor audit, gait gate, reimport parity,
viewer with all nine looks checked with `claude_shared/check_viewer.mjs`, proposed binding. Far levels use area-averaged maps, mean per region within 3 % of LOD0.
**Brightness in the game decides.** Measure a candidate in the game without installing it, as for m352 (`mm7_m352_astra/review/inputs/test_candidate.sh`, adapted into `<P>`): vest, sleeve, cheek, hair
and trousers per look against `luma_before.txt` (vest and hair within 10 %, cheek luma 110-135 and saturation 0.40-0.46 in the game, sleeve 150-175).

## How to work

- Blender 5.3.1 `/snap/bin/blender` headless through `tools/heavy.sh 16 ... --background --factory-startup --threads 4 --python-exit-code 1`, everything from scripts in `<P>/scripts/`, `rebuild.sh` replays
  the chain, causes fixed and replayed, never a hand-patched export.
- **Passing numbers do not mean a good model.** Open every review picture at full size beside the master and the sprite before you call a step done, and fix what you see.
- Keep reports short: what you did, gate numbers, pictures, open problems. Keep `NOTES.md`.
