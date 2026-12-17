# Codex brief: HD master references for the Fire Elemental family (Maestro `xm1040`-`xm1042`) (`rob_fire_elemental`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind N (coordinator, 2026-12-10), a new model). Procedure:
`level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_fire_elemental_claude/references_hd/`. Do not
edit any other file, do not run builds, do not call Meshy.

Base project: none (new model).

## Tiers

Masters of the humanoid FIGURE only: the flames come from MM6's fire shells (`mm6_fie1_claude`), so no flame, fire or glow is drawn. Tier A (`xm1040`): these masters, the charred woman with flame hair. Tier B (`xm1041`, a molten man in yellow fire) and C (`xm1042`, a dark blue man with violet lightning cracks) are men in Maestro; with one mesh they become later edits of tier A's selected masters into `tier_b/` and `tier_c/` (tier A's body, their own paint), a difference from Maestro for the coordinator to confirm. Lane L8 holds the project lease; L1 writes only `references_hd/`.

## Runs

- **RUN 1** (this brief + the inputs below): generate ONLY `00_three_quarter.png`. Stop after it, with the records.
- **RUN 2** (later, after Claude's gate): generate `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`
  with the selected `00_three_quarter.png` as input 1, so all five show the same creature, pose and proportions.
- At most ONE corrective regeneration per view. Then select the better draft and stop.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude zeroes
  the RGB under alpha 0 afterwards).

## Inputs

RUN 1:
1. `level_generation/creatures/rise_of_baa/native/xm1040/standing_views.png`: the ORIGINAL five-view sheet of the
   creature's first standing frame, left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter,
   4 back. Transparent PNG: the transparent/empty area (palette index 0) is background, not creature.
   **Design, anatomy and palette authority** (not pose). In view 0 the creature faces the camera, so ITS right side
   is on the IMAGE LEFT. Views 1-3 turn its RIGHT side toward the camera (view 2 faces image right).
2. `level_generation/creatures/rise_of_baa/native/xm1040/attack_front.png`: view 0 of every attack frame (face and
   details again; any weapon or effect is reference only and is NOT drawn).

RUN 2: 1. the selected `references_hd/00_three_quarter.png`; 2. and 3. the two images above.

## Deliverables (transparent background, 1024 x 1536 portrait, unresized image-generation returns)

| File | View |
|---|---|
| `00_three_quarter.png` | front-right three-quarter (its right side turned toward the camera, like native view 1), camera at chest height, slightly above |
| `01_front.png` | straight in front; its RIGHT side on the IMAGE LEFT |
| `02_back.png` | straight behind; its RIGHT side on the IMAGE RIGHT |
| `03_left.png` | pure 90-degree profile of its LEFT side: it faces IMAGE LEFT |
| `04_right.png` | pure 90-degree profile of its RIGHT side: it faces IMAGE RIGHT |



Also write `generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason, superseded
runs) and, after RUN 2, a `selected_views_review.png` contact sheet of the five selected views. Keep raw drafts in
`references_hd/raw/`.

## Prompt content (adapt per view)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. A faithful high-definition reconstruction of an EXISTING game creature,
a fire elemental's body (a humanoid figure that burns), from the supplied original low-resolution pre-rendered sprites, as a 3D modelling reference. Not a new
design. ONE complete creature, whole body in frame, centred, generous margins (at least 40 px), near-orthographic
camera, transparent background, no floor, no shadow, no scenery, no text. Even soft neutral studio light (no dramatic
or coloured light, no rim glow) that still shows form. Credible, fully three-dimensional sculpt with semi-realistic
game materials and sharp fine detail.

Identity (from the native frames):
- A slim athletic adult woman's figure, normal human proportions, smooth sculpted body without
  clothing detail or anatomical detail (like a statue: a smooth chest, no nipples, a smooth groin).
- Skin: CHARRED dark brown-black like cooling lava rock, with thin glowing ORANGE-red cracks in sparse swirling lines
  over the body (painted, no light cast), darker on the back.
- Head: a calm face with closed-looking dark eyes; HAIR of long swept-back RED-orange locks like flames, streaming up
  and back from the head to about one head-height above it (solid sculpted hair, no fire).
- Hands: five fingers each, slim, separated; feet: bare, toes pointed.

Pose (identical in all five views): Floating A-pose: arms about 35 degrees from vertical, elbows slightly bent, hands open and empty, palms
toward the thighs; legs straight and together-ish with a small gap, feet pointed DOWN (toes toward the floor, as if
hovering); head level, looking forward.

Do NOT: draw flames, fire, sparks, smoke or glow around the body; add clothing or armour; add anatomical detail;
raise a knee; change the colours (charred dark skin, orange cracks, red flame hair); crop the hair tips, hands or
feet.

Checks per image (re-run before selecting): a smooth charred woman's figure with sparse orange cracks; red flame-like hair streaming up and back;
five fingers per hand, empty and open; feet pointed down; no fire around the body; whole body inside the frame with margins; true transparent
background (no checkerboard, no grey card, no shadow); 1024 x 1536 portrait; for RUN 2, the same pose, proportions and details as
the selected 00, and the side views facing the stated direction.
