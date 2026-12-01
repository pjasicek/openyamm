# D-243: the open calls of MODEL_REMAKE_PLAN (2026-12-01)

The user asked on 2026-12-01 for three Claude deciders on each open call, converging on the best decision. The brief
was `level_generation/creatures/xeen_model_audit_20261130/DECISIONS_BRIEF_20261201.md`. All three deciders checked
the original sprites, the bestiary captures, the rows and bindings, `tiercounts.json`, the installed models, and
every reference to the unbound models. No decider changed any file.

## First round

| Call | Decider 1 | Decider 2 | Decider 3 |
| --- | --- | --- | --- |
| Clouds ogres (X32) | new model | new model | new model |
| Darkside ogres (D42) | D42 skins on `xeen_ogr` | D42 skins on `xeen_ogr` (the orc body would read as big orcs) | move to `xeen_orc` with spear, shield and helm (D42 has the orc's silhouette) |
| Water Dragon | split at X2's next rebuild | split at X2's next rebuild | split; also fix row 11640's height now |
| Polter-Fool | new jester | new jester | ghost with a harlequin pattern, 0 credits |
| Ghost Rider | new mounted knight; fallback a translucent `xeen_kni` | new mounted knight | translucent `xeen_kni` on foot, 0 credits |
| Collision | rows now plus one planned DD-03 rebuild | rows now; rescale Tomb Terror; no forced rebuilds | rows now; rescale Tomb Terror and Ice Troll; no forced rebuilds; Gnome Vampire top measured 152 |
| N8 / N9 | build N8; Gamma Gazer to the hydra | same | same |
| Unbound models | retire them | retire them | retire them, plus `xeen_ogr` if the ogres leave it |

Findings that shaped the outcome:
- D42 is a different picture from X32: grey, fanged, horned helm, blue armour, spear and round shield.
- No horse, rider or jester body is installed anywhere in MM6–MM9. MM8's centaur reads as a centaur, and MM9's
  horses are unrigged statues.
- `mm9_ghost` shows that skinned actors with blended skins draw translucent.
- X2's `lake_beasts` event checks actor group 80, not row 11640.
- X7's slot is tier 5, which the engine always splits 10/50/40 over A/B/C, so a new row is needed for the lake.

## Convergence round

- **Darkside ogres.** Decider 3 accepted `xeen_ogr` with D42 skins: the orc's ears already poke through the skull
  helm, and D40 orc guards share the act. Decider 2 switched to the orc body, with a side-by-side gate that falls back
  to `xeen_ogr`. The majority, two to one, is `xeen_ogr` with D42 skins, adding the orc's spear and shield if the grip
  gate passes.
- **Polter-Fool:** all three chose the jester ("a patterned ghost is still a ghost"; the no-stand-ins rule).
- **Ghost Rider:** deciders 1 and 3 chose the mounted knight, gated by a DD-03 corridor check with the on-foot
  translucent knight as the fallback. Decider 2 chose the foot knight now and a horse only once the Renegade Jousters
  get one. The majority is the gated mounted knight.
- **DD-03:** all three agreed on no forced rebuild. DD-03 takes every change in one pass at its next scheduled
  rebuild, or at once if the rider needs a new collision box there.

The decision is recorded as D-243 in [DECISIONS.md](../DECISIONS.md).
