# Codex brief: HD master references for the Archpriest of Baa (`rob_archpriest`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind N3, a new model). Procedure:
`level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_archpriest_claude/references_hd/`.
Do not edit any other file, do not run builds, do not call Meshy.

Base project: none (new model). Tiers: Highpriest A, B and C all use the one sprite set `xm1003`, so they differ only
in colour (ramps later): one master set, tier A.

## Runs

- **RUN 1**: generate ONLY `00_three_quarter.png`. Stop after it, with the records.
- **RUN 2** (after Claude's gate): `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` with the selected
  `00_three_quarter.png` as input 1, so all five show the same figure, pose and proportions.
- At most ONE corrective regeneration per view. Then select the better draft and stop.

## Review round 1 correction (2026-12-10): one regeneration of the whole set

Three reviewers (`reviews/r1.md`-`r3.md`) failed the first selection (kept in `raw/selection1/`): in 00 the torso
turned only ~20° while the wings and halo faced the camera flat and mirror-symmetric (03/04 show the wings swept
~40° back), so a Smart Topology model from 00 would get flat wings; her head was turned ~40° off the torso; in 02 her
hair was drawn over the halo. This regeneration overrides "one correction per view" for this set.

- **RUN 1c**: a NEW `00_three_quarter.png` (not an edit of the old one; the old 00 and the old 03/04 are inputs only
  for identity and for the wing sweep):
  - the WHOLE figure (torso, head, wings, halo) turned 35-45° with her RIGHT side toward the camera, as Maestro's
    view 1; the head faces along the torso;
  - the wings swept BACK about 40° as in the old 03/04: the near (right) wing seen at an angle, the far (left) wing
    foreshortened and partly hidden behind her body; NOT flat and mirror-symmetric to the camera;
  - the halo seen as an ELLIPSE behind her head (rotated with the body);
  - hands: five slim fingers spread with gaps, held clear of the feathers (no hand against a same-tone feather);
  - feathers tan-copper with darker bronze-brown tips and darker wing backs (Maestro), not an even salmon tone;
  - hair ASH BLONDE (as Maestro's), and it must not fill the gap between arm and torso;
  - the halo a clean gilded ring with rays, WITHOUT a soft white glow fringe (glow comes from emission later);
  - at least 40 px transparent margin at top and bottom; wing tips inside the frame.
- **RUN 2c** (after Claude's gate): `01`-`04` from the new 00, the same pose, hands, colours; in 02 the halo's ring
  and rays are drawn OVER the hair (the halo sits behind the head, so seen from behind it is in front of the hair);
  ≥ 40 px margins top and bottom.
- Keep the selected returns' own alpha; Claude zeroes the RGB under alpha 0 afterwards.

## Inputs

RUN 1:
1. `level_generation/creatures/rise_of_baa/native/xm1003/standing_views.png`: the ORIGINAL five-view sheet of the
   first standing frame, left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back.
   Transparent PNG: the empty area (palette index 0) is background, not figure. **Design, anatomy and palette
   authority.** In view 0 she faces the camera, so HER right hand is on the IMAGE LEFT. Views 1-3 turn her RIGHT side
   toward the camera (view 2 shows her right side; she faces image right). View 4 shows the halo from behind.
2. `level_generation/creatures/rise_of_baa/native/xm1003/attack_front.png`: view 0 of every attack (cast) frame, on
   a transparent background (it may look black). The bright frames are a spell flash: ignore their white-out colours;
   the first and last frames show the face, halo, gown and wing armour from the front.

RUN 2: 1. the selected `references_hd/00_three_quarter.png`; 2. and 3. the two images above.

## Deliverables (transparent background, 1536 x 1024 LANDSCAPE, unresized image-generation returns)

The wings are as wide as she is tall, so the canvas is landscape; keep both wing tips and the hem inside the frame.

| File | View |
|---|---|
| `00_three_quarter.png` | front-right three-quarter (her right side turned toward the camera, like native view 1), camera at chest height, slightly above |
| `01_front.png` | straight in front; her RIGHT hand on the IMAGE LEFT |
| `02_back.png` | straight behind; her RIGHT hand on the IMAGE RIGHT; the halo and wing backs visible |
| `03_left.png` | pure 90-degree profile of her LEFT side: she faces IMAGE LEFT |
| `04_right.png` | pure 90-degree profile of her RIGHT side: she faces IMAGE RIGHT |

Also write `generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason, superseded
runs) and, after RUN 2, a `selected_views_review.png` contact sheet. Keep raw drafts in `references_hd/raw/`.

## Prompt content (adapt per view)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. A faithful high-definition reconstruction of an EXISTING game
character, a winged high priestess, from the supplied original low-resolution pre-rendered sprites, as a 3D modelling
reference. Not a new design. ONE complete figure, full body from the wing tops to the hem plus both complete wings,
centred, generous margins, near-orthographic camera, transparent background, no floor, no shadow, no scenery, no
text. Even soft neutral studio light (no dramatic light) that still shows form. Credible, fully three-dimensional
sculpt with semi-realistic game materials and sharp fine detail.

Identity (from the native frames):
- A tall slender woman, normal adult proportions, deep brown skin, an elegant calm face with softly glowing white
  eyes, long voluminous wavy ASH-BLONDE hair falling over her shoulders and down her back to mid-back.
- Gown: a floor-length WHITE gown, off the shoulders (bare shoulders and collarbones); the bodice is wrapped in
  several horizontal white cloth bands from the bust to the hips; the skirt falls straight to the floor in soft
  vertical folds and hides the feet. A thin GOLD chain belt hangs diagonally at the hips with a short chain pendant
  hanging at her right hip.
- Arms: from above the elbows to the wrists, wrapped in white cloth bands; hands bare, brown, five slim fingers each.
- Wings: two HUGE feathered wings from the upper back, spread wide and raised, each about as long as she is tall.
  Feathers tan-copper with darker bronze-brown tips and darker wing backs (not an even salmon tone), long primaries fanning outward and down, smaller covert
  feathers near the body; the lower feathers hang down beside the gown to about knee height. Along the top bone of
  each wing, a large ornate polished SILVER armour piece with scrolling, curling filigree shapes and a tall curved
  horn-like silver spike pointing upward near the wing's shoulder joint.
- Halo: behind her head, attached to her upper back between the wings, a GOLDEN openwork ring halo (a sun disc with
  radiating sunburst rays inside a ring), clean polished gilded metal with no glow fringe, about two head-widths across.

Pose (identical in all five views): A-pose: arms about 35 degrees from vertical, forearms slightly forward, hands open
with palms turned up and fingers separated; standing straight, the gown to the floor; wings spread wide and raised as
in native view 0, feathers fanned and not overlapping the body or arms; head level, looking forward.

Do NOT: add a staff, weapon, book or held object; add armour on the body, a crown, jewellery other than the gold chain
belt, extra wings or extra limbs; make the wings white or dark (they are copper-bronze with silver armour); make the
gown any colour but white; show visible feet; add dramatic glow, light rays, sparkles or magic effects (the halo is
plain gilded metal); crop the wing tips, the halo or the hem.

Checks per image (re-run before selecting): two wings only, both whole and inside the frame; silver ornate armour and
spike on each wing; golden sunburst halo behind the head; long wavy ash-blonde hair; brown skin; white glowing eyes;
off-shoulder white banded gown to the floor; arm wrappings; gold chain belt at the hips; five fingers per hand; true
transparent background; 1536 x 1024; for RUN 2, the same pose, proportions and details as the selected 00, and the
side views facing the stated direction.
