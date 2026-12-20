# A06 · MM7 elven woman with walking staff

You are Astra, artist for the user-supplied m322 family only. Work inside level_generation/creatures/mm7_m322_astra
(P). The lead reviews each stage before authorizing the next. Stop with a short review/STAGE<n>_REPORT.md,
the requested pictures, measured gates and any concerns. No nested workers, commits, installs, game launches or
edits to bindings or other projects. Leave README.md and lead_briefs/ to the lead.

## Read first

Read AGENTS.md, devdocs/agents/ASSET_GENERATION.md, the Astra route, humanoid and texture playbooks,
claude_shared/TEXTURE_QUALITY_PASS.md §0 and the modelling guidelines. Use mm6_pfem_astra as the standard
for face, hands and civilian motions, mm6_gua_astra for the grip, mm6_cle_astra for wrist limits. Read their
relevant scripts and reviews. Read mm7_m322_texpass_claude and mm7_m322_claude READMEs for user feedback.
Build a fresh body from scripts in Blender. No previous m322 body mesh. Reuse shared tools and adapt the
successful pfem generation scripts where helpful. Preserve the character's own features.

## Inputs and priorities

- Compare ../mm7_m322/native/m322sa0..4 and the motion frames with ../mm7_m322_claude/references_native/
  (tiers, motion) and P/references_hd. Body 00 three-quarter, 01 front, 02 back, 03 her left (nose left),
  04 her right. Head 06 front, 07 three-quarter, 09 back, 10 her right (nose right). All on alpha.
  Native poses and palette are authoritative. Use the masters for shape and surface detail.
- Tall, slender adult, about 1.75 m standing. Fine oval face with pronounced cheekbones, defined jaw and chin,
  straight narrow nose, grey-green almond eyes with circular irises tucked under the upper lids, shaped mouth,
  calm and attentive. Give the pointed ears real inner folds and a rolled rim. Long parted copper hair sweeps
  behind both ears into a single smooth, gently ridged mass tapering down her back. No helmet rim, front straps
  of hair, triangular shards or bare scalp. Smooth normals down the entire face and neck, including the midline.
- Round shoulders continuous with bare arms. Shaped dark brown cropped leather vest with narrow edging, brass
  eyelets, crossing laces front and back, bare waist. Keep the strap roots closed and laces inside their panels.
  Wrapped forearm guards. Tapered fingers, knuckles, thenar pads and nails. Left fist round the crooked staff,
  right hand free. Boots with folded cuffs, rounded toes, distinct heels and soles.
- Fitted trousers with front tie and narrow open cross-laced side panels. Show fabric tension and shallow
  asymmetric diagonal folds near hips, knees and ankles. Preserve leather, skin and cords inside the panels
  across every palette. Avoid flat legs or horizontal rings.
- User flagged patchy polygonal skin, smeared hair, shattered eyes, pale lip shards, a white strap hole,
  lacing crossing bare skin, exaggerated hip sway and head bob. Address all in the underlying geometry,
  UVs, weights and paint. Compare with review/ingame/before_* and the masters.
- Keep assets_source/worlds/mm7/models/mm7_m322_staff.glb read-only on Sword. Measure the actual grip,
  about 45–52 mm across adjacent rings, +Y along shaft in glTF, bounds −1.048 to +0.450 m.
  The old solver's 16 mm radius is only a minimum. Fit all fingers to the real surface.

## Engine contract

One skinned mesh node Elf, metres, Blender +Z up facing −Y, floor z=0. Bind at rest, 30 fps clips from t=0.
Keep scale 99.97 and names B_Spine, B_Neck, B_Head, Sword for all nine MM7 bindings if possible. Report
any required binding changes. No attack or cast clip, those roles use Standing. Keep the durations below
within 0.01 s, using natural movement followed by recovery or rest for long slots. No slow-motion fall.
LOD0 ≤12000 triangles, ≤110 joints, ≤4 normalized weights. Preserve head and hands. Provide a replayable
scripts/ chain, editable work/m322_astra.blend, NOTES.md and export/mm7_m322_astra.glb.
Every stage includes a same-camera line-up with mm6_pfem and mm6_dru1 and comparisons with the masters.

## 1 · Model

Before building, inspect review/inputs/donor.png and preview the MM9 clips below with a staff proxy.
Model in the masters' open A-pose. Weld shoulder roots, build clean deformation loops at joints, lips and lids.
Use closed, consistently wound parts. No zero-area faces, slivers, interior clutter or gaps.
Measure per-part counts, symmetry and manifoldness, bbox-aligned silhouette IoU ≥0.90 each body view,
≥0.93 head, at least 30 visible landmarks per facial view to 2.5% head height with feature overlays.
Check face skin width 40–70 mm behind the front at cheek, mouth and jaw. Measure crown to chin and chin
to collar against the body. Show all body and head angles in clay with overlays, plus faces in perspective
from 1 m and 35° above. Check hair interior dihedrals ≤35° away from ends. Show both hands from palm, back,
side and left trial fist around the actual staff. Verify ten independent tips after cutting base rings.
Stop before rig and UV work.

## 2 · Rig and clips

Use MM9 female elf commoner FHP, ../mm9_peasantf8_claude/source/mm9_lib/pfemale.glb, also see
assets_source/worlds/mm9/models/mm9_peasantf8.glb. Fit source frames to measured limbs with true thigh
chains (the skirt rig goes straight to calves), knuckle-based fingers, roll helpers and no skirt bones.
Transfer world rotations, keep donor energy. No typed pose sequences. Adapt the left arm with a continuous
whole-arm solve to retain the walking stick. Keep the thumb over the index and a relaxed elbow.
Donors and targets in seconds

| Role | MM9 source | Fit |
|---|---|---|
| Standing 2 | stand1 | upright, level shoulders, butt grounded |
| Walking 1.167 | Walk | easy civilian pace with slight staff lift, no glide or exaggerated sway |
| Jog 0.76 | run | real flight motion, knee drive and toe-off |
| Fidget 9.433 | Fidget4 with stand1 | one restrained gesture within idle |
| Hit 0.5 | Wince2 | recoil backward and recover, free arm out |
| Death 3.633 | Die1 | backward fall, staff settles beside her |
| Dead 1 | final Death | identical grounded hold |

Run G1–G7, arm and hand checks on every clip at half frames. Show source/target motion, front and side
strips, rear shoulders, close hands, wrist, fist and floor, turntable, corpse at 3–5 m. No detached shoulders,
hand/body or staff/body penetrations, floor error ≤2 cm. Front grip coverage ≥35%, no shaft piercing fingers.
Check sideways wrist −18 to +25° (staff −20 to +32), flexion ≤55°, loaded elbow ≥12°, twist helper roll only.
Check joint jumps, planted strides and head bob. Face, ears, jaw and crown rigid on head, twist only in neck.
Test ±60° yaw and ±35° pitch including long hair. Verify live limits 45/25 with look_check.py.

## 3 · UVs and paint only after lead approval

Use uv_atlas.unwrap with current defaults, 2K body and separate 1K head. Keep whole face front together.
Measure texture_quality.py per set before freeze and after paint (≥65% use, p90 stretch ≤1.5, density
spread ≤1.3, fragments ≤3%, zero collapsed UV triangles). Meshy-7 retexture only when authorized, frozen
UV, PBR, 4K, four HD masters per set, via tools/run_creature_meshy.sh. Record all receipts, stop on HTTP 402.
Downsample once, correct raw paint locally, material classes, specular mask in ORM red, metallic zero, gutter fill
last. One continuous warm skin tone from forehead to chest and hands, no chart seams. Retain fine facial texture,
hair strand direction and detail. Inspect against raw paint, including face at 70 px.
Use shared region maps, R trousers, G hair, no recolouring skin, brow, lip, ears, eyelets or laces. All nine
KHR_materials_variants m322_a1…m322_c3 from native palettes 323–331 in order. Fit the ranges for each set.
Check all nine in pose front, rear and three-quarter, with close-ups of face, neck, hair, lacing and hands.

## 4 · Export

Colour and inset shadow LODs from LOD0 around 4500/1900/1000 triangles. Test at 450/180/72 px in motion.
Guard eyes, ears, laces, fingers and shaft coverage. Filter area averages for LOD2/3 within 3% of LOD0.
Run winding, floor, reimport, variant and gait checks (gait_gate.py --candidate on export), measured strides,
all nine variants on every primitive and level. Reuse the review viewer with attached staff and check every
skin and clip through tools/run_creature_review.py. Report changes required for actors.yml. Stop before install.

## Working rules

Use tools/heavy.sh for heavy work, cap 16 for isolated Blender through tools/run_creature_blender.sh with
repo-relative script path. Project is leased by the lead. Use inherited CREATURE_3D_TOKEN without printing,
storing or releasing it. Serialize writes. No shared GUI. No paid jobs in stages 1 or 2. Inspect renders at
full size, fix causes and rerun checks before reporting. Only do the stage requested by the lead.


Review inputs include native.png (45 views from hash-verified archived bitmaps) and measure.py.
Mean in-game luma for trousers and crown in skin order from before shots

| Group | Trousers | Hair |
|---|---|---|
| A | 67,42,42 | 116,57,89 |
| B | 194,34,29 | 207,229,176 |
| C | 159,130,71 | 140,57,231 |

Preserve hue and aim within 10% at matching angles. Cheek 140–160, neck 120–131, saturation 0.25–0.31.
Reposition measurement boxes if the pose changes. In these captures, skin 1 is on the right.
