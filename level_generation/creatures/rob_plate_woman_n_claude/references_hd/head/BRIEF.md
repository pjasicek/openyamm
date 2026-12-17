# Codex brief: 1K head views, `rob_plate_woman_n` tier A (Veteran of Baa)

Lane L1, 2026-12-11 (coordinator item 19). Scope: image generation only. Write ONLY into
`level_generation/creatures/rob_plate_woman_n_claude/references_hd/head/`. No builds, no Meshy. Use your built-in
image generation tool. For the model's 1K head set.

## Inputs (attach, in order)
1. `raw/input_front_head.png`: the head of this tier's accepted front master (`../01_front.png`), enlarged 3x on grey.
2. `raw/input_three_quarter_head.png`: the head of the accepted three-quarter master, 3x on grey.
3. `raw/input_left_head.png`: the head of the accepted left profile, 3x on grey.
4. `../01_front.png`: the whole accepted front master (proportions, colours).
5. `level_generation/creatures/rise_of_baa/native/xm1055/standing_views.png`: Maestro's frames, identity only.

Inputs 1-4 are the face, hair, helmet and skin authority: the head views must be the SAME woman as the body masters.
Read the face from inputs 1-3, but deliver true transparency.

## Deliverables: 1024 x 1024, true transparent background
| File | View |
|---|---|
| `01_front.png` | straight front, head level |
| `02_back.png` | straight behind |
| `03_left.png` | pure 90-degree profile of her LEFT side: she faces IMAGE LEFT (only one eye visible) |
| `04_right.png` | pure 90-degree profile of her RIGHT side: she faces IMAGE RIGHT |

Bust only: the head with the open silver kettle helm and the long blond hair, cut at the shoulders' top line, cut flat at the base of the neck just above the collar and the pauldrons. No pauldrons, no
breastplate, no sword.

Identity: light warm skin, a calm firm face, the open SILVER kettle helm (rounded skull, short flared brim, low central ridge, thin gold trim at the brim) sitting on the head, the face fully visible; long straight dark-BLOND hair from under the helm over the shoulders

Camera: orthographic, even soft neutral studio light, no cast shadows, centred, the head with the helm and hair filling about 70 % of
the image height and the same scale and the same head height in all four views. The head faces exactly along the view
(no turn, no tilt). No text, no floor.

Generate `01_front.png` first and use it as an input for the others. At most one corrective regeneration per view.
Keep raw returns in `raw/`. Write `generation_runs.json` and a contact sheet `selected_views_review.png`.

Checks: identical framing and scale; true 90-degree profiles facing the stated side; true transparency (alpha 0
outside, no faint aura); the same face, hair and helmet as inputs 1-4.
