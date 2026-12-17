# Codex brief: head masters for rob_djinn_claude, tier A, Corrupted Djinn (766) (T2R lane M1, 2026-12-12)

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_djinn_claude/references_hd/head/`. No builds, no
Meshy. Use your built-in image generation tool. The 1K head texture set of this tier, painted on the base head's
exact shape.

## Base (the shape authority)

`level_generation/creatures/rise_of_baa/work_l1/head_bases/mm6_djn_claude/`: `01_front.png`, `02_back.png`, `03_left.png`
(faces IMAGE LEFT), `04_right.png` (faces IMAGE RIGHT), 1254 x 1254 RGBA: the head views of the installed base
(mm6_djn: a bald muscular djinn's head with pointed ears, gold earrings, a small topknot in a gold ring on the crown, a short pointed beard and moustache, with the neck and the top of the shoulders).

**That geometry stays: each new view is an EDIT of the base view of the same name**: same canvas (1254 x 1254), same
scale, same position, every outline pixel kept. Only the surfaces change. The views are projected as paint onto the
base head mesh, so paint outside the outline, or a moved outline, paints the wrong place. Keep the eyes, nose, mouth,
ears and hairline exactly where the base view has them (the paint lands on the mesh's sculpted features).

## The look (paint authority: this tier's selected body master and its head crop; Maestro `xm1067` for identity)

a FEMALE djinn as her body master and Maestro: a calm, beautiful woman's face with smooth cool slate grey-blue skin (no beard, no moustache: the beard's area painted as her smooth chin and jaw skin), dark lashes and arched brows, dark eyes, full lips with a muted mauve tint; a thin LAVENDER-purple circlet round the forehead with a small gold and red jewel at its centre; the topknot painted glossy deep COBALT-BLUE hair, its ring gold; gold earrings; a bright red-coral halter band round the neck where the body master shows it.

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
