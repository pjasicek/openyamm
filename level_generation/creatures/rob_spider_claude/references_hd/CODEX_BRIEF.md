# Codex brief: HD master references for the Dread, Wolf and Black Widow Spider (733-735) (`rob_spider`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind N (coordinator, 2026-12-10), a new model). Procedure:
`level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_spider_claude/references_hd/`. Do not
edit any other file, do not run builds, do not call Meshy.

Base project: none (new model).

## Tiers

Tier A, Dread Spider (`xm1202`): these masters. Tiers B (Wolf Spider, `xm1203`: plain glossy black with a red mark under the abdomen) and C (Black Widow, `xm1204`: black with a shaggy hairy abdomen) have the same body and differ in pattern and surface: later edits of tier A's selected masters into `tier_b/` and `tier_c/`. The coordinator's call: Maestro's long arched legs make this an N (MM6's `mm6_spi1` has short legs). Lane L8 holds the project lease; L1 writes only `references_hd/`.

## Runs

- **RUN 1** (this brief + the inputs below): generate ONLY `00_three_quarter.png`. Stop after it, with the records.
- **RUN 2** (later, after Claude's gate): generate `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`
  with the selected `00_three_quarter.png` as input 1, so all five show the same creature, pose and proportions.
- At most ONE corrective regeneration per view. Then select the better draft and stop.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude zeroes
  the RGB under alpha 0 afterwards).

## Inputs

RUN 1:
1. `level_generation/creatures/rise_of_baa/native/xm1202/standing_views.png`: the ORIGINAL five-view sheet of the
   creature's first standing frame, left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter,
   4 back. Transparent PNG: the transparent/empty area (palette index 0) is background, not creature.
   **Design, anatomy and palette authority** (not pose). In view 0 the creature faces the camera, so ITS right side
   is on the IMAGE LEFT. Views 1-3 turn its RIGHT side toward the camera (view 2 faces image right).
2. `level_generation/creatures/rise_of_baa/native/xm1202/attack_front.png`: view 0 of every attack frame (face and
   details again; any weapon or effect is reference only and is NOT drawn).

RUN 2: 1. the selected `references_hd/00_three_quarter.png`; 2. and 3. the two images above.

## Deliverables (transparent background, 1536 x 1024 landscape, unresized image-generation returns)

| File | View |
|---|---|
| `00_three_quarter.png` | front-right three-quarter (its right side turned toward the camera, like native view 1), camera at chest height, slightly above |
| `01_front.png` | straight in front; its RIGHT side on the IMAGE LEFT |
| `02_back.png` | straight behind; its RIGHT side on the IMAGE RIGHT |
| `03_left.png` | pure 90-degree profile of its LEFT side: it faces IMAGE LEFT |
| `04_right.png` | pure 90-degree profile of its RIGHT side: it faces IMAGE RIGHT |

(01 front = looking at its face; 03 faces IMAGE LEFT, 04 faces IMAGE RIGHT)

Also write `generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason, superseded
runs) and, after RUN 2, a `selected_views_review.png` contact sheet of the five selected views. Keep raw drafts in
`references_hd/raw/`.

## Prompt content (adapt per view)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. A faithful high-definition reconstruction of an EXISTING game creature,
a giant spider, from the supplied original low-resolution pre-rendered sprites, as a 3D modelling reference. Not a new
design. ONE complete creature, whole body in frame, centred, generous margins (at least 40 px), near-orthographic
camera, transparent background, no floor, no shadow, no scenery, no text. Even soft neutral studio light (no dramatic
or coloured light, no rim glow) that still shows form. Credible, fully three-dimensional sculpt with semi-realistic
game materials and sharp fine detail.

Identity (from the native frames):
- A giant spider with a SMALL body carried high and EIGHT very LONG, thin, arched legs: each leg rises
  steeply from the body to a high knee well above the body (about twice the body's height), then falls almost
  straight down to a fine pointed tip on the ground; the legs spread wide in a ring, the span about four times the
  body length.
- Body: a small rounded cephalothorax in front with a cluster of small dark eyes and two short curved fangs
  (chelicerae) under it, and a large egg-shaped ABDOMEN behind, carried level.
- Tier A colours: the legs glossy BLACK, with the upper segment (from the body to the knee) pale CREAM-tan and a cream
  band near each tip; the cephalothorax pale cream with dark spots; the abdomen pale CREAM-yellow with bold dark
  PURPLE-black spots and blotches in a symmetric pattern, a dark purple underside.

Pose (identical in all five views): Standing level on all eight leg tips, the body raised high between the knees, the legs evenly spread
(front pair reaching forward, rear pair back). Identical in all five views.

Do NOT: draw webs, silk, a floor or shadow; add hair or fur on tier A; shorten or thicken the legs; add extra
eyes on stalks, wings or a tail; change the colours; crop any knee or leg tip.

Checks per image (re-run before selecting): exactly EIGHT legs, all long, thin and arched with high knees, tips on one floor line; the small body
raised high; cream upper leg segments and cream bands; the cream abdomen with purple-black spots; fangs under the
eyes; whole body inside the frame with margins; true transparent
background (no checkerboard, no grey card, no shadow); 1536 x 1024 landscape; for RUN 2, the same pose, proportions and details as
the selected 00, and the side views facing the stated direction.
