# Codex brief: head masters for rob_zombie_claude, tier A, Infected Dead (772) (T2R lane M1, 2026-12-12)

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_zombie_claude/references_hd/head/tier_a/`. No builds, no
Meshy. Use your built-in image generation tool. The 1K head texture set of this tier, painted on the base head's
exact shape.

## Base (the shape authority)

`level_generation/creatures/rise_of_baa/work_l1/head_bases/mm7_m438_claude/`: `01_front.png`, `02_back.png`, `03_left.png`
(faces IMAGE LEFT), `04_right.png` (faces IMAGE RIGHT), 1254 x 1254 RGBA: the head views of the installed base
(mm7_m438: a gaunt man's head with very short cropped hair and a cloth headband tied at the back, a hollow-cheeked face, with the neck and the top of the shoulders).

**That geometry stays: each new view is an EDIT of the base view of the same name**: same canvas (1254 x 1254), same
scale, same position, every outline pixel kept. Only the surfaces change. The views are projected as paint onto the
base head mesh, so paint outside the outline, or a moved outline, paints the wrong place. Keep the eyes, nose, mouth,
ears and hairline exactly where the base view has them (the paint lands on the mesh's sculpted features).

## The look (paint authority: this tier's selected body master and its head crop; Maestro `xm1229` for identity)

the same zombie as his body master: dark rotting GREY-BROWN leathery skin (about #4b4639, darker #2e2a22, olive-brown blotches), glowing pale WHITE eyes (no glow outside the eyes), an open slack dark mouth, the very short hair dark grey, the headband painted as the same skin (no cloth); at the bottom of the neck the top of the bare collarbones where the body master shows them, dry and stylised.

## Deliverables (1254 x 1254, true transparent background, unresized returns)

`01_front.png`, `02_back.png`, `03_left.png` (facing IMAGE LEFT), `04_right.png` (facing IMAGE RIGHT), each the edit
of the base view of the same name. Generate `01_front.png` first and use it as the paint authority for the other
three. At most one corrective regeneration per view; before selecting, compare each draft's alpha with the base view
(Claude's gate needs an alpha IoU of at least 0.95; Claude then conforms the alpha to the base). Keep each return's
own alpha unchanged (do NOT threshold, key, copy or rebuild alpha). Raw returns in `raw/`. Write
`generation_runs.json` (id, prompt, inputs with sha256, output, selected flag, reason, alpha IoU) and a contact sheet
`selected_views_review.png`.

## Prompt content

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Repaint an existing 3D game character's head reference image with the
face, hair and materials of a game unit, as a texture reference for that SAME 3D head. Keep every outline exactly;
only the surfaces change. Orthographic, even soft neutral studio light, no cast shadows, transparent background, no
text, semi-realistic game materials with sharp fine detail.

Do NOT: change the outline; move the eyes, nose, mouth or ears; add hair, hats, collars or parts outside it; add a
body, shoulders or a background.
