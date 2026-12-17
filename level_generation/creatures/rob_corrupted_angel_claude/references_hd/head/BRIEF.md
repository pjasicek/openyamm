# Codex brief: head masters for rob_corrupted_angel_claude, tier A, Corrupted Angel (658-660) (T2R lane M1, 2026-12-12)

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_corrupted_angel_claude/references_hd/head/`. No builds, no
Meshy. Use your built-in image generation tool. The 1K head texture set of this tier, painted on the base head's
exact shape.

## Base (the shape authority)

`level_generation/creatures/rise_of_baa/work_l1/head_bases/mm7_m150_v2/`: `01_front.png`, `02_back.png`, `03_left.png`
(faces IMAGE LEFT), `04_right.png` (faces IMAGE RIGHT), 1254 x 1254 RGBA: the head views of the installed base
(mm7_m150 v2: a bare man's head with long wavy dark-brown hair to the shoulders, clean-shaven, a strong jaw, with the neck and the top of the shoulders in bare skin).

**That geometry stays: each new view is an EDIT of the base view of the same name**: same canvas (1254 x 1254), same
scale, same position, every outline pixel kept. Only the surfaces change. The views are projected as paint onto the
base head mesh, so paint outside the outline, or a moved outline, paints the wrong place. Keep the eyes, nose, mouth,
ears and hairline exactly where the base view has them (the paint lands on the mesh's sculpted features).

## The look (paint authority: this tier's selected body master and its head crop; Maestro `xm1002w` for identity)

the same man as his body master: a mature, stern warrior with warm bronze-tan skin, DARK BROWN eyes and heavy dark brows; the long wavy hair inside the base's own hair outline painted DARK BROWN (as the body master, a touch darker is fine); a FULL, DENSE DARK-BROWN BEARD and moustache, close-trimmed (about 1-2 cm), covering the jaw, chin, the cheeks below the cheekbones and the upper lip, painted on the skin inside the face's outline (the beard does not change the outline and leaves the lips visible); the neck and shoulders bare bronze skin; no helmet, circlet or jewellery.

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
