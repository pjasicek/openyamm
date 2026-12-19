# Astra brief: the MM6 mage with staff (pmn2), built in Blender

You are **Astra**, the 3D artist and technical artist of this project. You build a game-ready, rigged, animated and textured 3D
model of MM6's staff mage (`PeasantM2 A/B/C`: Apprentice Mage, Journeyman Mage, Mage; monsters 610–612) for OpenYAMM, a Might
and Magic 6–8 engine that draws skinned glTF actors. The lead (Claude) reviews your work between stages. The installed model is
stubby and cartoonish: short legs, big head, flat boots, a faceted mantle, pale smooth arms. The new one stands beside the
peasant woman, the guard and the male peasant you built, and must look like one set with them.

Your folder: `level_generation/creatures/mm6_pmn2_astra/` (call it `<P>`). Write only inside it.

## Read first

1. `AGENTS.md`: **heavy jobs through `tools/heavy.sh`**, never kill a process you did not start, no commits, no edits outside
   `<P>`. Another Astra session is finishing `mm6_pman_astra/` right now: read there, never write there.
2. **Your template projects**, with `BRIEF.md`, `NOTES.md`, `lead_briefs/`, `scripts/`, `review/STAGE*_REPORT.md`:
   `mm6_pman_astra/` (man's face, jaw, hair, bare forearms, tunic skirt chains, shoulders: the closest) and `mm6_gua_astra/`
   (right fist on a shaft, two-handed blows, contact and grip checks, trousers). Copy scripts into `<P>/scripts/` and adapt them.
   Their lead reviews list the faults found there; do not repeat them. The gates and "How to work" of `mm6_gua_astra/BRIEF.md`
   apply here unless this brief says otherwise.
3. `CLAUDE_ASTRA_BLENDER_ROUTE.md`, `CLAUDE_HUMANOID_NPC_PLAYBOOK.md` (gates G1–G7, arm and hand gate),
   `CLAUDE_CREATURE_TEXTURES.md`, `claude_shared/TEXTURE_QUALITY_PASS.md` §0 (all in `level_generation/creatures/`).
4. **His history** (reuse no mesh): `mm6_pmn2_claude/README.md`, above all the user reviews. Binding points from the user:
   - hands were deformed and feet not flat: clean fists, soles flat on the ground in stance;
   - **wrists**: a bent or twisted wrist on the staff reads as broken (Standing and Walking ≤ 16° bend, Jog ≤ 25°);
   - the raised right arm went **through the head**, and the staff flipped and hands spun between frames in the attack;
   - shoulders were too high in every clip: level, relaxed, no shrug;
   - the free hand floated beside the hip; the staff belongs in his RIGHT hand;
   - tier colour must not bleed onto neck, hips or leather, and no other tier's colour may remain at collar or hem.

## Inputs

- **HD masters (design authority)**, `<P>/references_hd/`: body `00_three_quarter`, `01_front`, `02_back`, `03_left` (he faces
  image-left), `04_right`; head `06_head_front`, `07_head_three_quarter`, `08_head_left`, `09_head_back`, `10_head_right`.
  In `00` and `07` he faces image-left: the camera stands in front and to HIS LEFT (his left ear shows). In `03`/`08` he faces
  image-left, in `04`/`10` image-right. Alpha ≥ 0.5 is the silhouette. Near-transparent pixels hold glow and stray red: flatten every
  master on neutral grey with that alpha before you compare colours or send it to Meshy. The lead gated the set (2026-12-18): identity,
  hands, sides and costume agree. The body views differ by up to 2 % in figure height; normalise each by its own bounding box.
- **Original sprites (identity authority)**: `mm6_pmn2/native/` (`pmn2sta*` standing front … back, `pmn2wa*` walk, `pmn2at*`
  attack, `pmn2wi*` hit, `pmn2de*` death; `pmn2fi*` idle) and `mm6_pmn2/native_variants/*_801|802|803.png`
  (tiers A red, B green, C blue). Sheets: `<P>/review/inputs/native_standing.png`, `native_tiers.png`, `native_actions.png`.
- **Installed model, read only:** `assets_source/worlds/mm6/models/mm6_pmn2.glb` and `mm6_pmn2_staff.glb`.
  In the game: `<P>/review/ingame/before/`, `before_fight/` (`sheet.png`).
- **Clip sources**: the installed clips (their solving scripts in `mm6_pmn2_claude/scripts/`: `carry_staff.py`,
  `attack_staff.py`, `smooth_attack.py`, `author_hit.py`, `death_staff.py`, `staff_audit.py`; the Jog from
  `gait_rollout_20261031/h04/`), the male peasant's fitted clips, MM9 libraries, and `anim_library/`
  (`claude_shared/anim_library/build_anim_index.py find --weapon staff`).

## The character

A strong, imposing hedge mage of about 45, grave and calm. **1.80 m** to the top of the hair (the standing sprite is 257 px ×
0.699997 = 179.9 game units: report sprite, masters and your value, and the binding scale). About 7.5 heads tall, legs half of his
height: **long legs and a normal head are the first thing that must improve.**
- **Head:** the face of masters 06–10: broad cheekbones, strong straight nose, deep-set dark brown eyes, thick nearly level brows,
  closed level mouth in the beard. Serious, not angry: no frown, no furrows. Real eye loops, lids, ears.
- **Beard and hair:** beard, moustache and sideburns are one smooth closed volume that grows from the skin, with broad lock ridges
  and an irregular lower edge; the lips show. Hair: dark, combed back, falling to the nape in one full mass, ears partly covered, a
  natural hairline. No beret, helmet rim, shards, cards or loose strands. Hair and beard together about 2,000–2,800 triangles.
  **Hair and beard must live with the mantle:** they rest on it or clear it when the head turns 60° and tilts 35°.
- **Mantle (tier colour):** shoulder cape of coarse wool with a low folded collar in a shallow V. Covers the shoulders to mid upper
  arm, curves across the chest in front, falls longer behind in a rounded point to the lower shoulder blades. A thick clean hem,
  a few broad, soft, uneven folds. It is a loose cloth over the deltoids, not a disc or a collar plate: no facets, no shelf.
- **Jerkin:** sleeveless dark brown leather, close on the torso with soft horizontal creases, flared skirt to mid-thigh, plain hem.
  **No front slit and no seam in front** (the installed model shows trouser colour through a slit; the sprite has none).
- **Rope belt:** thin ochre rope, simple knot in front, two short hanging ends; a small round cloth pouch (tier colour) on a short
  cord at each side in front of the hip. Real geometry, cheap (rope as a 5–6 sided tube, twist in the texture).
- **Trousers (tier colour):** wool, fitted on the thigh, softly bloused over the boot tops just below the knee.
- **Boots:** smooth black leather, knee-high, shaped to calf and ankle, a real foot with toe box, instep, thin sole and low heel.
- **Arms:** bare strong upper arms and elbows, plain black leather bracers from the wrist to mid-forearm, real hands.
- **Staff:** the sprite's, about 0.94 of his height, rough pale brown wood, a swollen natural club head at the top, a thinner worn foot.
  Rebuild it: knots and slight bends instead of a smooth pole. Same frame as today's GLB (origin at the grip, +Y towards the
  head in glTF), ≤ 600 triangles, own LODs. Keep the straight grip zone round so the fist fits.

## Engine contract (a drop-in for `assets_dev/worlds/mm6/models/actors.yml`, also bound three times in `xeen/models/actors.yml`)

- `export/mm6_pmn2_astra.glb`: skinned body mesh node named **`Mage`** with a body and a separate head material, metres, facing −Y in
  Blender, feet on z = 0, rest = bind, 30 fps from t = 0, three LODs plus shadow LODs. LOD0 ≤ 12,000 triangles (a ceiling), ≤ 110
  bones, ≤ 4 influences.
- Node names the binding uses, keep them: `mixamorig:Spine` (upper-body root), `mixamorig:Neck`, `mixamorig:Head`, `Staff` (under
  `mixamorig:RightHand`, the attachment node), `Socket_Staff_Head` (under `Staff`, at the middle of the club head),
  `Socket_Palm_Left`, `Socket_Palm_Right`, `StaffTip`. The other joints are yours: three per finger, forearm twist, half-joint
  helpers, jerkin skirt chains, a few mantle joints (front, back point, both shoulders), one short chain per pouch and rope end.
- Clips, exact names, durations as installed (±0.01 s): `Standing` 2.0 (loop), `Walking` 1.0417 (loop), `Jog` 0.74 (loop, the chase),
  `Running` 0.6667 (loop), `Attack` 1.2083, `Cast` 1.2083, `Hit` 0.75, `Death` 1.4167, `Dead` (hold). Plus a new `Fidget`, 2.5–4 s.
  The fidget role plays Standing today. If a duration hurts the motion, say so with your proposal; the lead can change the binding.
- Impact at 0.98 s in Attack and Cast: the bolt leaves the staff head then.
- Variants `pmn2_a` (red), `pmn2_b` (green), `pmn2_c` (blue), `pmn2_d` (violet; not in the sprites, keep the installed ramp idea)
  through `KHR_materials_variants` on every primitive: materials `Mage_A` … `Mage_D` share one base image and one region mask and
  differ only in ramps. Only mantle, pouches and trousers change. The **head material has no ramps** and serves all tiers.
- `export/mm6_pmn2_staff_astra.glb`: the staff with its own small texture set, no tier colour, the same four variants or none.
- Textures: body 2K colour, 1K normal, ORM and mask; head set 1K; staff 256 × 1024.
- **No install**: never write to `assets_dev/` or `assets_source/`, never edit `actors.yml` or engine code.

## Stages (stop after each, with `review/STAGE<n>_REPORT.md`; the lead reviews before you go on)

**1. Model** (no rig, no textures), in the masters' A-pose. Numbers as the guard's stage 1: body IoU ≥ 0.90 per view, head IoU ≥ 0.93
on 06/07/08/10, ≥ 30 landmarks per head view within 2.5 % of head height, feature-line overlays (brows, lids, nose, lips, ears, hairline,
beard edge), finger separation, finger ratios, closed shells, dihedral ≤ 35° on smooth surfaces and in hair and beard, triangles by part,
non-manifold / zero-area / hidden-face counts. Also, with temporary armatures:
- **Shoulder trial:** arms hanging; right arm in the sprite's staff carry (upper arm out, elbow bent about 90°, fist at chest height);
  both arms raised to hold the staff across the brow (`pmn2atc0`). Front, back, side: the mantle rides over the arms, no arm through
  it, no collapse, clean armpits.
- **Neck trial:** head turned ±60° and pitched ±35°: beard and hair do not cut into the mantle, no gap in the neck.
- **Fist trial** on the staff's grip: whole fingers round the shaft, thumb closed over the index finger, no air, no penetration.
- Clay renders: body five views, head five views beside the desaturated masters (`review/head_pairs.png`), both hands, master overlays
  at 50 %, him in the sprite's standing pose with the staff beside `pmn2sta0`, and a line-up at true relative scale with the LOD0
  of the woman, the guard, the male peasant and the installed mage. Look at all at full size and fix what is wrong before reporting.

**2. Rig and clips.** Audition sources per role (G1) and say in NOTES.md why each won.
- **Standing:** the sprite's stance: staff upright in the right fist, its foot on the ground, held clear of the body to his right
  (the sprite's fist is about 0.45 m out from the shoulder line; nearer is fine if the arm looks calmer, not at the chest), left arm
  hanging relaxed, shoulders level, feet about 0.25 m apart.
- **Walking:** a walking-staff gait, the staff planted with the step and carried between steps. **Jog, Running:** staff carried.
- **Attack and Cast:** the sprite's action. He lifts the staff across his brow, right fist near the head end, **left hand open**
  guiding it, body low; then he sweeps the head end forward at the target, where it must be at 0.98 s; then back to Standing. From the
  front at eye height **his face must be visible in at least 80 % of the frames**, and no arm may pass through head, hair or beard.
  Today both arms cover his face for most of the clip. Attack and Cast may differ: Attack may strike lower and harder, Cast may
  raise the head higher and hold. No spinning staff; hands stay on the shaft or clearly leave it.
- **Hit:** `pmn2wi*`: recoil with the staff as support. **Death:** `pmn2de*`: he topples backwards. The staff leaves the fist only if
  it lands believably; otherwise it lies in his hand, flat on the floor. **Fidget:** small and calm, a look to the side or a shift
  of the grip.
- One-shots ease from and to Standing frame 0.
- Gates as the guard's stage 2, with the staff for the halberd: arm and hand gate, every clip at half frames with zero penetration
  of hands, arms, staff, legs, garments, pouches, hair and beard; grip gate (inside shaft ≤ 0.2 cm); no thigh through the jerkin; staff
  never below the floor; floor ±2 cm; head-look samples in every clip; Death and Dead without a view into empty clothes from nine
  eye-level views at 3, 4 and 5 m; no joint step that reads as a flip. Run `claude_shared/postprocess/gait_gate.py --candidate` if
  it can run before export (targets: walk about 1.25 m/s, run about 2.5 m/s authored speed, so short strides fit him).
- Contact strips of every clip, front and side at the party's eye height, rear rows for Standing and Walking, a turntable.

**3. UVs and textures.** As the guard's stage 3. Clay close-up of the head before the UV freeze. Claim the workspace with
`--identity mm6:pmn2_astra --budget 60`; one body and one head retexture at 4K on frozen UVs (20 credits), 60 at most, release at
the end, stop on HTTP 402. The staff is painted locally, no Meshy. From the earlier projects: no painted frown or forehead furrows,
no seam where head and body sets meet, **one warm tan on face, neck, upper arms, elbows and hands**, muscle form in the arm colour,
hair and beard dark brown as the masters (not grey, not orange), leather with soft wear and no grain, boots not varnished, cloth
weave fine enough not to shimmer, no thin black lines, hem insides in the garment's own colour.

**4. Runtime GLB and review.** As the guard's stage 4, plus the staff attached in the viewer. **Judge brightness under the game's
light:** the lead gives luma targets measured in `review/ingame/before/`. LOD2 and LOD3 use area-averaged patterns and keep LOD0's mean
colour within 3 %.
