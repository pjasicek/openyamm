# Codex brief: head masters for rob_monk_claude, tier C, Flagellant of Baa (783) (T2R lane M1, 2026-12-12)

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_monk_claude/references_hd/head/tier_c/`. No builds, no
Meshy. Use your built-in image generation tool. The 1K head texture set of this tier, painted on the base head's
exact shape.

## Base (the shape authority)

`level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/`: `01_front.png`, `02_back.png`, `03_left.png`
(faces IMAGE LEFT), `04_right.png` (faces IMAGE RIGHT), 1254 x 1254 RGBA: the head views of the installed base
(B1's renders of the monk's deep cowl hood with a man's face mask recessed inside the opening (untextured grey clay; in the side and back views only the hood shows)).

**That geometry stays: each new view is an EDIT of the base view of the same name**: same canvas (1254 x 1254), same
scale, same position, every outline pixel kept. Only the surfaces change. The views are projected as paint onto the
base head mesh, so paint outside the outline, or a moved outline, paints the wrong place. Keep the eyes, nose, mouth,
ears and hairline exactly where the base view has them (the paint lands on the mesh's sculpted features).

The head crop `raw/input_front_head.png` is framed differently (cut from the body master: its face sits lower and
larger in its square). Take only its colours and materials; never its feature positions or proportions. A cap,
turban or band edge that the look adds goes higher on the head, never pushing the face down. (2026-12-12: every
first-batch front drew the face 10-35 px low from that crop; Claude now registers each front to the base after the
run, m1_heads_finish.sh, but the edit should not need it.)

## The look (paint authority: this tier's selected body master and its head crop; Maestro `xm1108` for identity)

Paint the hood's outside exactly as this tier's body master paints its hood (same cloth, colours, piping), the hood's inside lining as the same cloth in deep shadow tones, and the face evenly lit (albedo, no baked hood shadow on the skin; the renderer adds the shadow): a weathered man of about forty with short dark-brown hair at the brow, a short full dark-brown beard and moustache, natural fair skin, brown eyes, calm stern expression. The face is painted on the mask's sculpted features exactly where the render has them (eyes on its eyes, nose on its nose, mouth on its mouth): do not move or enlarge them; tier C: gold-ochre hood shading to crimson at the shoulders with gold piping on the opening's edge, as the body master; over the eyes a tight white cloth blindfold band wrapped around the face mask at eye level (painted on the mask, following its surface), with a small red mark at its centre; the beard and mouth below it as above.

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
