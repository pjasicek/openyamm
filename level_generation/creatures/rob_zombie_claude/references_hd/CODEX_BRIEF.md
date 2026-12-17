# Codex brief: HD masters for the Plague Zombie (`rob_zombie` tier C, Maestro `xm1231`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md`, user's decision of 2026-12-10: kind V (the base
body plus new parts). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_zombie_claude/references_hd/` (and its
`part_shirt/`, `part_helmet/`, `part_boot/`, `prop_pickaxe/`). The project is leased by lane L8: do not touch any other
file of it. Do not run builds, do not call Meshy.

## Base (the body authority)

- Installed model `assets_source/worlds/mm7/models/mm7_m438.glb`, sha256 `a375a76f91e2…` = 
  `level_generation/creatures/gait_rollout_20261031/h09/export/mm7_m438.glb` (sha256 match, 2026-12-10); its mesh was
  built from the masters of `level_generation/creatures/mm7_m438_claude/references_hd/` (sha256 00 `9cd5c0f7`, 01
  `27823c2a`, 02 `4cc6cf4c`, 03 `a5b41ab6`, 04 `b228c78f`), 1024 x 1536 portrait.
- The base: a gaunt bald zombie, bare chest with wounds, a rope belt, ragged olive trousers torn at the right shin,
  bare feet; his right forearm is a separate held part.
- **The base body keeps its pose, proportions, head, arms, legs and feet exactly** (same canvas, scale, position;
  each body master an EDIT of the base master of the same view). The new parts are ADDED on top: they may extend the
  outline only where they sit (shirt over the torso and upper arms, helmet over the skull, boot on one lower leg).

## Maestro's Plague Zombie (`rise_of_baa/native/xm1231/standing_views.png`, views 0 front, 1 front 3/4, 2 side,
3 rear 3/4, 4 back; transparent PNG, palette index 0 is background; in view 0 his right hand is on the IMAGE LEFT)

- Skin: pale bluish grey-lavender dead skin, darker grey shadows, no green; a gaunt face with a grimace.
- **Shirt**: a short-sleeved, hip-length torn work shirt of stained tan-brown leather/canvas, darker brown blotches
  and dirt, ragged lower hem and sleeve ends, a laced or torn-open front with a few pale cloth patches; it covers the
  torso and upper arms (forearms bare).
- **Helmet**: a dented dull steel miner's cap (a rounded skull cap with a short brim), with round dark-glass GOGGLES
  pushed onto its front, worn straight on the head.
- **Boot**: ONE tall dark brown leather boot to below the knee, on his LEFT leg only (the leg on the IMAGE RIGHT in the
  front view); the other foot stays bare.
- Trousers: dark brown mottled with black stains, torn ragged at the right shin (the base's tear), a dark rope belt.
- The pickaxe he holds is a separate prop: NOT drawn in the body masters.

## Runs

- **RUN 1**: ONLY `references_hd/00_three_quarter.png`, an edit of the base `00_three_quarter.png` (input 1: "keep
  the body, pose and every body outline pixel; add the shirt, helmet and boot; repaint skin and trousers"), input 2
  Maestro's sheet. Stop with the records.
- **RUN 2 (after Claude's gate)**: `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`, each an edit of the
  same-named base master with the selected 00 as paint and part authority, plus the part masters below.
- **Parts** (RUN 2, same session): each part ALONE, as it would be cut from the body (no body, no head, no legs inside;
  the inside openings show the part's dark inner lining), on a transparent 1024 x 1536 canvas, at the SAME scale as
  the body masters (a part placed back on the body master would cover it exactly):
  - `part_shirt/00_three_quarter.png`, `01_front.png`, `02_back.png`;
  - `part_helmet/00_three_quarter.png`, `01_front.png`, `03_left.png` (the goggles on the front);
  - `part_boot/00_three_quarter.png`, `01_front.png`, `03_left.png` (the left boot alone);
  - `prop_pickaxe/00_three_quarter.png` (lying flat, turned 35-45 degrees), `01_face.png` (the head's broad side,
    full length, haft vertical, head at the top), `02_edge.png` (seen along the blade edge): Maestro's long wooden
    haft and a dull steel head with a broad axe-like blade on one side and a short pick spike on the other,
    worn and dirty; transparent 1024 x 1536 each, the whole prop inside 48 px margins.
- At most ONE corrective regeneration per view. Keep each image generation return's alpha unchanged (no threshold,
  key, copy or rebuild of alpha). Raw returns in each folder's `raw/`; `generation_runs.json` (id, prompt, inputs with
  sha256, output, selected flag, reason) and, after RUN 2, `selected_views_review.png`.

## Prompt content (adapt per view)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Edit an existing 3D game character's reference image: dress the same
undead body in an existing game unit's outfit (the supplied original low-resolution sprites), as a texture and part
reference for that SAME 3D model. Keep the body, pose, proportions, head, hands and feet of the base image exactly.
Transparent background, no floor, no shadow, no text, even soft neutral studio light, semi-realistic game materials
with sharp fine detail.

Do NOT: move or reshape any body part; draw the pickaxe or any held object in the body masters; add gore beyond the
base's wounds; put a boot on both legs; add a cape, pouches or straps not listed; paint green skin; crop the head or
feet.

Checks per image: the body outline matches the same-named base master except where the shirt, helmet and boot sit;
one boot on the LEFT leg; the side views face as the base masters (03 IMAGE LEFT, 04 IMAGE RIGHT); true transparent
background; 1024 x 1536.
