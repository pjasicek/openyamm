# Storm Elemental tiers (T → R, lane M1, 2026-12-12)

| Tier | Monster | Maestro set | Masters | Ramps |
|---|---|---|---|---|
| A | Whispering Elemental (817) | `xm1034` | `references_hd/` | none |
| B | Tempest Elemental (818) | `xm1035` | tier A's masters | paler cyan with a white highlight (the T ramps: skin #62d2da, tail #80d8de, highlight #e4ffff) |
| C | Storm Elemental (819) | `xm1036` | `references_hd/tier_c/` | none |

Maestro's A and B are the same cyan wind body; B differs in a paler, whiter tone and more see-through holes (which a
texture cannot show), so B is tier A's paint on a paler ramp. C is a dark teal storm body with branching lightning
cracks: a pattern, so its own masters.

## Faces (plan: judge)

No head set. Maestro's faces on all three tiers are smoothed shapes of the same translucent material with no readable
eyes, nose or mouth (C shows only two spark eyes). The body masters paint the head in the body's wind material with
faint features, and the base's topknot, beard, bands and waistband are painted in that material too (no gold, no hair).

## Departures from Maestro (shape)

The base djinn (the user's choice of 2026-12-10) keeps its curled tail, pointed ears, topknot and beard as shapes;
Maestro's straight tornado column and fists are not drawn.

## Review touch-ups (2026-12-12)

A 01_front: the face paint moved up 8 px onto the base's features (now 0 px). Touch-ups by `m1_touchup.py` (plan `m1_touchups.json`, alpha untouched; untouched masters in `raw/pretouch/`, runs in `touchups_applied.json`). A re-run of a finish step must be followed by `m1_heads_finish.sh` (heads) or `m1_touchup.py --fresh` (bodies).
