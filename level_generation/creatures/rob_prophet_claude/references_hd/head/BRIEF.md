# Codex brief: head masters for rob_prophet_claude, tier A, Prophet of Baa (item 17, 2026-12-11)

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_prophet_claude/references_hd/head/`. No builds, no
Meshy. Use your built-in image generation tool. The 1K head texture set of this tier, painted on the base head's
exact shape.

## Base (the shape authority)

`level_generation/creatures/rise_of_baa/work_l1/head_bases/mm7_m174_claude/`: `01_front.png`, `02_back.png`, `03_left.png`
(faces IMAGE LEFT), `04_right.png` (faces IMAGE RIGHT), 1254 x 1254 RGBA: the head views of the installed base
`mm7_m174_claude` (a head wearing a golden face mask with a crown of wavy sun rays around it; the back shows a metal skull cap with dark hair below. The rays are cut off the mesh in production (the Prophet's halo is a separate part): paint them plain flat mid-grey, nothing there is used).

**That geometry stays: each new view is an EDIT of the base view of the same name**: same canvas (1254 x 1254), same
scale, same position, every outline pixel kept. Only the surfaces change. The views are projected as paint onto the
base head mesh, so paint outside the outline, or a moved outline, paints the wrong place.

## The look (paint authority: this tier's accepted body master and its head crop; Maestro `xm1021` for identity)

a handsome YOUNG man, clean-shaven, warm light skin, open eyes, calm; CURLY AUBURN hair covering the skull cap and the back of the head; a GOLD LAUREL wreath across the brow and round the head (leaves as his body master). The golden face mask becomes his real face (skin, not metal). The sun rays: plain flat mid-grey.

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

Do NOT: change the outline; add hair, hats, collars or parts outside it; add a body, shoulders or a background.
