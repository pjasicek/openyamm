# Ghoul tiers (T → R, lane M1, 2026-12-12)

| Tier | Monster | Maestro set | Masters | Why its own masters |
|---|---|---|---|---|
| A | Plague Ghoul (745) | `xm1256` | `references_hd/` | bare torso and lower legs, torn indigo knee shorts, back tattoo, white hair |
| B | Rotting Ghoul (746) | `xm1257` | `references_hd/tier_b/` | red leather laced top and slashed tights, white hair |
| C | Pestbringer Ghoul (747) | `xm1258` | `references_hd/tier_c/` | black slashed leather top and tights, red foot covers, one black bracer, black hair, red eyes |

The base unitard's area is skin on A (torso, knees down) and leather on B and C; the slash patterns, A's shorts hem, C's
single bracer and the hair colours are pattern differences no ramp on one paint reaches. Each tier gets its own masters
(edits of the same base masters) and its own head set (face yes).

## Departures from Maestro (shape)

- The base's long swept-back hair stays (Maestro: short spiky hair / mohawk); painted white (A, B) or black (C).
- C's closed top and the shoulder pad: the shoulder pad is not drawn; the top is painted inside the base's sleeveless
  unitard outline.

## Review touch-ups (2026-12-12)

Head fronts registered to the base head's eyes, nose and mouth (`rise_of_baa/scripts/m1_landmarks.py`; Codex drew them low from the body crop). A/B/C 13/17/13 px low, now 1 px. Heads B and C: teeth pale cream (#e4dabb) in front and side views, as their body masters and Maestro. Touch-ups by `m1_touchup.py` (plan `m1_touchups.json`, alpha untouched; untouched masters in `raw/pretouch/`, runs in `touchups_applied.json`). A re-run of a finish step must be followed by `m1_heads_finish.sh` (heads) or `m1_touchup.py --fresh` (bodies).
