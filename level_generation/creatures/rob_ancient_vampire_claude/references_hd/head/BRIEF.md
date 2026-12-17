# Codex brief: head masters for the Ancient Vampire (rob_ancient_vampire_claude, R on mm9_nosferatu)

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_ancient_vampire_claude/references_hd/head/`.
No builds, no Meshy. Use your built-in image generation tool. Requested by the coordinator (2026-12-11, item 15): the
1K head texture set, painted on the base head's exact shape.

## Base (the shape authority)

The Ancient Vampire is a retexture of the installed MM9 nosferatu (`mm9_nosferatu_claude`). Its head set was painted
from `level_generation/creatures/mm9_nosferatu_claude/references_head/`: `b_01_front_clean.png`,
`b_03_left_clean.png` (faces IMAGE LEFT), `b_02_back_clean.png`, `b_04_right_clean.png` (faces IMAGE RIGHT),
1254 x 1254 RGBA: a bald head with huge pointed bat ears, a snarling mouth with fangs, a long neck; the base paints it
sallow yellow-tan.

**That geometry stays: each new view is an EDIT of the base view of the same direction**: same canvas (1254 x 1254),
same scale, same position, every outline pixel kept (skull, ears, brow, nose, open snarl, fangs, neck). Only the
surfaces change. The views are projected as paint onto the base head mesh, so paint outside the outline, or a moved
outline, paints the wrong place.

## The look (paint authority: Maestro `xm1219` and the accepted body masters)

Maestro's face, not the base's colouring: **pale, gaunt, corpse-like ashen skin**, grey-white with a cold blue-grey
undertone and faint darker veins, tight over the skull, hollow cheeks and temples; **deep dark sunken eye sockets**
(near-black, bruised grey-violet shading round the eyes) with small glowing AMBER-ORANGE eyes inside them; the ears
the same pale skin, thin and slightly translucent at the edges, faint pink-grey inside; the lips thin and grey, the
gums dark red, the fangs and teeth yellowed ivory; the neck the same pale skin. No hair, no tan or yellow or green
tint.

## Deliverables (1254 x 1254, true transparent background, unresized returns)

| File | Edit of base | View |
|---|---|---|
| `01_front.png` | `b_01_front_clean.png` | straight front |
| `02_back.png` | `b_02_back_clean.png` | straight behind |
| `03_left.png` | `b_03_left_clean.png` | 90-degree profile, facing IMAGE LEFT |
| `04_right.png` | `b_04_right_clean.png` | 90-degree profile, facing IMAGE RIGHT |

Generate `01_front.png` first and use it as the paint authority for the other three. At most one corrective
regeneration per view; before selecting, compare each draft's alpha with the base view (Claude's gate needs an alpha
IoU of at least 0.95; Claude then conforms the alpha to the base). Keep each return's own alpha unchanged (do NOT
threshold, key, copy or rebuild alpha). Raw returns in `raw/`. Write `generation_runs.json` (id, prompt, inputs with
sha256, output, selected flag, reason, alpha IoU) and a contact sheet `selected_views_review.png`.

## Prompt content

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Repaint an existing 3D game creature's head reference image (a bald
vampire head with bat ears) with the skin colours of a game unit, as a texture reference for that SAME 3D head. Keep
every outline exactly; only the surfaces change. Orthographic, even soft neutral studio light, no cast shadows,
transparent background, no text, semi-realistic game materials with sharp fine detail.

Do NOT: change the outline, the ears or the snarl; add hair, a collar, a body or a background; keep the base's
yellow-tan skin.
