# Codex brief: head turnaround for the Archpriest of Baa (rob_archpriest_claude, Rise of Baa N3)

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_archpriest_claude/references_hd/head/`.
No builds, no Meshy. Use your built-in image generation tool. Requested by lane L4 (the 1K head set of the model).

## Inputs (attach, in order)
1. `../clean/01_front.png` and 2. `../clean/00_three_quarter.png`: the accepted full-body masters (review round 2). The
   face, skin tone, eyes, hair colour and proportions authority: the head turnaround must be the SAME woman.
3. `level_generation/creatures/rise_of_baa/native/xm1003/standing_views.png` and
4. `level_generation/creatures/rise_of_baa/native/xm1003/attack_front.png`: Maestro's original frames, identity only.

## Deliverables: 1254x1254 if available, else 1024x1024, true transparent background
| File | View |
|---|---|
| `01_front.png` | straight front, head level |
| `03_left.png` | pure 90-degree profile of her LEFT side: she faces IMAGE LEFT (only one eye visible) |
| `02_back.png` | straight behind |
| `04_right.png` | pure 90-degree profile of her RIGHT side: she faces IMAGE RIGHT |

Bust only: the head, the hair and the bare neck, cut flat just below the collarbones' top. NO halo, NO wings, NO gown
straps, nothing behind the head (the halo and wings are separate model parts). The head faces exactly along the view
(no turn, no tilt: the three-quarter master's head is turned about 15 degrees past the torso; do not copy that turn).

Identity: deep brown skin, an elegant calm adult face, softly glowing WHITE eyes (no iris detail), full natural lips,
long voluminous wavy ASH-BLONDE hair parted in the centre, falling over both shoulders in front and down the back. In the
back view the hair covers the whole back of the head and neck. Hair silhouette identical in all four views.

Camera: orthographic, even soft neutral studio light, no cast shadows, centred, the head plus hair filling about 80 % of
the image height. No text, no floor, no glow fringe round the eyes beyond the eyes themselves.

Generate `01_front.png` first and use it as an input for the others. At most one corrective regeneration per view. Keep
raw returns in `raw/`. Write `generation_runs.json` and a contact sheet `selected_views_review.png`.

Checks: identical framing and scale, the profiles are true 90-degree profiles facing the stated side, true transparency
(alpha 0 outside the figure, no faint aura at alpha 1-15), the same face as input 1.
