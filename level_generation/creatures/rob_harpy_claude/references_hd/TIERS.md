# Harpy tiers (T → R, lane M1, 2026-12-12)

| Tier | Monster | Maestro set | Masters | Why its own masters |
|---|---|---|---|---|
| A | Plague Harpy (787) | `xm1085` | `references_hd/` | teal scaly skin with an ochre belly band, green lace bra and briefs, charcoal wings, dark hair |
| B | Carrion Harpy (788) | `xm1086` | `references_hd/tier_b/` | pale skin, steel bra with red lining, red leather briefs, steel vambraces, brown wings, white hair |
| C | Evil Harpy (789) | `xm1087` | `references_hd/tier_c/` | tan skin, bronze bra, leather strip skirt, olive-gold wings with a yellow leading edge, circlet |

The skin, wing and bra materials change across regions together and carry patterns (A's belly band, C's yellow wing
edge, B's red lining): one master set per tier on the same mesh, and a head set per tier (face yes).

## Departures from Maestro (shape)

- Maestro's crouched pose, thin bird legs and dagger are not drawn: the base's feathered thighs, legs and tail stay and
  are painted in the tier's colours (A teal skin, B brown feathers, C olive scales).
- C's leather skirt is painted inside the base loincloth's outline.

## Review touch-ups (2026-12-12)

Fronts were within 3 px; not registered. C: the strip skirt is cut back to the base loincloth (front V) and the belt; the thigh tops are repainted as olive feathers from the base's own feather shading (region from tier B's feather paint), all five views. C 02_back: the smudged top primary tips repainted from the base shading in the wing's olive. B 00: the cup spike past the cup edge refilled with skin. Touch-ups by `m1_touchup.py` (plan `m1_touchups.json`, alpha untouched; untouched masters in `raw/pretouch/`, runs in `touchups_applied.json`). A re-run of a finish step must be followed by `m1_heads_finish.sh` (heads) or `m1_touchup.py --fresh` (bodies).
