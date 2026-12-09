# Kore ground plants (lane T)

The plant atlas `kr_plants.png` (4 by 4 cells of 256 by 192, as MM7's `plants_v4.png`), its families
(`families_v2.yml`, Kore's own) and what grows on each ground (`plants.yml`, read by `tools/terrain_materials.py
plants --world kore`). Names frozen 2026-12-05 (T0-2); the atlas and both files come with T0-6. Until then lane O
stands in with MM7's families under these names in its staged root.

| Cells | Plants | Family | Grows on (ground of `art/terrain/world.yml`) |
| --- | --- | --- | --- |
| 0, 1 | short meadow grass, the clump base layer (MM's cell numbers, so `clump` and `overhead_fade` carry over) | `meadow` | `meadow` |
| 2, 3 | clover, short | `clover` | `clover` |
| 4, 5 | meadow flowers in two restrained mixes (white, yellow) | `meadow` (flower clusters) | `meadow` |
| 6 | blue and pink flower spikes | `meadow` (flower clusters) | `meadow`, River Meads |
| 7 | tall seed-head grass | `meadow` (verges, uncut patches) | `meadow` |
| 8, 9 | reeds | `reeds` | `moss` and `mud` banks, paddies |
| 10 | frost grass | `frost_grass` | `frost` |
| 11 | fern | `fern` | `moss`; Lastleaf's woodland ground |
| 12, 13 | grain, 128 tall | `grain` | `stubble`, by lane O's per-cell density mask |
| 14 | stubble, short | `stubble` | `stubble` in the swath |
| 15 | dry orchard grass | `dry_grass` | `dry_grass` |

Rules (`MEADOW.md`): short mats within a tenth of their ground's colour; restrained colour, never flowers on every
metre (Firstleaf's saturation ceiling is about 0.45, `art/look/LOOK.md`). Plants follow tile grounds: a deck's
plant grounds are the two land families it paints (plan 10.12); if two cannot carry a deck's four kinds, that is a
decider's question, not lane T's to work round.

Card sizes and spread (2026-12-05, lane O's note on kr_p1 round 3: the meadow read as scattered clumps, the grain as
sparse stalks): the deck's ceiling (115,000) holds the count at about 7 cards a cell, so the cards grew instead
(meadow 165 x 105, clover 150 x 70, grain 100 wide), the patch noise evens out (`density_variation` 0.55) and uncut
patches add height (`tall_grass_chance` 0.12). Tints: meadow [0.86, 0.84, 0.6], clover [0.86, 0.86, 0.68], against
the brighter lawns of `art/terrain/world.yml`.
