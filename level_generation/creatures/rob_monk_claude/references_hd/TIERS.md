# Monk tiers (T → R, lane M1, 2026-12-12)

| Tier | Monster | Maestro set | Masters | Why its own masters |
|---|---|---|---|---|
| A | Monk of Baa (781) | `xm1106` | `references_hd/` | plain dark-brown homespun robe, grey-brown rope, no trim |
| B | Penitent of Baa (782) | `xm1107` | `references_hd/tier_b/` | ultramarine robe with gold piping on the cowl edge and hood, a white star emblem on the chest, gold rope |
| C | Flagellant of Baa (783) | `xm1108` | `references_hd/tier_c/` | crimson robe stained to olive-ochre at the hem, gold-ochre hood, gold piping and rope |

B and C carry piping and an emblem that A lacks, and C's hem-to-hood gradient is a pattern across the robe region (the
T version needed two gradient channels for it): a ramp on one paint cannot add the piping, the emblem or the stain. So
each tier gets its own masters (edits of the same base masters) and its own paint on the same mesh.

## Faces

The base hood opening is a black void (no face geometry). Maestro: A (xm1106) shows a readable bearded face in the
hood, C (xm1108) a bearded face with the hood brim low over the eyes, B (xm1107) a black void. The body masters keep
the void black in all tiers. A face set for A and C needs head renders of the hood interior from the build lane
(asked through the orchestrator, 2026-12-12); B needs none.

Head sets (2026-12-12): B1 grafted a recessed face mask inside the hood and rendered the head part
(`head_renders/`, base `rise_of_baa/work_l1/head_bases/rob_monk_hood/`). A (`head/`) paints the brown hood and a
bearded weathered face; C (`head/tier_c/`) the gold-ochre-to-crimson hood with gold piping and the same face under a
white blindfold with a red mark (Maestro's white band over the eyes). The face reference was Maestro's front head,
upscaled (`scripts/m1_maestro_face.py`), since the body masters show the void. Fronts: laid on the base by their
outline (the clay base defeats the edge-match landmark gate), then the eyes (A, 11 px low) and the blindfold (C, 28 px
low) set on the clay eye sockets by a vertical remap (`REMAP_Y` in `scripts/m1_landmarks.py`); nose and mouth within
6 px by eye. C's hood recoloured row by row from the C body master's hood (`m1_touchups.json`, ramp_match, via
`scripts/m1_monk_plan.py`). B has no head set: the face renders as a near-black ramp of A's head texture (the void).

Head review round 1 (`reviews/heads_20261212/`: A passed by all three; C failed by two): C's front had the opening
drawn as a round arch wider at the top than the base's diagonal brim, and its nose and mouth 9 px low. Fixed in the
registration (`ARCH` and `REMAP_Y` in `scripts/m1_landmarks.py`: the piping laid on the clay face boundary row by
row, nose and mouth raised 9 px). C's bold damask (not on the body or Maestro) flattened to the folds with the body
front hood's own faint grain laid on, and the blue-violet cast on the back flap tips repainted (ramp_match options
flatten, weave).

Head review round 2 (`reviews/heads_20261212_r2/`): all three PASS WITH NOTES for A and C, no hard faults. Notes
left open (optional): C 02/04 near-black slivers at inner flap edges and hem, 1-2 px yellow specks on the C 04 crown,
the mirrored tile of the C grain, C piping a little bronzer than the body's, C nose 3 px low/left (inside 6 px).

C clean-ups after round 2 (orchestrator, no further review): nostrils raised 4 px (now rows 591-594 against the clay's
588-591; lip seam 642 = clay), near-black slivers on 02 inner flaps and 04 hem refilled with the neighbouring crimson,
crown specks on 03/04 and two red dots on 03 removed (`m1_touchups.json` via `scripts/m1_monk_plan.py`; ops shift
fixed, fill_rule, despeckle). Before/after: `head/tier_c/cleanup_before_after.png`. The automatic landmark gate cannot
read the untextured monk clay (edge correlation 0.2-0.5, so it reports FIX on both monk heads whatever the paint);
the nose (nostril rows against the clay's), eyes and lip seam were checked by direct measurement instead. Accepted by
the orchestrator 2026-12-12.
