# Corrupted Angel tiers (T → R, lane M1, 2026-12-12)

| Tier | Monster ids | Maestro set | Masters | Paint |
|---|---|---|---|---|
| A | 658, 659, 660 | `xm1002w` (one stand set for all three rows; MonList Corrange A/B/C, tint 0) | `references_hd/` (body), `references_hd/head/` (face) | the Meshy paint |

Maestro draws one set for the three rows (`native/xm1002w/info.json`: same frames, no MonList tint), so there is one
master set, one paint and no B/C ramps. The T version had one skin (`rob_corrupted_angel_a`) bound by all three rows;
the R version keeps that. If the H3 layer later wants the three rows told apart, ramps on the region mask can be added
then (colour only; no pattern difference exists in Maestro's art).

## Review touch-ups (2026-12-12)

Head fronts registered to the base head's eyes, nose and mouth (`rise_of_baa/scripts/m1_landmarks.py`; Codex drew them low from the body crop). Front 9 px low, now 3 px.
