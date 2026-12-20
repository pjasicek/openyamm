# A07 · MM7 elven man in Blender

You are Astra, artist for one OpenYAMM civilian. Work only in level_generation/creatures/mm7_m332_astra/ (P).
I am the lead and will inspect and install. Stop after each requested stage and write review/STAGE<n>_REPORT.md.
No other workers. No git operations, no install, no edits in assets_source, assets_dev, shared scripts, or engine.

## Read first

Read AGENTS.md, CLAUDE.md, devdocs/agents/ASSET_GENERATION.md and the creature guides CLAUDE_ASTRA_BLENDER_ROUTE.md,
CLAUDE_HUMANOID_NPC_PLAYBOOK.md (G1–7), CLAUDE_CREATURE_TEXTURES.md and claude_shared/TEXTURE_QUALITY_PASS.md.
Use ../mm6_pman_astra/ for face, five digits, shoes and head turn fixes, ../mm7_m352_astra/ for the MM9 civilian rig,
motion, 9-way variants and gates, ../mm6_gua_astra/BRIEF.md for general gates and working rules. Adapt their scripts.
Read ../mm7_m332_reduce_claude/, ../mm7_m332_claude/, ../mm7_m332/ README files for history. Reuse no old elf mesh.
Preserve the previous ankle and head-bob fixes in spirit by measuring soles, foot roll continuity and head accelerations.

## Inputs and character

Original ../mm7_m332/native/ and review/inputs/native.png, actions.png decide identity. Review the before shots under
review/ingame/before_{340,343,346}. Compare in each stage beside the finished MM6 male and female peasants and MM7 m352.
references_hd/ 00–04 are the same person in an open-hand A pose. Front 01, rear 02, his left 03 faces screen
left, his right 04 faces right. Four 1254 square head masters (06 front, 07 three-quarter, 09 rear, 10 right).
The profile faces screen right. Use symmetry to evaluate the opposite profile. Body and head masters depict A3.

- He must read as an elf beside the human. Keep the sprite's athletic taper, slim wrists, high waist, long shaped legs
  and upright carriage. Reduce the HD man's excessive lateral muscle bulk. Compare shoulder, waist, thigh and calf widths
  against native and installed at equal height. Maintain standing height about 1.75 m to preserve scale 102.62.
- Sculpt a clean-shaven adult with high cheekbones, straight nose, defined jaw and chin, grey-green eyes and a calm
  level mouth. Relax the HD brow furrow. Round irises under eyelids, no scowl at 70 pixels. Clearly pointed ears above
  the ear roots with inner ridge, concha and lobe. Keep tips clear from front and rear even at lower LODs.
- Hair swept back and tucked behind both ears into a low dark tie and tapered ponytail reaching the shoulder blades.
  Closed shell, broad flowing ridges and soft hairline. Keep a little space behind the neck as in sa2. Strands in paint.
  Include distinct grey and silver looks as the native palettes specify.
- Brown sleeveless leather waistcoat, fitted, centre V and bare chest behind crisscross lacing between paired brass
  studs, defined armholes and back seam. Studded band on HIS right upper arm per sa4 and 01. Both wrists wear wrapped
  bracers. Belt with brass buckle and dark brass-tipped sheathed dagger on HIS right hip angled down and back. Part of
  Elf, never drawn. Empty hands, individual fingers, knuckles, palm pads and natural asymmetrical curl.
- Fitted matte woven hose from belt to shoes, narrow ankles, slight diagonal tension folds at knee and groin.
  No denim, fly, pockets, topstitching or cuffs. Low leather shoes, shaped toe, strap, sole, heel.

## Engine contract

export/mm7_m332.glb, one skinned mesh node Elf with merged head material, metres, Blender -Y forward, soles at z=0,
rest=bind, 30 fps from t=0. At most 12000 LOD0 triangles, 110 joints, 4 weights per vertex. Keep B_Spine, B_Neck,
B_Head and look 45 yaw, 25 pitch. No attachments or dedicated attack/cast, both attacks and cast use Standing.
Every colour and shadow primitive gets KHR_materials_variants m332_a1,a2,a3,b1,b2,b3,c1,c2,c3 (repeat m332_ prefix).
IDs 340–348 use palettes 333,334,59,60,61,62,339,340,341 respectively. R hose, G hair including tail, brow tint.
Everything else stays common. Use native palette pixels and one shared set with masks and ramps.

## Stages

1. **Shape only.** Audition the MM9 sources first. Script the A pose and save editable Blender master. No production rig,
UVs, Meshy or textures. Gate body IoU >=.90 per view, head >=.93, landmarks <=3% body and 30+ per head view <=2.5%,
show feature overlays, jaw skin width sections 40–70 mm behind face at cheek, mouth and jaw. Report raw HD and intended
slimming separately. Check closed shells, winding, tiny faces, smooth edges <=35 degrees inside locks and skin, individual
finger connectivity and lengths, triangle counts per part. Trial lowered, raised, spread arms and neck at yaw 60 pitch
±35 on temporary joints. Keep arm roots welded or deeply seated, no gaps. Supply review sheets of all clay views, hands
both sides, vest and sheath, head beside masters, 1 m perspective head beside two finished characters and standing lineup.

2. **MM9 rig and motion.** Use assets_source/worlds/mm9/models/mm9_peasantm1.glb townsman hierarchy and rest frames
fitted to this body, world rotation transfer, fitted fingers and twist helpers. No typed poses. Use these MM9 donors,
checking against the native and other MM9 choices on the proxy first (see ../mm7_m352_astra/review/mm9_donors/).
- Standing and Walking from peasantm1 Standing and Walking, knees tracking feet, elbows loosely bent, hands clear of
  sheath. Jog from nobleman Running, with lean and push-off. In-place seamless loops. Verify stride with gait_gate.py
  --candidate for 1.36 walk and 2.73 run in Standard and MAW. Current strides 1.989 and 2.5024, measure and report.
- Hit from nobleman Hit, arms flung wide and head thrown back, recover within 0.50 s. Death from highwayman Death2
  with back landing and raised leg as in da0/db0, arms spread, Dead holds the exact last pose for 1 s.
- Fidget from MM9 pmale fidget1, downward glance toward the right belt and right hand near hilt as in fa0–fd0.
  See ../mm9_peasantm1d_claude/source/mm9_lib/pmale.glb, check handedness. Keep it subtle.
- Preserve installed timing where natural (Standing 5.1, Walking 1.167, Jog .76, Fidget 9.433, Death 3.633).
  Prioritize real-time donor cadence over stretching, report any changes. Transfer spine and pelvis energy. Measure
  half-frame contacts, arm and hand gates, wrists, motion jumps, shoulders level within 1 cm, grounded soles ±2 cm.
  Rigid face through jaw, ears and hair on B_Head, twist only in neck. Test claude_shared/look_check.py, examine
  hair against back and floor. Show front, rear and side strips, alignment with donor, nine views of fallen body.

3. **Textures only after lead acceptance.** UVs via uv_atlas.py, texture_quality.py gates before freezing, body and
head Meshy-7 PBR retextures at 4K retaining original UVs via tools/run_creature_meshy.sh. Wait for stage 3 lease
instructions. 60 credits total ceiling, stop on HTTP 402. Grade raw paint gently, one downsample and gutter fill last.
One warm skin, continuous neck, hair strands, aged brass with metallic zero. Check all nine in colour, near and far.

4. **Delivery.** Reimport and prove parity with master. Colour and shadow LODs ~4500/1900/1000, compare posed at
450/180/72 px including faces, area-average far maps with mean within 3%. Check floor, winding, gait, weights, variants,
look, viewer (tools/run_creature_review.py, all 63 combinations). Report binding values, full export and review paths.

## Working rules

Use scripts under P/scripts, replayable from source. Use isolated headless Blender through tools/heavy.sh 16 with
factory settings, four threads and Python exit code, never touch the GUI. Clean up helpers on all exits. Read scripts
before reuse, keep temporary files in P/work. The lead owns the project lease and serializes worker access.
Inspect your sheets at full size and correct faults before reporting. Never proceed to a later stage on your own.
