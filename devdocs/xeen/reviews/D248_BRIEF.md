# D-248 brief: two balance calls on U-21's weapons (2026-12-08)

The verification of the second delivery's weapons (U-21, D-246, D-247) found no errors, but two items that follow the
rulings as written and may not fit the game. Answer each question with one ruling and a one-line reason. Read the
rulings in `D246_DECISION.md` and `D247_DECISION.md`, and the rows in `assets_dev/worlds/xeen/source/items.yml`. The
engine tables are `assets_dev/engine/data_tables/items.txt` and `random_items.txt`.

## Q1. Master Nunchakas (12783): tier 5 or tier 4?

- The row is 2d3+9 (average 13), value 450, like 69 Reverend Sceptre, tier 5, weights `[0, 0, 0, 3, 8, 5]`.
- D-246's like rule is the same dice with the nearest Mod2, ties going to the higher. +9 is equally far from 1654
  Thunder Mace (+7, tier 4) and 69 (+11, tier 5), so the tie gave tier 5.
- Every engine tier-5 mace averages 15-17, and tier-6 maces 17-20. The Nunchakas' 450 gold is a tier-4 price, the
  same as Dwarven Morningstar (2d4+8, tier 4). Yet at tier 5 it still drops at treasure level 6 (weight 5).
- Option A: keep it as it is.
- Option B: `tier: 4, weights: [0, 0, 5, 7, 4, 0]`, the same as War Nunchakas (the tier-4 family vector).
- Option C: something else, stated exactly.

## Q2. Harmony (12808, Artifact): keep 2d3+12, or raise it?

- The row is Mace 2d3+12 (average 16), Speed +20, Accuracy +20 (D-247 added both from its text, 4-1), value 20,000.
  Kai Wu's monastery made it in its text, and the party finds it in XD-22's top-floor chest (held for the rebuild;
  party level about 25-29).
- The engine's artifact maces average 18-21: Scepter of Kings 21, Thor 20, Breaker 18 + 20 Body. Xeen's Elder Mace
  does 24 (3d5+15, +15 Endurance).
- Ordinary maces out-damage it: Trollish War Mace 17, Supreme Flail 18, Holy Hammer 17.
- D-247 Q3 kept the contributor's numbers for every artifact (5/5).
- Option A: keep 2d3+12.
- Option B: `bonus: 16` (2d3+16, average 20, between Thor and Scepter of Kings); the text unchanged.
- Option C: something else, stated exactly.

## Context

- Nunchakas use the Mace skill (the user, U-21). The Monk line has no Mace skill, so monks and ninjas cannot use
  them; the user chose this knowingly ("a flail is already a mace"). Not part of this call.
- Other artifacts' numbers are the contributor's, kept by D-247. Every other check passed.

Answer: `Q1: A|B|C <exact change> — <reason>` and `Q2: A|B|C <exact change> — <reason>`.
