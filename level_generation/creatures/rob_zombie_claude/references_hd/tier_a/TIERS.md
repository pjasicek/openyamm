# Zombie tiers A and B (T → R, lane M1, 2026-12-12)

| Tier | Monster | Maestro set | Masters | Why its own masters |
|---|---|---|---|---|
| A | Infected Dead (772) | `xm1229` | `references_hd/tier_a/` | dark grey-brown skin, chest torn open over ribs and guts, cut arms, red belt, black-brown breeches, glowing eyes |
| B | Putrid Walker (773) | `xm1230` | `references_hd/tier_b/` | pale lavender skin, stitched chest, flank wound over ribs, red belt, brown breeches, bone peg leg |
| C | Plague Zombie (774) | `xm1231` | `references_hd/` (lane L1, kind V) | not M1's: shirt, helmet, boot and pickaxe parts |

The wounds, the stitched seam and the peg leg are patterns no ramp reaches: A and B each get their own masters and a
head set (face yes), all edits of the `mm7_m438_claude` masters. Tier C's V masters sit in `references_hd/` itself, so
M1's tiers go to `tier_a/` and `tier_b/`, with this brief and file in `tier_a/`.

## Departures from Maestro (shape)

The base's headband is painted as skin; the held forearm (a separate model) and B's cleaver are not drawn; B's peg leg
is painted on the base's flayed right shin (the image-left leg in the front view) (bone from knee to ankle, the foot stays).

## Claude's gate (2026-12-12)

- Tier A RUN 1: the first wording (open chest, organs) was declined by the image generator's content filter; the brief
  now asks for a stylised, dry decay (bare ribs over dark dried tissue, no gore), and the retry passed.
- Tier A 00: Claude selected Codex's first draft (`raw/run1_1.png`, alpha IoU 0.961) over its pick (0.918): it keeps
  the base trousers' shape (left leg full, right leg torn at mid-shin) where the pick narrowed the calves into knee
  breeches inside the wide trouser mesh. Recorded in `generation_runs.json` (`claude_overrides`).

## Review touch-ups (2026-12-12)

Head fronts registered to the base head's eyes, nose and mouth (`rise_of_baa/scripts/m1_landmarks.py`; Codex drew them low from the body crop). A: the edge match is unreliable (open mouth painted on closed lips, white eyes over irises), so A's left eye (16 px left) and nose (15 px high) were moved by hand-measured local moves (`LOCAL` in m1_landmarks.py); now eyes within 2/5 px of the base pupils, nostrils on the base's, the open mouth centred on the base lip line. B: eyes and nose 0-1 px; the open mouth's centre 2 px from the lip line.

Review round (r1/r2): B's left lower trouser leg, painted as bare skin over the mesh's trouser tube, is now dark brown cloth to the ankle (base fold shading in B's trouser colours, tier A's frayed hem carried over); A 00/01/04 paint the base's hanging rope-belt ends as red strap ends copied from B (as A 03); head A's nose moved 7 px right (nostrils within 3 px). Touch-ups in rise_of_baa/scripts/m1_touchups.json, untouched masters in raw/pretouch/. The front still paints the headband as skin (r1: acceptable).
