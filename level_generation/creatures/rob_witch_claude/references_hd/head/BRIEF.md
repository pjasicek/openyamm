# Codex brief: head turnaround for the Baa witch (rob_witch_claude, Rise of Baa N4, tiers A and B)

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_witch_claude/references_hd/head/` (tier A)
and `references_hd/head/tier_b/` (tier B). No builds, no Meshy. Use your built-in image generation tool. Requested by
lane L4 (the 1K head set of the model; ORCHESTRATOR.md: large faces N1-N4 get a head turnaround).

## Inputs (attach, in order)
1. `../clean/01_front.png` and 2. `../clean/00_three_quarter.png` (tier A) / `../tier_b/clean/01_front.png` and
   `../tier_b/clean/00_three_quarter.png` (tier B): the accepted full-body masters. The face, skin tone, eyes, hair colour
   and proportions authority: the head turnaround must be the SAME woman.
3. `level_generation/creatures/rise_of_baa/native/xm1220/standing_views.png` (tier A) or `.../xm1221/...` (tier B):
   Maestro's original frames, identity only.

## Deliverables per tier: 1254x1254 if available, else 1024x1024, true transparent background
| File | View |
|---|---|
| `01_front.png` | straight front, head level |
| `03_left.png` | pure 90-degree profile of her LEFT side: she faces IMAGE LEFT (only one eye visible) |
| `02_back.png` | straight behind |
| `04_right.png` | pure 90-degree profile of her RIGHT side: she faces IMAGE RIGHT |

Bust only: the head, the hair and the bare neck, cut flat just below the collarbones' top. NO pauldrons, NO bodice
straps, nothing in front of or behind the head. The head faces exactly along the view (no turn, no tilt).

Identity, tier A (Coven Witch): fair skin, an adult face with the masters' make-up, long wavy GOLDEN-BLONDE hair parted in
the centre, close to the skull on top (the Succubus variant adds horns there later), falling over both shoulders and
down the back to the shoulder blades. Tier B (Witch of Baa): the same face and hair shape, bright RED-ORANGE hair,
purple-violet eye shadow, dark lips; no tiara. The two tiers' four views must share one outline (tier B is a repaint).
In the back view the hair covers the whole back of the head and neck. Hair silhouette identical in all four views.

Camera: orthographic, even soft neutral studio light, no cast shadows, centred, the head plus hair filling about 80 % of
the image height. No text, no floor.

Generate tier A's `01_front.png` first and use it as an input for the others; tier B as an edit of tier A's four
views. At most one corrective regeneration per view. Keep raw returns in `raw/`. Write `generation_runs.json` and a
contact sheet `selected_views_review.png` per tier.

Checks: identical framing and scale, the profiles are true 90-degree profiles facing the stated side, true transparency
(alpha 0 outside the figure, no faint aura at alpha 1-15, RGB zero under alpha 0), the same face as input 1.

## Addendum, coordinator item 18 (L1, 2026-12-11): paint on the model's own head outline

The coordinator asks for the views on the base head outline, as the other families' head masters. The base is the
witch model itself: `head/base_views/` holds `01_front.png`, `02_back.png`, `03_left.png` (she faces IMAGE LEFT),
`04_right.png` (faces IMAGE RIGHT), 1254 x 1254: orthographic renders of `export/rob_witch_lod0.glb` in its rest pose,
cut flat at the neck (body, shoulders and pauldrons removed), with the current paint; the cameras are in
`base_views/cameras.json` for projecting the masters back. **Each view is an EDIT of the base view of the same
name**: same canvas, scale and position, every outline pixel kept (the hair veil's outline, the flat cut). Only the
surfaces change: a refined, finely detailed face (the masters' face: fix the current paint's smeared nose and
off-centre mouth), finely rendered hair strands in the tier's colour, close to the skull on top as now (room for the
Succubus horns). In the profiles the hair veil hides the face, as in the base views: keep it so (the visible ear tip or
nose tip as the base shows them). This replaces the size and framing rules above; the identity rules stay. Claude
conforms the alpha to the base views afterwards.
