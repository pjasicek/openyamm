# Codex brief: HD master references for the Baa witch (Coven Witch 775, Witch of Baa 776) (`rob_witch`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind N4, a new model). Procedure:
`level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_witch_claude/references_hd/`. Do not
edit any other file, do not run builds, do not call Meshy.

Base project: none (new model).

## Tiers

Tier A, Coven Witch (`xm1220`): these masters. Tier B, Witch of Baa (`xm1221`), differs in outfit (a purple armoured top with green-gem pauldrons, a navy skirt, red hair): a later edit of tier A's selected masters into `tier_b/` (same body and outline, its own paint), a separate paint on the same mesh. The Succubus (`xm1222`) is a variant of this mesh with horns (ORCHESTRATOR.md §4.2 N4): the head must leave room for horns, so the hair stays close to the skull on top. The staff is a prop.

## Runs

- **RUN 1** (this brief + the inputs below): generate ONLY `00_three_quarter.png`. Stop after it, with the records.
- **RUN 2** (later, after Claude's gate): generate `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`
  with the selected `00_three_quarter.png` as input 1, so all five show the same creature, pose and proportions.
- At most ONE corrective regeneration per view. Then select the better draft and stop.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude zeroes
  the RGB under alpha 0 afterwards).

## Inputs

RUN 1:
1. `level_generation/creatures/rise_of_baa/native/xm1220/standing_views.png`: the ORIGINAL five-view sheet of the
   creature's first standing frame, left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter,
   4 back. Transparent PNG: the transparent/empty area (palette index 0) is background, not creature.
   **Design, anatomy and palette authority** (not pose). In view 0 the creature faces the camera, so ITS right side
   is on the IMAGE LEFT. Views 1-3 turn its RIGHT side toward the camera (view 2 faces image right).
2. `level_generation/creatures/rise_of_baa/native/xm1220/attack_front.png`: view 0 of every attack frame (face and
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
a sorceress, from the supplied original low-resolution pre-rendered sprites, as a 3D modelling reference. Not a new
design. ONE complete creature, whole body in frame, centred, generous margins (at least 40 px), near-orthographic
camera, transparent background, no floor, no shadow, no scenery, no text. Even soft neutral studio light (no dramatic
or coloured light, no rim glow) that still shows form. Credible, fully three-dimensional sculpt with semi-realistic
game materials and sharp fine detail.

Identity (from the native frames):
- A tall slim adult woman, normal human proportions (head about one-eighth of body height), light warm skin,
  a calm stern face, green-grey eyes, dark red lips.
- Hair: long wavy golden-BLONDE hair, centre parted, lying close to the skull on top and falling over the shoulders
  and down the back to the shoulder blades.
- Top: a fitted dark RED-burgundy armoured bodice (fully covering the chest, a modest fantasy-armour cut) with thin
  GOLD ornamental metal filigree lines like glowing cracks over it; small pointed dark red shoulder guards.
- Arms: long dark red gloves to above the elbow, overlaid with the same gold filigree lines; bare upper arms.
- Waist: a dark red belt with a gold clasp; from it a long dark RED skirt of two wide panels open at the front centre
  (a narrow gap showing the legs), falling to the floor, with a darker red damask pattern and black edges.
- Legs: dark red leggings with gold filigree lines; knee-high dark red boots.
- Hands: five fingers each, slim, separated, with dark red nails.

Pose (identical in all five views): A-pose: arms about 35 degrees from vertical, elbows slightly bent, both hands open and EMPTY with fingers
relaxed and slightly spread, palms facing the thighs; legs straight, feet about shoulder width apart (the skirt
panels hang straight down around them); head level, looking forward.

Do NOT: draw the staff, the fire orb or any held object; draw any glow, sparks or fire; add a hood, hat, horns or a
cape; change the colours (blonde hair, dark red outfit, gold filigree); show more skin than the stated cut; crop the
hair, hands, skirt hem or feet.

Checks per image (re-run before selecting): long blonde hair close on top; the red armoured bodice and shoulder guards; the gold filigree on bodice,
gloves and leggings; the two-panel floor-length skirt open at the front; five fingers per hand, empty and open; whole body inside the frame with margins; true transparent
background (no checkerboard, no grey card, no shadow); 1024 x 1536 portrait; for RUN 2, the same pose, proportions and details as
the selected 00, and the side views facing the stated direction.
