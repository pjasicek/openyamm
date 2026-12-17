# Titan tiers (T → R, lane M1, 2026-12-12)

| Tier | Monster | Maestro set | Masters | Why its own masters |
|---|---|---|---|---|
| A | Corrupted Titan (757) | `xm1211` | `references_hd/`, head `references_hd/head/` | bare chest and legs, a red-and-white striped loincloth, copper bracers, gold helmet with a dark red crest |
| B | Fallen Titan (758) | `xm1212` | `references_hd/tier_b/`, head `head/tier_b/` | golden-bronze leaf-scale vest and skirt, bare forearms, dark boots with gold plates, brown crest |
| C | Doom Titan (759) | `xm1213` | `references_hd/tier_c/`, head `head/tier_c/` | blue stone skin, bare chest, a blue kilt with a white triangle border and purple front panel, blue helmet and violet crest |

The three sets differ in pattern and in which parts are armour, cloth or skin (CLAUDE_CREATURE_TEXTURES.md: "bake a
separate base colour for a tier only when it differs in pattern or detail"): a ramp on one paint cannot turn scale
armour into bare skin or a striped cloth. So each tier gets its own body masters and its own head masters (helmet
metal, crest and skin colour differ), all edits of the same base masters, and its own Meshy paint on the same mesh and
UVs. The skin regions of A and B share a colour family; C's blue skin is its own.

Accepted departure (paint only, no geometry): where a tier is bare (A's chest, shins; B's forearms; C's chest), the
base's armour shapes (vest rims, greaves, bracers) stay in the mesh and are painted as skin, so they read as slightly
heavier muscles; Maestro's winged helmet flanges on A are not modelled.

## Review touch-ups (2026-12-12)

Head fronts registered to the base head's eyes, nose and mouth (`rise_of_baa/scripts/m1_landmarks.py`; Codex drew them low from the body crop). A 6 px and B 16 px low, now 1 px; C 5 px, kept. C 03_left: the pink smear on the kilt edge recoloured to the kilt blue. Touch-ups by `m1_touchup.py` (plan `m1_touchups.json`, alpha untouched; untouched masters in `raw/pretouch/`, runs in `touchups_applied.json`). A re-run of a finish step must be followed by `m1_heads_finish.sh` (heads) or `m1_touchup.py --fresh` (bodies).
