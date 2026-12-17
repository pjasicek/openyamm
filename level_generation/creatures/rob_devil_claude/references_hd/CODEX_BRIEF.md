# Codex brief: HD master references for the Rise of Baa devil (Pit Fiend, Pit Lord; `rob_devil`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind N1, a new model). Procedure:
`level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_devil_claude/references_hd/`. Do not
edit any other file, do not run builds, do not call Meshy.

Base project: none (new model). Tiers: Pit Fiend A/B and Pit Lord C all use the one sprite set `xm1023`, so the tiers
differ only in colour (ramps later): one master set, tier A.

## Runs

- **RUN 1** (this brief + the inputs below): generate ONLY `00_three_quarter.png`. Stop after it, with the records.
- **RUN 2** (later, after Claude's gate): generate `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`
  with the selected `00_three_quarter.png` as input 1, so all five show the same creature, pose and proportions.
- At most ONE corrective regeneration per view. Then select the better draft and stop.

## Review round 1 correction (2026-12-10): one regeneration of the whole set

Three reviewers (`reviews/r1.md`-`r3.md`) failed the first selection (kept in `raw/selection1/`): the hands were
curled, bunched claws in 00/01/02 but flat and spread on the thigh in 03/04, and five fingers could not be read in
00. Also: an embossed scale / reptile-leather pattern on the skin, a closed mouth, cloth outside the thighs in 01,
the front panel's sigil facing the camera in the profiles, and the horns sweeping back instead of out in 03/04.

- **RUN 1c**: regenerate `00_three_quarter.png` with the first 00 (`raw/selection1/00_three_quarter.png`) as the
  image to EDIT, keeping everything else:
  - both hands OPEN, five slim fingers spread with visible gaps between them, palms toward the thighs, held clear of
    the body (like Maestro's free hand in view 0, image right);
  - SMOOTH glossy crimson skin with no scale, pebble or reptile-leather pattern anywhere (muscle form only);
  - mouth slightly open, showing a row of sharp teeth, as in Maestro's frames;
  - at least 40 px of transparent margin above the horn tips (scale the figure down a little if needed).
- **RUN 2c** (after Claude's gate): `01`-`04` from the new 00, the same open, spread hands in every view; in 01 no
  dark cloth outside the thighs (only the front panel; the back panel is narrow, as in 02); in 03/04 the front panel
  is seen edge-on as a thin strip (no sigil face), and the horns sweep OUT to the side, then UP, as in 00-02.
- These corrections count as this set's one regeneration per view. Keep the selected returns' own alpha; Claude
  zeroes the RGB under alpha 0 afterwards.

## Inputs

RUN 1:
1. `level_generation/creatures/rise_of_baa/native/xm1023/standing_views.png`: the ORIGINAL five-view sheet of the
   creature's first standing frame, left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter,
   4 back. Transparent PNG: the transparent/empty area (palette index 0) is background, not creature.
   **Design, anatomy and palette authority.** In view 0 the creature faces the camera, so ITS right hand is on the
   IMAGE LEFT. Views 1-3 turn the creature's RIGHT side toward the camera (view 2 shows its right side; it faces image
   right).
2. `level_generation/creatures/rise_of_baa/native/xm1023/attack_front.png`: view 0 of every attack frame. Shows the
   face, horns and necklace again, and the prop (a coiled fire whip) for reference only: **do not draw the whip.**

RUN 2: 1. the selected `references_hd/00_three_quarter.png`; 2. and 3. the two images above.

## Deliverables (transparent background, 1024 x 1536 portrait, unresized image-generation returns)

| File | View |
|---|---|
| `00_three_quarter.png` | front-right three-quarter (its right side turned toward the camera, like native view 1), camera at chest height, slightly above |
| `01_front.png` | straight in front; its RIGHT hand on the IMAGE LEFT |
| `02_back.png` | straight behind; its RIGHT hand on the IMAGE RIGHT |
| `03_left.png` | pure 90-degree profile of its LEFT side: it faces IMAGE LEFT, its left arm and leg nearest the camera |
| `04_right.png` | pure 90-degree profile of its RIGHT side: it faces IMAGE RIGHT, its right arm and leg nearest the camera |

Also write `generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason, superseded
runs) and, after RUN 2, a `selected_views_review.png` contact sheet of the five selected views. Keep raw drafts in
`references_hd/raw/`.

## Prompt content (adapt per view)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. A faithful high-definition reconstruction of an EXISTING game creature,
a red devil, from the supplied original low-resolution pre-rendered sprites, as a 3D modelling reference. Not a new
design. ONE complete creature, full body from horn tips to toes, centred, generous margins, near-orthographic camera,
transparent background, no floor, no shadow, no scenery, no text. Even soft neutral studio light (no dramatic or
coloured light, no rim glow) that still shows form. Credible, fully three-dimensional sculpt with semi-realistic game
materials and sharp fine detail.

Identity (from the native frames):
- Tall, lean, athletic muscular male humanoid devil, normal human proportions (head about one-eighth of body height),
  clearly defined abdominals and chest, not a bodybuilder.
- Skin: SMOOTH saturated glossy crimson red all over (face, body, hands, feet), darker red in the creases; no scale or leather pattern.
- Head: bald, pointed ears, sharp brow, angular face, glowing YELLOW eyes, a mouth slightly open baring a row of sharp teeth. TWO dark grey,
  slightly ridged horns growing from the top of the head at the temples, thick at the base, sweeping OUTWARD to the
  sides and then curving UP at the tips (like a bull's horns), about one head-width long each.
- Neck: a dark cord necklace with a row of long ivory fangs/teeth hanging over the upper chest, the longest in the
  middle.
- Waist: a narrow dark leather belt with small metal studs low on the hips; at the front, a skull-shaped ornament
  (bone-grey) at the buckle; from it hangs a long narrow dark-brown worn leather loincloth panel down to the knees,
  with a faint carved sigil near its lower end. A similar plain dark panel hangs at the back to the knees. Nothing
  else covers the body: bare legs, bare chest.
- Hands: five fingers each, slim red fingers with short dark claws, fingers clearly separated.
- Feet: bare, five separated toes, short dark claws.

Pose (identical in all five views): A-pose: arms about 35 degrees from vertical, elbows slightly bent, both hands
open and EMPTY with fingers spread and palms facing the thighs; legs straight with a clear gap between them, feet
flat about shoulder width apart; head level, looking forward.

Do NOT: draw the whip, rings or any weapon or held object; add armour, clothing beyond the belt, loincloth panels and
necklace; add wings, a tail, hooves or extra horns; change colours (crimson skin, grey horns, yellow eyes, dark
loincloth, ivory fangs); add fire, glow on the body, blood or smoke; crop horns, hands or feet.

Checks per image (re-run before selecting): exactly two grey horns sweeping out then up; yellow eyes; fang necklace;
skull at the belt; front and back loincloth panels to the knees; five fingers and five toes per limb, separated;
hands empty and open; whole body inside the frame with margins; true transparent background (no checkerboard, no
grey card, no shadow); 1024 x 1536; for RUN 2, the same pose, proportions and details as the selected 00, and the
side views facing the stated direction.
