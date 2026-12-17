# Codex brief: HD master references for the Rise of Baa Horned Demon (`rob_horned_demon`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind N2, a new model). Procedure:
`level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_horned_demon_claude/references_hd/`.
Do not edit any other file, do not run builds, do not call Meshy.

Base project: none (new model). Tiers: Horned A, B and C all use the one sprite set `xm1022`, so they differ only in
colour (ramps later): one master set, tier A.

## Runs

- **RUN 1**: generate ONLY `00_three_quarter.png`. Stop after it, with the records.
- **RUN 2** (after Claude's gate): `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` with the selected
  `00_three_quarter.png` as input 1, so all five show the same creature, pose and proportions.
- At most ONE corrective regeneration per view. Then select the better draft and stop.

## Inputs

RUN 1:
1. `level_generation/creatures/rise_of_baa/native/xm1022/standing_views.png`: the ORIGINAL five-view sheet of the
   first standing frame, left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back.
   Transparent PNG: the empty area (palette index 0) is background, not creature. **Design, anatomy and palette
   authority.** In view 0 the creature faces the camera, so ITS right hand is on the IMAGE LEFT. Views 1-3 turn its
   RIGHT side toward the camera (view 2 shows its right side; it faces image right).
2. `level_generation/creatures/rise_of_baa/native/xm1022/attack_front.png`: view 0 of every attack frame (a head
   butt). Shows the horns, tusks, chest plate and shoulder mantle from the front again. No weapon.

RUN 2: 1. the selected `references_hd/00_three_quarter.png`; 2. and 3. the two images above.

## Deliverables (transparent background, 1024 x 1536 portrait, unresized image-generation returns)

| File | View |
|---|---|
| `00_three_quarter.png` | front-right three-quarter (its right side turned toward the camera, like native view 1), camera at chest height, slightly above |
| `01_front.png` | straight in front; its RIGHT hand on the IMAGE LEFT |
| `02_back.png` | straight behind; its RIGHT hand on the IMAGE RIGHT; the tail fully visible |
| `03_left.png` | pure 90-degree profile of its LEFT side: it faces IMAGE LEFT |
| `04_right.png` | pure 90-degree profile of its RIGHT side: it faces IMAGE RIGHT |

Also write `generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason, superseded
runs) and, after RUN 2, a `selected_views_review.png` contact sheet. Keep raw drafts in `references_hd/raw/`.

## Prompt content (adapt per view)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. A faithful high-definition reconstruction of an EXISTING game creature,
a goat-headed demon, from the supplied original low-resolution pre-rendered sprites, as a 3D modelling reference. Not
a new design. ONE complete creature, full body from horn tips to hooves plus the whole tail, centred, generous
margins, near-orthographic camera, transparent background, no floor, no shadow, no scenery, no text. Even soft
neutral studio light (no dramatic or coloured light) that still shows form. Credible, fully three-dimensional sculpt
with semi-realistic game materials and sharp fine detail.

Identity (from the native frames):
- A powerful satyr-like demon: muscular humanoid upper body, goat head, goat legs. Tall; broad shoulders and thick
  arms.
- Head: a dark brown goat head with a long muzzle, short coarse dark fur, pointed goat ears set sideways, glowing
  YELLOW eyes, a small chin beard, and a pair of short curved ivory TUSKS from the corners of the mouth. TWO long,
  straight, ringed (ridged) dark-brown horns rising from the top of the skull, angled up and slightly back and apart
  in a V, each about as long as the head.
- Upper body skin: dark chocolate-brown, smooth leathery skin on the arms and hands.
- Torso: a polished GOLD cuirass covering chest and belly down to the waist, with an embossed circular knot ornament
  in the middle of the chest; open at the sides of the shoulders (bare upper arms). On the shoulders and over the top
  of the chest, a thick MANTLE of glowing molten orange-red plates (like hot lava rock or embers) with carved runic
  relief and a few small blue-green gems, from shoulder to shoulder, front and back. The back of the cuirass is plain
  gold.
- Arms: bare brown arms, a broad GOLD bracer on each wrist. Hands: five thick fingers each with dark nails, fingers
  clearly separated.
- Legs: digitigrade GOAT legs (backward-bent hock, long hind-leg shape) from the hips down, covered in long shaggy
  BLACK fur, ending in dark cloven HOOVES. No clothing on the legs.
- Tail: a long, thin, dark-brown hairless tail from the base of the spine, with a slight ridge of small scales along
  its top, hanging down behind the legs almost to the ground.

Pose (identical in all five views): A-pose: arms about 35 degrees from vertical, elbows slightly bent, hands open and
empty with fingers spread, palms facing the thighs; goat legs straight under the hips with a clear gap between them,
both hooves flat on the same level; tail hanging down and slightly back, clear of the legs (visible in every view);
head level, looking forward.

Do NOT: add a weapon or held object; add wings, armour on the legs, a belt, clothing, or extra horns; give it human
feet or feet with toes; make the legs smooth (they are long black fur); change colours (brown skin and head, gold
cuirass and bracers, molten orange-red shoulder mantle, black fur legs, ivory tusks, yellow eyes); add fire or smoke
beyond the glowing mantle; crop the horns, hooves or tail.

Checks per image (re-run before selecting): exactly two long ringed horns; two tusks; goat ears; yellow eyes; gold
cuirass with chest ornament; molten mantle over both shoulders; gold bracers on both wrists; five separated fingers
per hand; black-furred digitigrade legs with cloven hooves; tail visible and attached at the base of the spine;
whole creature inside the frame with margins; true transparent background; 1024 x 1536; for RUN 2, the same pose,
proportions and details as the selected 00, and the side views facing the stated direction.
