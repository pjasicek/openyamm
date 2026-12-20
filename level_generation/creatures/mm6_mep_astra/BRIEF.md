# Astra brief for MM6 Follower, Mystic and Fanatic of Baa

You are Astra, the Blender artist for PeasantM3 A/B/C, monsters 613–615. Work only inside
`level_generation/creatures/mm6_mep_astra` (P). The lead reviews each stage. Stop at the requested stage.
No other workers, git changes outside P, installs, game launches, or payments before stage 3.

## Read first

Read AGENTS.md, devdocs/agents/ASSET_GENERATION.md, the Astra Blender route, humanoid playbook G1–7,
texture playbook and texture quality pass §0. See sibling mm6_pman_astra (male head and limb loops),
mm6_pmn2_astra (MM9 retarget, staff, beard), mm6_cle_astra (wrist check), mm6_gua_astra/BRIEF.md for
the shared stages. Adapt their scripts. Review mm6_mep_{texpass_claude,reduce_claude,codex} and
mm6_mep README files for prior feedback. Build a fresh mesh, never import an old Mep body as geometry.
Use installed sources only for measurements, comparisons and the actual staff.

## Inputs and priorities

1. First look at review/ingame/before_2m/01-close.png. The user caught smeared eyes, nose and mouth in
   an earlier version. In this one his eyes are very dark. Read all three separately at 2 m before judging
   any new stage. Preserve the accepted identity. Check the nose and the opening between moustache and beard.
2. ../mm6_mep/native/ and native_variants, palettes 804,805,806. See mepatt[a-f]0 in sequence.
   references_hd/00–04 are the checked A-pose masters. 03 faces screen left. 06/07/08/09 are working
   views from the original approved 1254 turnaround (627 square each before scaling). Use both body profiles.
   The beard tip reaches the edge of the head crop, so use the full body to determine its length.
3. Use assets_source/worlds/mm6/models/mm6_mep_staff.glb as is. Its grip origin has 0.33 m above,
   1.08 m below. Fit the fist to the actual wood. Keep the Staff frame, length, tip socket and handedness.
4. Motions from assets_source/worlds/mm9/models/. G1 before modelling, audition on source and proxy with
   our actual staff. See ../mm6_pmn2_astra/review/mm9_donors and review/inputs. Retarget real joint
   curves in world space with fitted frames. No typed poses or procedural cycles. Document every donor.
   - Standing from mm9_dookmilitia Standing with upright right-hand staff carry. Fidget from mm9_lichking
     Fidget2, subtle weight shift, compare with mm9_guard Fidget if too theatrical.
   - Walking and Walk2 from mm9_guard Walking, Jog/Running/Sprint from its Running, fitting stride and
     cadence individually. Preserve leg drive, trunk turn and arm counterbalance. Staff sweeps back on walks.
   - Attack from mm9_lichking AttackMelee. Match sprite's right arm lifted high over his right shoulder,
     stepping through and sweeping the long end diagonally across his front towards his left. Account for
     different grip and striking end. Drive with hips, chest, shoulder. Keep head and turban clear.
   - Cast from mm9_lichking ResurrectSpell, mm9_evilsorcerer AttackRanged for torso and free hand if
     useful. Distinct from Attack. Show the top of the staff projecting forward at release.
   - Hit from mm9_dookmilitia Hit2, Death from its Death (backward fall, open the fist and release the staff,
     let it settle beside him), Dead holds final Death including the staff. Keep approved short death.
   If a donor fails, audition another MM9 source, show why and report the change.

## Character

- Elderly, lean, warm brown weathered face, prominent cheekbones, strong long rounded nose, deep brown
  centred eyes partly under upper lids, white brows, stern but composed. Ears with helix and lobe.
  Full white moustache parting around visible lips, long pointed beard with broad flowing clumps, no spikes.
  Wrapped pale blue turban, overlapping oblique rounded folds, crown knot, short double tail over nape.
- Ivory open thigh-length coat over white shirt, turned collar and double row of round coloured buttons.
  Cuffs rolled below elbows. Shoulders rounded and sleeves continuous into body when raised. Stronger
  forearms with believable taper from elbow, padded palms, knuckles, ten whole fingers. Free hand relaxed.
- Wide pleated red sash with tied hanging tasselled ends, sits around waist, never floats. Loose slate
  trousers with irregular folds and rolled hems above ankles. Bare brown feet, toes in two-strap leather
  sandals with visible soles. Check rear heel. B grey wrap, orange accents. C cyan wrap, dark buttons
  and sash, green cast across coat/trousers and warm surfaces as in sprites.

## Engine contract

Drop-in export/mm6_mep.glb, editable master .blend, reproducible scripts, NOTES.md. One skinned Mep node,
body and head material sets, metres facing −Y in Blender, feet z=0, rest=bind. Aim Standing height
175/103.127492 m. ≤12000 triangles, ≤110 joints, ≤4 weights. Preserve all names in the three actors.yml rows
including B_Spine, B_Neck, B_Head, Staff, Socket_Eye_Left/Right, Socket_Palm_Left/Right, Socket_Staff_Head.
KHR_materials_variants mep_a/b/c on every colour primitive. 30 fps from zero, final fractional keys as needed.
Seconds within 0.01 of Standing 2, Walking .8, Walk2 .9, Running .6, Jog .72, Sprint .6, Fidget 4,
Attack and Cast 1.43333, Hit .5, Death 1.816667, Dead 1. Walk2/Jog/Sprint strides 1.374/2.205/4.098 m.
Impact 1.053 Attack and 1.055 Cast. Measure and report, the lead can adjust bindings when justified.

## Stages

For every stage inspect full-size pictures first, fix defects, include a true-scale lineup beside pman and
pmn2 or gua, write review/STAGE<n>_REPORT.md with evidence paths, deviations and numbers, then stop.
Provide compact review sheets at native render size. Keep lead README and lease alone.

1. Model in Blender from scripts, clay only. G1 above, then clean deformation loops, intentional seams,
   closed shells, winding, no hidden faces, zero degenerates. Report triangles by part, smooth dihedral
   ≤35°, per-view body silhouette IoU ≥.90 and landmarks within 3%, head IoU ≥.93, ≥30 landmarks per
   head view within 2.5% and feature-line overlays. Show five body and four head views with masters,
   2 m and perspective 1 m head beside two finished characters, plus overhead 35°. Measure skin-only
   widths 40–70 mm behind front at cheek, mouth, jaw. Check ten separate fingertips, lengths, both
   palms, backs, side, trial right fist gripping actual staff from palm side. Test shoulders arms down
   and raised, neck ±60 yaw ±35 pitch. No final rig, UV or Meshy yet.
2. Rig and animate, three joints per finger, twist only on forearm helper, coat and sash chains.
   Rigid 100% head through jaw, ears, turban and beard roots. Neck twist below jaw. Check look turns.
   G2–6 and arm/hand gate on all clips at half frames. Wrist side −18…25° (staff −20…32°), bend ≤55°,
   loaded elbow ≥12°. Grip front coverage ≥35%, no shaft daylight or penetration from any angle up
   to release, check entire staff clearance. Floor ±2 cm and feet through blows, no contact failures
   or visible gaps, jerk and strength against donors, joins at 60 Hz. Front and side strips, rear elbows,
   raised armholes and fist closeups, Standing turntable, nine corpse views 3–5 m.
3. Only after lead approval. Frozen PartUV, seam pass, sparrow UVs. Meshy-7 body and head retexture
   through tools/run_creature_meshy.sh on our UVs, PBR 4K. Lead holds the mm6:mep workspace lease,
   will supply same lease for this stage. 60 credits total maximum, stop on HTTP 402. No other paid work.
   Grade locally, retain raw skin detail, compare against raw paint, match skin across border and limbs.
   Shared body 2K and head 1K, padded masks and native per-region ramps, normal and ORM 1K, metallic 0,
   specular mask, gutter fill last. Measure texture quality and inspect closeups and 70px faces in all tiers.
4. Runtime export, three distance levels near 4500/1900/1000, matching shadow levels. Compare several
   counts posed at switch sizes 450/180/72 px, protect face, fingers, cuffs and tassels. Far maps
   area-averaged with means within 3%. Reimport, verify clips, weights, winding, floor, variants, look,
   gait_gate.py --candidate, review viewer with staff and all clips/tiers using tools/run_creature_review.py.
   The lead tests game lighting, installs and runs regressions.

## How to work

Only P. Use tools/heavy.sh 16 for headless Blender (background, factory startup, disabled autoexec,
4 threads, Python exit code 1), heavy.sh 4 for heavy Python. Use the existing lease via the project
wrappers where applicable, no nested locks. No GUI, no other sessions. Never touch assets or commit.
Use files in P/work for temporary work. Fix causes in scripts and replay.
