# Codex brief: head turnaround for the Baa devil (rob_devil_claude, Rise of Baa N1)

Lane L1, 2026-12-10 (ORCHESTRATOR.md §4.1: large faces get the head turnaround, from the accepted body masters).
Scope: image generation only. Write ONLY into `level_generation/creatures/rob_devil_claude/references_hd/head/`.
No builds, no Meshy. Use your built-in image generation tool. For the model's 1K head set (lane L2).

## Inputs (attach, in order)
1. `raw/input_front_head.png`: the head of the accepted front master (`../01_front.png`), enlarged 3x.
2. `raw/input_three_quarter_head.png`: the head of the accepted three-quarter master (`../00_three_quarter.png`), 3x.
3. `raw/input_left_head.png`: the head of the accepted left profile (`../03_left.png`), 3x.
4. `../01_front.png`: the whole accepted front master (proportions, skin, horns).
5. `level_generation/creatures/rise_of_baa/native/xm1023/standing_views.png`: Maestro's frames, identity only.

Inputs 1-4 are the face, skin, eye, ear and horn authority: the head turnaround must be the SAME devil.

## Deliverables: 1254x1254 if available, else 1024x1024, true transparent background
| File | View |
|---|---|
| `01_front.png` | straight front, head level |
| `00_three_quarter.png` | three-quarter front, head turned 45 degrees toward IMAGE RIGHT (his left) |
| `03_left.png` | pure 90-degree profile of his LEFT side: he faces IMAGE LEFT (only one eye visible) |
| `02_back.png` | straight behind |
| `04_right.png` | pure 90-degree profile of his RIGHT side: he faces IMAGE RIGHT |

Bust only: the head with both horns, the pointed ears and the bare neck, cut flat just below the top of the
collarbones. NO necklace, NO cord, NO fangs-necklace, nothing else (those are body or prop parts).

Identity: glossy deep-red skin (the same red as the masters), a bald smooth skull, a hard muscular adult face with a
heavy brow, a scowl and slightly bared upper teeth, glowing YELLOW eyes (no iris detail), long pointed ears, and two
dark grey ribbed horns growing from the upper sides of the skull, curving outward and then up, the same size and curve
as in input 1. Exactly two horns. Horn silhouette identical in all views (the front and back views mirror each other).

Camera: orthographic, even soft neutral studio light, no cast shadows, centred, the head plus horns filling about
80 % of the image width (the horns are wide) and the same scale in all five views. The head faces exactly along the
view (no turn beyond the stated angle, no tilt). No text, no floor, no glow fringe round the eyes beyond the eyes.

Generate `01_front.png` first and use it as an input for the others. At most one corrective regeneration per view.
Keep raw returns in `raw/`. Write `generation_runs.json` and a contact sheet `selected_views_review.png`.

Checks: identical framing and scale, the profiles are true 90-degree profiles facing the stated side, true
transparency (alpha 0 outside the figure, no faint aura at alpha 1-15), the same face as input 1, two horns.
