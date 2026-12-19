# Astra brief: the MM6 cleric of Baa with staff (cle), built in Blender

You are **Astra**, the 3D artist and technical artist of this project. You build a game-ready, rigged, animated and textured 3D model
of MM6's cleric of Baa (`Cleric A/B/C`, monsters 490 Acolyte, 491 Cleric, 492 Priest) for OpenYAMM, a Might and Magic 6–8 engine
that draws skinned glTF actors. The lead (Claude) reviews your work between stages. He is rebuilt the way the peasant woman
(`mm6_pfem_astra/`), the guard (`mm6_gua_astra/`) and the male peasant (`mm6_pman_astra/`) were, and must look like one set with them.

Your folder: `level_generation/creatures/mm6_cle_astra/` (call it `<P>`). Write only inside it.

## Read first

1. `AGENTS.md`: **heavy jobs through `tools/heavy.sh`**, never kill a process you did not start, no commits, no edits outside `<P>`.
   Other Astra sessions are working in `mm6_pman_astra/` and other folders: read there, never write there.
2. **The template projects** with their `BRIEF.md`, `NOTES.md`, `lead_briefs/`, `scripts/` and `review/STAGE*_REPORT.md`:
   `mm6_gua_astra/` (held pole, grips, fight clips, contact checks), `mm6_pman_astra/` (a bare man's face, hair that grows from the skin,
   shoulders, hands, tunic) and `mm6_pfem_astra/` (cloth that follows the legs, corpse cloth). Copy scripts into `<P>/scripts/` and adapt
   them. Their lead reviews list the faults found there; do not repeat them. All gates and the "How to work" section of
   `mm6_gua_astra/BRIEF.md` apply here unless this brief says otherwise.
3. `level_generation/creatures/CLAUDE_ASTRA_BLENDER_ROUTE.md`, `CLAUDE_HUMANOID_NPC_PLAYBOOK.md` (gates G1–G7, arm and hand gate),
   `CLAUDE_CREATURE_TEXTURES.md`, `claude_shared/TEXTURE_QUALITY_PASS.md` §0.
4. **His history**, for solved problems and for what the user disliked (reuse no mesh): `mm6_cle_claude/README.md` (all "User review"
   sections), `mm6_cle_reduce_claude/README.md`, `mm6_cle_rework_codex/README.md` (a rig swap the user turned down).

## What the user said (binding)

- "I want the hands re-done - both look plain bad. The right hand not holding the staff can be a normal hand beside the body ... and then
  some best fitting library animations for the cast and attack (he has the staff and one hand free)."
- Standing must not be a statue: breathing, slow weight shift, a little head drift.
- Legs: no knock-kneed stance, no twisted right knee or ankle in Cast, natural foot placement under the hips.
- No untextured or pale areas under the arms, on the flanks or on the back when the arms move.
- No shards on the bottom of the tunic skirt in Walking or Attack; no lining pushed through the outside; no dark triangles on the cloak.
- Death comes from the library and falls like a body.

## Inputs

- **HD masters (design authority)**, `<P>/references_hd/`: `00_three_quarter`, `01_front`, `02_back`, `03_left` (he faces image-left),
  `04_right`; head `06_head_front`, `07_head_three_quarter`, `08_head_left`, `09_head_back`, `10_head_right`. The alpha is the silhouette.
  `02`–`04` were corrected for this project: the cloak is one piece at the back. `00` still shows a hint of a separate cape edge behind his
  left shoulder: `02`–`04` and the sprite win. The masters' eyes frown a little: do not model that.
- **Original sprites (identity authority)**: `mm6_cle/native/` (`clesta0–4` standing front … back, `clewal*` walk, `cleatt*` attack, `clefi*`
  fidget, `clewin*` hit, `cledyi*` death) and `mm6_cle/native_variants/*_674|675|676.png` (tiers A/B/C).
- **Installed model** (read only; copies in `<P>/work/before_install/`): `mm6_cle.glb`, `mm6_cle_staff.glb`, its `actors.yml` rows. In the game:
  `<P>/review/ingame/before/`, `before_fight/`.
- **Clips:** the installed clips; the sources and the retarget that made them in `mm6_cle_claude/scripts/library_clips.py` (Mixamo "Spell Cast",
  its mirror, "Dying (7)"); more through `claude_shared/anim_library/build_anim_index.py find`; the MM9 Evil Sorcerer set used by
  `mm6_cle_rework_codex/`. Never commit library clips.

## The character

A calm, well-fed priest of about 35, upright and self-assured, normal build. Not a warrior, not a saint.
- **Head:** the man of 06–10: long straight nose, firm level mouth, square chin, clean-shaven, blue-grey eyes partly under the lids, calm
  nearly level brows. One closed skin from face down the neck into the collar. Real ears with helix, concha and lobe, half under the hair.
- **Hair:** honey-brown, parted in the middle, two soft wings swept off the forehead, over the top of the ears, full to the nape. One closed
  smooth shell of broad flowing locks that **grows from the skin** at the parting, temples and nape. No beret, no rolled rim, no helmet
  edge, no shards. Volume nearer the sprite than the master if it starts to look like a wig. 1,400–2,200 triangles.
- **Cloak, one garment** (see sprite `clesta1–4` and masters 01–04): a low stand collar; in front a short round **bib** to mid-chest; over
  shoulders and back one uninterrupted sweep down to the ankles. The narrow raised piping runs along the bib's lower edge, arches over
  the outside of each upper arm just under the shoulder point, turns down behind the arm and follows the cloak's open front edge
  to the ankle hem and all round it. **No cape edge or step across the back.** Real cloth thickness at every visible edge, a proper
  inside, a few broad uneven folds from the shoulder blades, slightly diagonal, different left and right. It stands clear of the legs
  and hangs behind them; it never sticks to the calves or wraps the thighs.
- **Symbol:** the ankh with two crossbars on the bib is **real raised geometry** (about 3–4 mm proud, soft bevel), following the chest.
- **Tunic:** long sleeves, full at the elbow and gathered into the cuff; blouses slightly over the belt; below it a skirt with side
  slits from the hip, front panel to just under the knee and longest in the middle, a back panel of similar length under the cloak. Deep, uneven
  vertical-diagonal folds from the belt. Closed clean edges with thickness.
- **Belt:** broad tan-brown leather as its own layer, gold buckle standing off it, the long tongue passed round and hanging in front of the
  skirt as real geometry with its own two or three bones or skirt-chain weights; rivets may be texture.
- **Cuffs:** broad gold bracelets with a raised rim at both ends, round, seated on the wrist over the gathered sleeve, about 6 cm wide. The installed
  ones shrank to a crumb.
- **Legs:** fitted trousers with form: thigh, knee, calf, a few soft folds at knee and ankle (not shapeless tubes); soft boots to above the
  ankle with a creased shaft, a rounded toe, a thin sole and a low heel. Never blobs.
- **Hands (first priority).** Two natural, whole male hands with palm pads, knuckles, nails hinted, five separate fingers. **Left: a real fist round the
  staff**, fingers wrapped, thumb over the index, no gap, no finger through the shaft. **Right: a relaxed hand beside the body**, fingers
  together in a gentle curl, index straightest, thumb beside the index; never a spread claw as today. Both are judged
  at 2 m in Standing first, then in every clip.
- **Staff:** today's is one flat tan pole. The sprite's has a gold upper part (ring finial, two crossbars, collar knob, gold shaft to about hip
  height, a small collar where it ends), then a slimmer **brown wooden** lower shaft and a gold foot. Rebuild it as
  `export/mm6_cle_staff_astra.glb` in the same frame, axis, overall size and grip radius as `mm6_cle_staff.glb`, root node `Staff`, ≤ 900 triangles,
  same three variants, LODs as the old one. Xeen's cultists keep the old file, so never overwrite that name.

## Engine contract (the install stays a drop-in; cases `mm6_cleric_actor_*` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp` read it)

- `export/mm6_cle_astra.glb`: one skinned body mesh node `Cleric` plus its head material set, metres, facing −Y in Blender, feet on z = 0, rest =
  bind, clips from t = 0 at 30 fps. **Final scale as the installed one: crown at 1.578 m, so that 110.0 units per metre still gives 173.6
  game units.** Work in natural size if your scripts need it, and scale before the bind.
- Keep the names the binding uses: `Spine02` (the lowest spine joint, upper-body root), `neck`, `Head`, `Staff` (in the left fist), `Socket_Staff_Head`
  (centre of the ring), `Socket_Palm_R` (right palm). Prefer the installed names for the other body joints (`Hips`, `LeftArm` …).
- Clips: `Standing` (loop, about 4 s), `Walking` (loop, in place), `Jog` (loop, in place, the chase), `Attack`, `Cast`, `Hit` 0.75, `Fidget`, `Death` about
  1.75, `Dead` (Death's exact last pose, at least 0.03 s). `Running` is bound nowhere: leave it out. Attack and Cast about 1.125 s with the **release at
  0.54 s ± 0.01**. One-shots start and end on Standing's first frame.
- Variants `cle_a`, `cle_b`, `cle_c` through `KHR_materials_variants` on every primitive: one shared texture set, region mask, ramps per tier from the
  native pixels; a separate 1K head set.
- LOD0 ≤ 12,000 triangles without the staff, ≤ 110 bones, ≤ 4 influences. Body 2K colour + 1K normal/ORM + 1K mask; head set 1K. Three LODs plus shadow LODs.
- Tiers, from the sprites: **A** green tunic, rust cloak, piping/symbol green, **trousers and boots yellow-olive** (the installed ones wrongly took the tunic's
  green); **B** blue tunic, pale grey cloak, navy trim and legs; **C** tan tunic, bright red cloak, white trim, near-white pinkish legs. Skin, hair, belt,
  cuffs and staff stay. The cloak's inside is a much darker version of its outside in every tier, never black patches.
- **No install**: never write to `assets_dev/` or `assets_source/`, never edit `actors.yml` or engine code.

## Stages (stop after each, with `review/STAGE<n>_REPORT.md`; the lead reviews before you go on)

**1. Model** (no rig, no textures), A-pose as the masters, hands open and relaxed. Stage 1 of the guard's brief with its numbers: body IoU ≥ 0.90 per view
(01–04), head IoU ≥ 0.93 on 06/07/08/10, ≥ 30 landmarks per head view within 2.5 % of head height, feature-line overlays, finger-separation
test, finger length ratios, closed shells, dihedral ≤ 35° on smooth surfaces and in the hair, triangles by part, non-manifold / zero-area / hidden-face
counts. Also:
- **Hands:** close-ups of back, palm, thumb side and little-finger side, open and in a **trial fist** round a cylinder of the staff's grip radius.
- **Arm trial:** with a temporary armature put the left arm out to the side with the staff upright, as `clesta0`, and let the right arm hang. Front,
  back and side: bib and cloak lie over the shoulder without a hole, shelf or corner, the arm stays in its opening.
- **Neck trial:** head turned 60° and pitched ±35°: no gap at the collar, hair does not sink into it visibly.
- **Leg trial:** one thigh 40° forward: front panel, slit, cloak and leg stay separate layers.
- Clay renders: five body views, five head views (as `review/head_pairs.png` beside the desaturated masters), the cloak alone from the inside,
  master overlays at 50 %, a side-by-side with the installed model, and a line-up with the LOD0 of pfem, gua and (if exported) pman at true game scale
  (model metres × binding scale). Look at all of them at full size and fix what is wrong before you report.

**2. Rig and clips.** Three bones per finger, forearm twist, half-joint helpers, skirt chains that respect the slits, and cloak chains of at least
four links. Cloak and skirt motion is simulated against the body and baked, then checked; loops must close.
- **Attack** stays the library throw that was chosen for staff plus one free hand ("Spell Cast": the staff arm thrusts and the ring points at the target at
  the release, as `cleattb–c`). **Cast** stays its mirror: the free right palm thrusts at the target and the staff stays carried. Retarget them
  afresh on your body with the fixes of `library_clips.py` (feet planted, knees in their bend plane, pelvis turn shared with the spine).
- Audition the rest per role (G1): Standing with the staff planted upright beside him, arm out but relaxed as in `clesta0` (lower the elbow a little if
  the arm looks stiff), ankles 0.18–0.26 m apart, toes out ≤ 15°; Walking and Jog with the staff carried upright and swinging a little, its foot clear of the
  ground; Hit with the free arm coming up before the face (`clewina–d`); Fidget small and priestly; Death sways, buckles, falls forward (`cledyi*`).
- Gates as the guard's stage 2: arm and hand gate, every clip at half frames with zero penetrations of hands, arms, legs, staff, tunic and cloak,
  grip gate in every frame, shoulders level within 1 cm in Standing, floor ±2 cm, head-look extremes over Standing, Death and Dead with cloak and skirt
  lying on the body and no view into empty clothes from nine eye-level views at 3, 4 and 5 m, `claude_shared/postprocess/gait_gate.py` limits.
- Contact strips of every clip, front, side and back, a turntable of Standing, and both hands close up in every clip.

**3. UVs and textures.** As the guard's stage 3. Clay close-up of head and hands before the UV freeze. Claim with `--identity mm6:cle_astra --budget 60`; body and
head retexture at 4K on frozen UVs, one draw each, 60 credits at most, release at the end, stop on HTTP 402. Woven wool for cloak and tunic, leather, worn gold,
no painted frown, one skin colour over head, neck and hands, strands in the hair, no line painted across the back of the cloak, no thin black lines, tier colour
also on trims, slit edges and hem insides.

**4. Runtime GLB and review.** As the guard's stage 4. Judge brightness and far LODs under the game's light. Targets measured on the installed model in the game
(`before/01-close.png`, Rec.709 luma 0–255): tunic A 92, B 74, C 110; bib A 111, B 177, C 59; keep within ±12 % unless the sprite clearly says otherwise.
Every LOD keeps LOD0's mean colour, with fine contrast fading out. Review viewer with the staff attached.

Note on the masters: the alpha has faint stray pixels at the canvas edge; threshold it (about 128) before measuring.
