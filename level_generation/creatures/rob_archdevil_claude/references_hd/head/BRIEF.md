# Codex brief: head turnaround for the Archdevil (rob_archdevil_claude, Rise of Baa, V of the Baa devil)

Lane L1, 2026-12-11 (L2's part brief `../BRIEF.md`, "Head turnaround"; ORCHESTRATOR.md §4.1: large faces get the head
turnaround, from the body masters). Scope: image generation only. Write ONLY into
`level_generation/creatures/rob_archdevil_claude/references_hd/head/`. No builds, no Meshy. Use your built-in image
generation tool. For the model's 1K head set (lane L2). The body masters are in review at the same time; this set
follows them.

## Inputs (attach, in order)
1. `raw/input_front_head.png`: the head of the front body master (`../01_front.png`), enlarged 3x.
2. `raw/input_three_quarter_head.png`: the head of the three-quarter master (`../00_three_quarter.png`), 3x.
3. `raw/input_left_head.png`: the head of the left profile (`../03_left.png`), 3x.
4. `../01_front.png`: the whole front body master (proportions, skin, horn size).
5. `level_generation/creatures/rise_of_baa/native/xm1430/standing_views.png`: Maestro's frames, identity only
   (transparent PNG, palette index 0 is background; views 0 front .. 4 back).

Inputs 1-4 are the face, skin, eye, ear, hair, beard and horn authority: the head turnaround must be the SAME Archdevil.

## Deliverables: 1254x1254 if available, else 1024x1024, true transparent background
| File | View |
|---|---|
| `01_front.png` | straight front, head level |
| `00_three_quarter.png` | three-quarter front, head turned 45 degrees toward IMAGE RIGHT (his left) |
| `03_left.png` | pure 90-degree profile of his LEFT side: he faces IMAGE LEFT (only one eye visible) |
| `02_back.png` | straight behind |
| `04_right.png` | pure 90-degree profile of his RIGHT side: he faces IMAGE RIGHT |

Bust only: the head with both horns, the ears, the hair and the beard, and the bare neck, cut flat just below the top
of the collarbones. NO pauldrons, NO collar, NO armour (those are body parts).

Identity: glossy crimson-red skin (the same red as the masters); a hard, lean, adult face with a heavy brow and a
scowl; glowing YELLOW eyes (no iris detail) with ORANGE-YELLOW flame marks rising from the brows up the forehead, as
in inputs 1-2; long pointed ears; black hair swept straight back from the forehead to the nape, falling behind the
neck; a long thin black chin beard (goatee) hanging below the chin. Two large pale grey-ivory RAM horns, ridged: from
the temples each curls back, down and forward into a full spiral beside the side of the head; each coil about
two-thirds of the head's height, the SAME size as in input 1 (the devil's head set came out about 10 % short in the
horns: measure against input 1, horn coil height to head height). Exactly two horns; no crown of small spikes. Horn
silhouette identical in all views (the front and back views mirror each other).

Camera: orthographic, even soft neutral studio light, no cast shadows, centred, the head plus horns filling about
80 % of the image width and the same scale in all five views. The head faces exactly along the view (no turn beyond
the stated angle, no tilt). No text, no floor, no glow fringe round the eyes beyond the eyes and flame marks.

Generate `01_front.png` first and use it as an input for the others. At most one corrective regeneration per view.
Keep raw returns in `raw/`. Keep each return's own alpha unchanged (do NOT threshold, key, copy or rebuild alpha).
Write `generation_runs.json` and a contact sheet `selected_views_review.png`.

Checks: identical framing and scale, the profiles are true 90-degree profiles facing the stated side, true
transparency (alpha 0 outside the figure), the same face as input 1, two ram horns at the body masters' size.
