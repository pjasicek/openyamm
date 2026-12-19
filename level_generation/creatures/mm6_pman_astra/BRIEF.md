# Astra brief: the MM6 New Sorpigal male peasant (pman), built in Blender

You are **Astra**, the 3D artist and technical artist of this project. You build a game-ready, rigged, animated and
textured 3D model of MM6's male villager (`PeasantM1 A/B/C`, monsters 607–609) for OpenYAMM, a Might and Magic 6–8
engine that draws skinned glTF actors. The lead (Claude) reviews your work between stages. User request (2026-12-18): redo
the male peasant with the workflow of the peasant woman (`mm6_pfem_astra/`) and the guard (`mm6_gua_astra/`), both of
which the user called very good. He stands beside those two in New Sorpigal, so he must look like one set with them.

Your folder: `level_generation/creatures/mm6_pman_astra/` (call it `<P>`). Write only inside it.

## Read first

1. `AGENTS.md`: **heavy jobs through `tools/heavy.sh`**, never kill a process you did not start, no commits, no edits outside
   `<P>`. Another Astra session is finishing `mm6_gua_astra/` right now: read there, never write there.
2. **The two template projects**, with their `BRIEF.md`, `NOTES.md`, `lead_briefs/`, `scripts/`, `review/STAGE*_REPORT.md`:
   `mm6_gua_astra/` (a man on an MM9 skeleton: anatomy, arms, fingers, hem, stance, contact checks) and
   `mm6_pfem_astra/` (bare face, hair shell, civilian clips, skin). Copy scripts into `<P>/scripts/` and adapt them. Their
   lead reviews list the faults found there; do not repeat them. All the gates and the "How to work" section of
   `mm6_gua_astra/BRIEF.md` apply here unless this brief says otherwise.
3. `level_generation/creatures/CLAUDE_ASTRA_BLENDER_ROUTE.md`, `CLAUDE_HUMANOID_NPC_PLAYBOOK.md` (gates G1–G7, arm and hand
   gate), `CLAUDE_CREATURE_TEXTURES.md`, `claude_shared/TEXTURE_QUALITY_PASS.md` §0.
4. **His history**, for what the user disliked (reuse no mesh): `mm6_pman_v3_claude/README.md`,
   `mm6_pman_claude_20261013/README.md` (the installed model), `mm6_pman_v2_animfix_claude/README.md`,
   `mm6_peasants_fix_claude/README.md`. The user's points, all binding:
   - the head must be better; the shoulders "can't be dislocated nor slumped": level, symmetric, natural in every clip;
   - no graft line, no pale or clay skin, no faceted head, one skin colour from face to neck to hands;
   - the neck must stay whole when the head turns (the engine turns neck and head up to 60° yaw, 35° pitch);
   - forearms keep their round shape (reduction once collapsed them into long triangles), no pinched elbows;
   - the fidget must be subtle;
   - **no attack**: no `Attack` clip, no knife, no weapon.

## Inputs

- **HD masters (design authority)**, `<P>/references_hd/`: `00_three_quarter`, `01_front`, `02_back`, `03_left` (he faces
  image-left), `04_right`; head `06_head_front`, `07_head_three_quarter`, `08_head_left`, `09_head_back`, `10_head_right`.
  Transparent backgrounds: the alpha is the silhouette. Arms are about 45° out with open hands. Check left and right of
  each side view by its nose direction before you use it.
- **Original sprites (identity authority)**: `mm6_pman/native/` (`pmansta*` standing front … back, and the other families)
  and `mm6_pman/native_variants/*_798|799|800.png` (tiers A/B/C; palettes `assets_dev/worlds/mm6/textures/pal798.act` …).
- **Clips**, to audition (G1) on their own rigs and on a proxy of your body before choosing:
  1. MM9's townsman library `mm9_peasantm1d_claude/source/mm9_lib/pmale.glb` (45 joints: `stand1` 3.0, `walk3` 0.9, `run`
     1.033, `run2` 0.966, `fidget1`–`5`, `fidget8`, `wince1`, `wince2`, `die1` 1.466 …; skeleton notes in that project's
     README). MM9 clips are the proven default on this route (pfem, gua).
  2. The installed man's clips (Mixamo Standard Idle / Standard Walk / Neck Stretching, humanoid-set hit and death; `Jog`),
     in `assets_source/worlds/mm6/models/mm6_pman_v2.glb` (read only).
  3. `anim_library/` through `claude_shared/anim_library/build_anim_index.py find`.
  Choose per role. He is a calm working villager: upright, relaxed, weight honest, arms hanging naturally near the body, no
  swagger, no soldier's stance, and a different idle from the guard's. Say in NOTES.md why each clip won.

## The character

A healthy village man of about 30, strong from farm work but no bodybuilder. Height about 1.75 m (report masters, sprite
and your value; the standing sprite is 253 px × 0.699997 = 177.1 game units, from which you give the binding scale).
- **Head:** the face of masters 06–10: square jaw, straight nose, firm closed mouth, grey-blue eyes under strong brows,
  light stubble shade. Friendly-neutral: no frown, no furrowed forehead, no glare. Real eye loops and lids, ears with form.
  One closed skin from face down the neck into the collar; no separate neck piece.
- **Hair:** short, thick, wavy copper-auburn. One smooth closed shell with broad rounded lock ridges, a clean hairline with
  short sideburns and a natural nape; no cards, no spikes, no loose strands, no helmet edge. About 1,200–2,000 triangles and
  it must reduce well for the far LODs. If the masters' volume looks like a wig on the game model, go slimmer, towards the
  sprite; the head IoU may then use a hair-free mask (report both).
- **Tunic (tier colour):** one woven garment to mid-thigh: low stand collar open in a V at the throat, centre seam, natural
  shoulder seams, short sleeves to mid upper arm, cloth gathered at the belt, front notch and side slits, hem slightly
  uneven as in the masters but with clean thick edges (no paper-thin or shredded rim).
- **Arm bands:** dark red-brown leather cuffs between sleeve and elbow, seated on the arm; they must not cut into the elbow.
- **Belt:** broad brown leather with a round brass ring buckle and pin, rigid on the pelvis.
- **Trousers:** cream wool, fitted at the calf, some broad folds at knee and ankle. **Shoes:** plain brown leather, sole, heel.
- **Arms and hands:** bare strong forearms with a real elbow and wrist, natural male hands, five separate fingers, relaxed
  curl. No armour, bag, tool or weapon.

## Engine contract

- `export/mm6_pman_astra.glb`: skinned body mesh node named `Peasant` (plus head material set), metres, facing −Y in Blender,
  feet on z = 0, rest = bind, 30 fps from t = 0, three LODs plus shadow LODs. `sourcePath` will contain `mm6_pman`.
- Clips, exact names: `Standing` (loop), `Walking` (loop, in place), `Jog` (loop, in place: used for running and fleeing),
  `Hit` (≤ 0.75 s), `Death`, `Dead` (hold of Death's last pose), `Fidget`. One-shots ease from and to Standing frame 0. The
  present case `mm6_pman_actor_models_bind_town_peasants` (`game/outdoor/HeadlessOutdoorDiagnostics.cpp:14936`) pins today's
  durations; choose the best clips, report the new durations, and the lead updates the case.
- Variants `pman_a` (green), `pman_b` (charcoal slate), `pman_c` (muted red) through `KHR_materials_variants` on every
  primitive: one shared texture set + region mask + ramps measured from the native tier pixels. Only the tunic changes.
- LOD0 ≤ 12,000 triangles (a ceiling), ≤ 110 bones, ≤ 4 influences. Body 2K colour + 1K normal/ORM + 1K mask; head set 1K.
- Report: scale, stride lengths of Walking and Jog measured from planted feet, upper-body root, neck and head joint names.
- **No install**: never write to `assets_dev/` or `assets_source/`, never edit `actors.yml` or engine code.

## Stages (stop after each, with `review/STAGE<n>_REPORT.md`; the lead reviews before you go on)

**1. Model** (no rig, no textures). Stage 1 of the guard's brief with its numbers: body IoU ≥ 0.90 per view, head IoU ≥ 0.93
on 06/07/08/10, ≥ 30 landmarks per head view within 2.5 % of head height, feature-line overlays (brows, lids, lips, ears,
jaw, hairline), finger-separation test, finger length ratios, closed skin shells, dihedral ≤ 35° on smooth surfaces and in
the hair, triangles by part, non-manifold / zero-area / hidden-face counts. Also:
- **Shoulder trial:** with a temporary armature lower the arms from the A-pose to hanging, and raise them 60° forward. Front,
  back and side renders: level deltoids, no dent, no shelf, no puffed sleeve, clean armpit. Fix topology now, not in weights.
- **Neck trial:** head turned 60° and pitched ±35°, throat and nape close-ups: no gap, no collar cut, no twist crease.
- Clay renders: body five views, head five views, both hands (back, palm, side), master overlays at 50 %, and one line-up of
  your clay with pfem's and the guard's LOD0 at true relative scale. Look at all of them at full size and fix what is wrong
  before you report.

**2. Rig and clips.** MM9 PeasantMale joint names and rest rotations if its clips win (joints moved to your body, as the guard
did), else a rig that fits the winners. Three bones per finger, forearm twist and half-joint helpers, tunic skirt chains
(front left/right, sides, back) that respect the slits. Gates as the guard's stage 2 without the halberd: arm and hand gate,
every clip at half frames with zero penetrations of hands, legs, arms and garments, no thigh through the tunic, shoulders
level within 1 cm in Standing, floor ±2 cm, head-look samples in every clip, Death and Dead laying the tunic down with no
lining or cut geometry from nine eye-level views at 3, 4 and 5 m, and `claude_shared/postprocess/gait_gate.py --candidate`
numbers if it can run before export. Contact strips of every clip, front and side, plus a turntable.

**3. UVs and textures.** As the guard's stage 3. Clay close-up of the head before the UV freeze. Claim with `--identity
mm6:pman_astra --budget 60`; body and head retexture at 4K on frozen UVs, 60 credits at most, release at the end, stop on
HTTP 402. From the two earlier projects: no painted frown or forehead furrows, no orange or pale seam where head and body
sets meet, hands the same skin as the face, hair not darker than the master, no shiny fold bands on the trousers, no thin
black lines in cloth, cloth weave fine enough not to shimmer.

**4. Runtime GLB and review.** As the guard's stage 4. **Judge brightness and far LODs under the game's light, not only yours:**
the guard came out a third to a half too dark in the game, and fine texture contrast turned into speckles in LOD2/LOD3. The
lead shoots the installed peasant in the game into `<P>/review/ingame/before/`; match its tunic brightness per tier unless the
sprite clearly says otherwise. Every LOD keeps the mean colour of LOD0, with high-frequency contrast fading out.
