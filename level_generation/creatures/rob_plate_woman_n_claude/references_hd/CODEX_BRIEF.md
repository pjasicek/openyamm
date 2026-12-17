# Codex brief: HD master references for the plate-armoured woman, new model (`rob_plate_woman_n`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md`, coordinator item 19 (2026-12-11): the user
approved rebuilding the plate-armoured woman (Veteran 718, Zealot 719, Executioner 723) on Maestro's slim figures as a
NEW model. The installed R version (`rob_plate_woman_claude`, a repaint of the MM6 knight) stays until this replaces
it. Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_plate_woman_n_claude/references_hd/`.
Do not edit any other file, do not run builds, do not call Meshy.

Base project: none (new model, not conformed to any base).

## Tiers

See `TIERS.md`. All three tiers are ONE body, built and posed alike; tier A's `00_three_quarter.png` becomes the Meshy
model input. Tiers B and C are later EDITS of tier A's selected masters (`tier_b/`, `tier_c/`, each with its
`TIER_BRIEF.md`): the same body, pose and limbs, with their own helmet or hair, pauldrons, hip armour, sword and
paint.

## Runs

- **RUN 1** (this brief + the inputs below): generate ONLY `00_three_quarter.png`. Stop after it, with the records.
- **RUN 2** (later, after Claude's gate): generate `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`
  with the selected `00_three_quarter.png` as input 1, so all five show the same figure, pose and proportions.
- At most ONE corrective regeneration per view. Then select the better draft and stop.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude zeroes
  the RGB under alpha 0 afterwards).

## Inputs

RUN 1:
1. `level_generation/creatures/rise_of_baa/native/xm1055/standing_views.png`: the ORIGINAL five-view sheet of tier
   A's first standing frame, left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter,
   4 back. Transparent PNG: the transparent/empty area (palette index 0) is background, not figure.
   **Design, anatomy and palette authority** (not pose). In view 0 she faces the camera, so HER right side is on the
   IMAGE LEFT. Views 1-3 turn her RIGHT side toward the camera (view 2 faces image right).
2. `level_generation/creatures/rise_of_baa/native/xm1055/attack_front.png`: view 0 of every attack frame (face,
   helmet, armour and the sword's shape and grip again).

RUN 2: 1. the selected `references_hd/00_three_quarter.png`; 2. and 3. the two images above.

## Deliverables (transparent background, 1024 x 1536 portrait, unresized image-generation returns)

| File | View |
|---|---|
| `00_three_quarter.png` | front-right three-quarter (her right side turned toward the camera, like native view 1), camera at chest height, slightly above |
| `01_front.png` | straight in front; her RIGHT side (the sword hand) on the IMAGE LEFT |
| `02_back.png` | straight behind; her RIGHT side (the sword hand) on the IMAGE RIGHT |
| `03_left.png` | pure 90-degree profile of her LEFT side: she faces IMAGE LEFT |
| `04_right.png` | pure 90-degree profile of her RIGHT side (the sword side): she faces IMAGE RIGHT |

Also write `generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason, superseded
runs) and, after RUN 2, a `selected_views_review.png` contact sheet of the five selected views. Keep raw drafts in
`references_hd/raw/`.

## Prompt content (adapt per view)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. A faithful high-definition reconstruction of an EXISTING game
character, a slim armoured swordswoman, from the supplied original low-resolution pre-rendered sprites, as a 3D
modelling reference. Not a new design. ONE complete figure, whole body and the whole sword in frame, centred, generous
margins (at least 40 px), near-orthographic camera, transparent background, no floor, no shadow, no scenery, no text.
Even soft neutral studio light (no dramatic or coloured light, no rim glow) that still shows form. Credible, fully
three-dimensional sculpt with semi-realistic game materials (polished but not mirror-like metal) and sharp fine
detail.

Body (the same in every tier):
- A SLIM, athletic adult WOMAN of normal human proportions (head about one-eighth of body height), long legs, a
  narrow waist, a fit but feminine figure; light warm skin; a calm, firm face.
- The same body under every tier: the armour is close-fitting over it (a fitted bodysuit of scale or mail with plates
  on it), so the limbs and torso keep one shape.

Tier A, Veteran of Baa (from the native frames):
- Helmet: a polished SILVER open-faced helmet (an open kettle helm: a rounded skull with a short flared brim
  all round and a low central ridge), thin GOLD trim at the brim; the face fully visible.
- Hair: long straight dark-BLOND hair falling from under the helmet over the shoulders to the upper chest in front,
  and down the back to the shoulder blades.
- Torso: a fitted bodysuit of SILVER fish-scale mail (small overlapping rounded scales) to a high collar; over it a
  polished SILVER breastplate shaped to the bust, a dark band at the waist, and a shield-shaped silver PLACKART over
  the belly with a faint engraved knot ornament.
- Shoulders: large rounded polished SILVER pauldrons of two or three lames each, with an engraved spiral on the top
  plate.
- Arms: silver scale mail sleeves; silver plate vambraces on the forearms; dark steel gauntlets with five fingers.
- Hips: a short flared skirt of overlapping vertical silver tasset bands, to mid-thigh.
- Legs: BLACK fitted leggings on the thighs; silver knee cops; silver plate greaves with dark straps and small gold
  buckles; dark steel sabatons with silver toe plates.
- Sword: a CURVED single-edged sword (a slim scimitar/sabre), polished steel blade about as long as her arm, a small
  dark steel guard, a dark brown grip.

Pose (identical in all five views): A-pose: arms about 35 degrees out from vertical, elbows slightly bent. The LEFT hand open and EMPTY, five
separated relaxed fingers, palm toward the thigh. The RIGHT hand (on the IMAGE LEFT in the front view) closed round
the sword's grip, the sword held as Maestro shows it (right hand, blade up), but angled so it stays clear: the blade
rises from the fist upward and OUTWARD, about 30 degrees out from vertical, edge forward, never crossing the body,
the arm or the head. Legs straight, feet planted flat about shoulder width apart, toes forward. Head level, looking
forward.

Do NOT: draw a cape, shield, scabbard, plume or any second weapon; draw glow, sparks or blood; bulk her up into a
broad male figure or give her heavy plate that hides the slim body; let the sword touch or cross the body, arm or head;
change the colours (silver armour, black leggings, blond hair, gold trim only on the helmet brim and buckles); crop the
sword tip, the hands or the feet.

Checks per image (re-run before selecting): a slim woman with the open silver kettle helm and her face visible; long
blond hair; silver scale mail with the breastplate, shield-shaped plackart and the flared tasset skirt; two rounded
pauldrons; black thighs, silver knee cops and greaves; the curved sword in her RIGHT hand, blade up and outward, clear
of the body; the left hand open and empty with five fingers; both feet flat and apart; whole figure inside the frame
with margins; true transparent background (no checkerboard, no grey card, no shadow); 1024 x 1536; for RUN 2, the same
pose, proportions and details as the selected 00, and the side views facing the stated direction.
