# The Summoner calibration

## 2026-12-15 · Stronger pets and mixed pairs from Expert

This pass deliberately prioritizes a viable solo opener and high pet damage. The earlier balance targets below
are historical. The new mixed build exceeds the previous party speed target.

An unequipped level-one Summoner in New Sorpigal took these measurements in the game. Mend is the change
after 40 damage, capped by missing HP. Ward is the fresh shield on the wolf.

| Rules | Wolf HP | Damage | AC | Mend | Ward |
|---|---:|---:|---:|---:|---:|
| Standard | 81 | 4 | 6 | 40 | 21 |
| MAW | 50 | 3 | 3 | 25 | 13 |
| Nightmare with Doomfall Doom | 52 | 4 | 3 | 26 | 14 |
| Nightmare with Beyond Madness and Doomfall Doom | 55 | 3 | 3 | 28 | 15 |

In the same Nightmare Doomfall encounter, Archer 475 killed the old 19 HP wolf with one shot. The new wolf
survived the first shot at 9/52 and died on the second without support. In `summoner/new_sorpigal.yml` a
level-five Expert's Bear and Imp beat two Goblins, a Shaman and a King with Ward and Empower and no help
during the fight. This checks one group on MAW solo. `summoner/training.yml` exercises both promotion hooks
and all four Beast forms with simulated skill training.

The five Standard and four MAW combat measurement scenarios in `validation/` also ran. The Standard Bear
at 10 had 164 HP, the Griffin at 30 had 998 HP, and the level-60 mixed pair had 1,988 and 497 HP.
The Nightmare level-50 Griffin had 2,081 HP. The level-200 twin Elementals each had 23,188 HP.
These are the characters and gear in those fixtures.

For a limited rerun, use the saved routes for seeds 1–3 on MAW and Nightmare. Use `SUMMONER=1`,
`SOLO_STAGES=10,50,200`, `SOLO_BUILDS=summoner_beast,summoner_fiend,summoner_mixed,archmage` and
`PARTY_VARIANTS=base,sorc_beast,sorc_fiend,sorc_mixed,cleric_beast,two,three`. Regenerate harness rows for
the protection and regeneration fields before running `summonerfight.py`.

Medians over seeds follow. Solo pet share weights each group's share of damage by its monster count. Party time
compares seconds per monster against the reference five, replacing its Sorcerer with the mixed Summoner.
Stage is the route checkpoint, which can differ from character level.

| Difficulty | Stage | Solo pet share | Solo seconds per monster | Party time vs reference |
|---|---:|---:|---:|---:|
| MAW | 10 | 72.2% | 0.66 | 60% |
| MAW | 50 | 99.9% | 0.21 | 59% |
| MAW | 200 | 100.0% | 0.20 | 72% |
| Nightmare | 10 | 74.3% | 1.16 | 70% |
| Nightmare | 50 | 99.4% | 0.36 | 62% |
| Nightmare | 200 | 97.3% | 0.35 | 73% |

The fight model sends incoming attacks to taunting pets while they live, averages damage and omits travel
and positioning. It includes timed summons. Its near-zero damage to party members is optimistic. If playtests
confirm excessive power, check late pet damage and protection first, preserving the early wolf and heals.

## Previous calibration (phase 7 and v2, 2026-12-11)

The Summoner (Summoner, Conjurer, Archsummoner; devdocs/hotn/CLASSES.md) against today's classes: the MAW solo
simulation at the stages 10, 50, 200, 500 and the end on all eight difficulties, the MAW party of five with one or more
members swapped for a Summoner, and Standard's damage and effective-HP table at 10/30/60. Briefs:
`devdocs/plans/summoner_implementation/PHASE7_CALIBRATION.md` (phase 7) and `FOLLOWUP_CALIBRATION_V2.md` (v2). How the
simulation models the pets: README, "The Summoner calibration", and `scripts/summonerfight.py`'s docstring. Work
directory `output/maw_solo_sim_summoner/` (`results_before/`, `results_after1/` for phase 7, `results_v2a/` with the
unit fix and the two rules on phase 7's numbers, `results_v2b/` final; `harness_v2a/`, `harness_v2b/` the harness
rows). Results page with the charts (private Artifact): https://claude.ai/artifact/SJysKXQxU7R77dgn33Ex3P.

## Calibration v2: reading

- **The unit fix (call-out).** Every December run read the party's bows and spells 1.67× too strong: the harness's
  `mawPowerReport` rates are per 100 ticks since the MAW sync `630c7712a7`, and `realfight.py`, `sim.py` and so
  `summonerfight.py` scaled them by ticks/60 (README, "The power unit"). Fixed through the resolver, with a check that
  stops a run when the rows' stated unit and the measured one disagree. Effect on the class spread, the same builds
  (table below): groups-beaten medians move 0-2 points, the lows drop up to 9 (Doom end 43 to 34 %), clear-time
  medians rise 0-17 % (Nightmare 500 1.60 to 1.88 s a monster) and the slowest builds up to 1.9× (Madness 500 82 to
  158 s); nothing moves at 10 and 50 solo. The reference party (its Sorcerer and Archer) is 9-47 % slower (MAW 200
  0.50 to 0.73 s a monster). Phase 7's party verdict was therefore against a reference that was too fast: with the
  right unit (and the two rules below) its numbers made a Fiend Summoner in the Sorcerer's place clear in 0.59-0.84
  of the time from 200 up with 0.70-1.05 of the damage taken, and two or three Summoners in 0.41-0.86, all safer
  (`results_v2a/`).
- **Two rules** (code, both rulesets): a pet gains a resistance bonus by its summoner's Summoning mastery on every
  resistance of its row (pets.yml `mastery_resistance`: Standard E 10, M 20, GM 30; MAW E 20, M 40, GM 60, as a MAW
  point halves less), never up to immunity (stops at 199; a row immune stays immune), against monsters' blows
  (a monster's missile meets no resistance on any actor), and shown in the inspect panel. A monster's hit roll on a
  pet uses the summoner's level in both rulesets (`petArmorRollLevel`), no longer the monster's table row level.
- **Retune** (Summoner numbers only, pets.yml): MAW `damage_scale` 4.2 to 3.0; the Fiend's damage share under MAW
  0.8 to 0.45 (`kind_damage_share`, new; Standard keeps 0.8); MAW `level_scale` level 10 0.7 to 0.3, level 200 0.11
  to 0.10; MAW `extra_summoner_share: 0.4` (new: n Summoners each keep (1 + (n − 1) × 0.4) / n of their pets' HP and
  damage, 0.7 for two, 0.6 for three); Standard `level_scale [[30, 1.0], [60, 0.65]]` (new; pets, Ward and Mend past
  level 30).
- **Solo (MAW)**: inside the class spread on groups beaten at every stage and difficulty, never above the Dragon or the
  Seraph. From 50 up between the median and the top (Madness 200: 83 % with the Beast, median 47 %, Dragon and
  Seraph 100 %), below the median at the end of the hardest difficulties (Doom end 67 % against 90 %, Insanity end
  63-67 % against 88 %). Level 10 is now weak on Doom to Madness (5-7 % against medians of 12-20 %, the range from 2-3
  %), and its clear speed at Doom 10 is the slowest of all (32 s a monster against 25 s): the one miss, kept on purpose
  (decisions below). The Command path adds 0-17 points from 200 up.
- **One Summoner in the party (MAW, 200 to the end; Madness 500 and the end left out, where the reference beats almost
  nothing)**: in the Sorcerer's place a Fiend Summoner clears in 0.87-1.15 of the reference's time and its members
  take 1.00-1.42 of the damage (a trade: about as fast, the Fiend draws no one); a Beast Summoner is slower (1.07-1.38)
  and far safer (0-0.84: the Beast taunts); a Beast and a Fiend (`sorc_mixed`, Grandmaster) 0.94-1.21 with 0.04-1.02
  of the damage. In the Cleric's place a Beast Summoner clears in 0.85-1.00 and its members take less (0-0.57). At 50
  the Fiend is 0.93-1.24 with 0.95-1.37 of the damage, the Beast 1.01-1.34 and safer. At 10 the pets are still the
  quick side: a Fiend 0.72-1.00 with 0.79-1.03 of the damage (Normal 10 the outlier at 0.72/0.79, Hard to Nightmare
  0.86-0.89 with 0.91-0.98).
- **Two and three Summoners (MAW)**: from 200 up two clear in 0.88-1.16 and three in 0.88-1.39 of the time, all with
  less damage taken, so at most 12 % faster (Doom 200, both); at 50 0.86-1.19, the fastest Doom and Madness 50
  (0.86-0.87, safer). Madness 500 (0.79-0.82) is measured against a reference that beats almost nothing. Stage 10
  stays quicker (two 0.66-0.83 at Normal to Nightmare), as one Summoner does there.
- **Standard**: inside its spread at 10/30/60. 10 and 30 unchanged (12.5 and 29.8 damage a second). At 60 the
  Archsummoner deals 58.0 a second (phase 7 71.3; ArchMage 95.3, Champion 41.9) and with its Beast as a body has an
  effective HP of 1,682 (phase 7 1,576; Champion 1,736). Without the retune the two rules put it at 2,603: the table
  now counts the pet row's own resistances (the Earth Elemental's physical 20: 1,994) and the Grandmaster's +30.

## Decisions (v2)

- **The Fiend under MAW**, not the shared shares: in a MAW party the Fiend never draws a monster, so its damage came
  free of risk; damage alone (`damage_scale` 3.0, tried) left it faster and safer at 200. Its own MAW damage share
  (0.45) makes it a trade at every stage from 50 up and keeps Standard's Fiend as it was.
- **The stacking rule is needed** (brief's condition): with one Summoner tuned, two and three were still up to 21 and
  32 % faster, and safer, from 200 up. `extra_summoner_share` 0.5 and 0.65 left stage 10 at 0.5-0.6; 0.4 with the
  level-10 point lowered keeps them within 15 % from 50 up. Counted as the party's members who know Summoning (the game's
  `partySummonerCount`), so a hireling or a second hero with the skill counts; Standard has no rule.
- **Level 10 at 0.3**: the party at stage 10 is at level 4-5 and the solo hero at 10-12, both on the first point of
  the curve. At 0.7 (phase 7) a Fiend Summoner was twice as fast and twice as safe at stage 10; at 0.45-0.5 still
  18-36 % faster and 8-30 % safer. 0.3 brings the party within 11-14 % (Normal 10 apart) and leaves the solo
  Summoner inside the range on groups beaten (at the bottom on Doom to Madness). A curve with an extra point at 5 (0.3) and 11 (0.4) was tried: solo Doom 10
  clear speed stayed outside (26 s against 25 s) and Insanity 10 moved out (45 s against 29 s) on runs where the
  Summoner beats under 12 % of groups, so the plain curve stays.
- **Standard at 60**: the level scale, not `hp_scale` (10 and 30 were fine) nor smaller bonuses (without any bonus the
  row's own resistance alone gives 1,994, above the Champion). 0.65 at 60 brings the Beast's body just under the
  Champion's and the damage second of five, behind the ArchMage.
- **Cleric to Beast faster and safer** (0.85-1.00 from 200 up, 0.78-0.96 at 50) is accepted as a role trade: the
  Summoner gives up all of the party's healing, which the model counts only as damage not taken.

## What changed in phase 7 (MAW only)

- `engine/layers/summoner/pets.yml`: `stat_divisor` 1000 to 8000 (MAW-only), and MAW ruleset knobs: `skill_percent:
  0.25` (Standard keeps 1), `hp_scale 1.0`, `damage_scale 4.2`, `armor_scale 0.1` and `level_scale`
  `[[10, 0.7], [50, 0.22], [200, 0.11], [500, 0.05]]` (log-log between, flat past the ends) on the pets' HP, damage
  and armour and on the anchor HP of Ward and Mend.
- `game/rules/SummoningSpellRules.h` `MawNumbers`: Ward share 0.4 to 0.13, Mend 0.6 to 0.2.
- Tried and dropped: a falling mastery step (it made a higher mastery weaker at the same level), lower kind shares
  alone (the Beast stayed unhittable).

## Validation against the game (headless, MAW; phase 7 numbers)

`validation/validate_summoner_*.yml` with `scripts/summoner_validate.py`:

- Archsummoner level 200, two Beasts against four goblins: the game kills them in 5 s (walk-in included), the model
  in 4.8 s of fighting; a Beast lost 648 HP in 5 s, the model about 150 a second each with all four on the two.
- Two Fiends: three goblins dead in 6 s, the last fled at 21 HP and died at 16 s; the model 1 s of fighting.
- Conjurer level 50, one Beast against three goblins: 9 s, model 3.3 s of fighting; the Beast lost 44 HP (model 11 a
  second at most).
- Level 200 against four level-300 Goblin Kings: the pets die in 1-2 s.
- Standard pet fights (`validation/standard_fight_*.yml`, the hero immortal and not casting) against three monsters of
  the level: an Expert Beast dies to three Ratmen in about 7 s (level 10) and a Master Beast to three Troll Warriors
  (30); a Fiend deals 1.4 / 7.7 a second (table 4.1 / 13, walk-in and range included); the level-60 pair kills three
  Minotaur Warriors in 19 s (81 a second against the table's 39).

v2 checked the game against the new numbers through the scenarios: `summoner/maw_two_summoners.yml` (the stacking
rule: the same Beast 100 HP beside a Knight, 70 beside a second Summoner), `maw_school_enchant`, `command_path` and
`spells_maw_solo` (bounds moved with the numbers), and the unit tests in `SummonerPetTests.cpp`.

## Tables (before = phase 7 with the old unit → after = v2)

MAW solo: real groups, five seeds, the median over them; party: the medians of the five seeds. "Before" is phase 7's
`results_after1/` (old power unit), "after" `results_v2b/`; the class spread, the Dragon and the Seraph are v2's (the
first table shows what the unit fix alone did to them). The Beast + Fiend party is new in v2.

#### The unit fix alone: the class spread under the old unit and the new (phase 7 builds and pets)

| Difficulty | Stage | Groups beaten %: median (range) | Seconds per monster: median (range) |
| --- | --- | --- | --- |
| Normal | 10 | 94 (73–100) → 94 (73–100) | 1.83 (0.29–4.58) → 1.84 (0.29–4.58) |
| Normal | 50 | 100 (94–100) → 100 (94–100) | 1.54 (0.26–6.57) → 1.54 (0.26–6.57) |
| Normal | 200 | 100 (100–100) → 100 (100–100) | 0.72 (0.12–2.52) → 0.74 (0.12–4.20) |
| Normal | end | 100 (100–100) → 100 (100–100) | 0.81 (0.05–2.42) → 0.89 (0.05–3.96) |
| MAW | 10 | 86 (36–100) → 86 (36–100) | 2.00 (0.38–7.82) → 2.00 (0.38–7.82) |
| MAW | 50 | 98 (87–100) → 98 (87–100) | 1.65 (0.33–7.62) → 1.65 (0.33–7.62) |
| MAW | 200 | 97 (91–100) → 97 (88–100) | 0.94 (0.13–5.09) → 0.96 (0.15–6.26) |
| MAW | end | 100 (100–100) → 100 (97–100) | 1.00 (0.07–3.42) → 1.09 (0.07–4.74) |
| Hard | 10 | 83 (20–98) → 81 (20–98) | 2.23 (0.40–6.40) → 2.23 (0.40–6.40) |
| Hard | 50 | 97 (84–100) → 97 (84–100) | 1.76 (0.39–11.2) → 1.79 (0.39–11.2) |
| Hard | 200 | 100 (95–100) → 100 (92–100) | 0.96 (0.20–4.31) → 0.98 (0.21–6.81) |
| Hard | end | 100 (96–100) → 100 (93–100) | 1.12 (0.13–4.14) → 1.12 (0.15–7.00) |
| Hell | 10 | 84 (33–98) → 82 (33–98) | 2.38 (0.47–8.66) → 2.41 (0.47–8.66) |
| Hell | 50 | 96 (74–100) → 96 (74–100) | 2.04 (0.41–11.4) → 2.10 (0.41–11.4) |
| Hell | 200 | 100 (95–100) → 100 (93–100) | 1.06 (0.22–5.37) → 1.12 (0.22–8.48) |
| Hell | end | 100 (89–100) → 99 (89–100) | 1.50 (0.12–5.64) → 1.59 (0.16–8.68) |
| Nightmare | 10 | 52 (13–98) → 50 (13–98) | 3.28 (0.59–15.3) → 3.28 (0.59–15.3) |
| Nightmare | 50 | 90 (63–100) → 89 (63–100) | 2.32 (0.51–11.1) → 2.42 (0.51–11.1) |
| Nightmare | 200 | 90 (66–100) → 90 (61–100) | 1.54 (0.36–7.16) → 1.65 (0.33–11.1) |
| Nightmare | 500 | 96 (90–100) → 98 (86–100) | 1.60 (0.16–9.99) → 1.88 (0.19–18.0) |
| Nightmare | end | 96 (90–100) → 98 (86–100) | 1.60 (0.16–9.99) → 1.88 (0.19–18.0) |
| Doom | 10 | 20 (3–91) → 20 (3–91) | 4.34 (0.88–25.4) → 4.34 (0.88–25.4) |
| Doom | 50 | 74 (46–100) → 72 (45–100) | 3.19 (0.67–14.4) → 3.31 (0.67–14.4) |
| Doom | 200 | 97 (69–100) → 97 (65–100) | 1.38 (0.23–9.71) → 1.48 (0.25–13.0) |
| Doom | end | 90 (43–100) → 90 (34–100) | 2.02 (0.20–19.5) → 2.04 (0.21–24.4) |
| Insanity | 10 | 16 (2–78) → 16 (2–78) | 5.03 (0.95–29.1) → 5.03 (0.95–29.1) |
| Insanity | 50 | 78 (60–100) → 78 (60–100) | 2.58 (0.40–9.64) → 2.59 (0.40–9.64) |
| Insanity | 200 | 96 (69–100) → 96 (67–100) | 1.21 (0.19–6.33) → 1.33 (0.20–8.84) |
| Insanity | end | 88 (29–100) → 88 (28–100) | 1.87 (0.21–20.2) → 2.16 (0.20–29.5) |
| Madness | 10 | 12 (3–47) → 12 (3–47) | 4.87 (1.30–86.5) → 4.87 (1.30–86.5) |
| Madness | 50 | 40 (19–98) → 38 (19–98) | 3.55 (0.71–11.5) → 3.55 (0.71–11.5) |
| Madness | 200 | 49 (10–100) → 47 (10–100) | 2.46 (0.32–81.8) → 2.72 (0.34–81.8) |
| Madness | 500 | 34 (0–91) → 33 (0–93) | 4.32 (0.76–82.3) → 4.41 (0.59–158.0) |
| Madness | end | 4 (0–35) → 4 (0–31) | 4.46 (0.00–33.6) → 4.23 (0.00–22.3) |

#### Monsters beaten in whole groups (%), no potions

| Difficulty | Stage | Classes: median (range) | Dragon | Seraph | Beast | Fiend | Mixed | Beast, no Command |
| --- | --- | --- | ---: | ---: | --- | --- | --- | --- |
| Normal | 10 | 94 (73–100) | 100 | 98 | 98 → 94 | 96 → 90 | 98 → 94 | 98 → 94 |
| Normal | 50 | 100 (94–100) | 100 | 100 | 100 → 100 | 100 → 100 | 100 → 100 | 100 → 100 |
| Normal | 200 | 100 (100–100) | 100 | 100 | 100 → 100 | 100 → 100 | 100 → 100 | 100 → 100 |
| Normal | end | 100 (100–100) | 100 | 100 | 100 → 100 | 100 → 100 | 100 → 100 | 100 → 100 |
| MAW | 10 | 86 (36–100) | 100 | 98 | 98 → 86 | 90 → 67 | 98 → 86 | 98 → 85 |
| MAW | 50 | 98 (87–100) | 100 | 100 | 100 → 100 | 100 → 100 | 100 → 100 | 100 → 100 |
| MAW | 200 | 97 (88–100) | 100 | 100 | 100 → 97 | 100 → 97 | 100 → 97 | 97 → 97 |
| MAW | end | 100 (97–100) | 100 | 100 | 100 → 100 | 100 → 100 | 100 → 100 | 100 → 100 |
| Hard | 10 | 81 (20–98) | 98 | 98 | 98 → 82 | 89 → 61 | 98 → 82 | 98 → 79 |
| Hard | 50 | 97 (84–100) | 100 | 100 | 100 → 100 | 100 → 99 | 100 → 100 | 100 → 100 |
| Hard | 200 | 100 (92–100) | 100 | 100 | 100 → 100 | 100 → 100 | 100 → 100 | 100 → 100 |
| Hard | end | 100 (93–100) | 100 | 100 | 100 → 98 | 100 → 100 | 100 → 100 | 100 → 98 |
| Hell | 10 | 82 (33–98) | 98 | 98 | 98 → 80 | 83 → 56 | 98 → 80 | 98 → 75 |
| Hell | 50 | 96 (74–100) | 100 | 100 | 100 → 100 | 100 → 98 | 100 → 99 | 100 → 99 |
| Hell | 200 | 100 (93–100) | 100 | 100 | 100 → 100 | 100 → 100 | 100 → 100 | 100 → 100 |
| Hell | end | 99 (89–100) | 100 | 100 | 97 → 97 | 100 → 97 | 100 → 97 | 97 → 97 |
| Nightmare | 10 | 50 (13–98) | 98 | 91 | 92 → 40 | 62 → 22 | 92 → 40 | 91 → 36 |
| Nightmare | 50 | 89 (63–100) | 100 | 100 | 100 → 100 | 99 → 94 | 100 → 99 | 100 → 98 |
| Nightmare | 200 | 90 (61–100) | 100 | 94 | 93 → 89 | 94 → 89 | 94 → 89 | 91 → 84 |
| Nightmare | 500 | 98 (86–100) | 100 | 100 | 96 → 95 | 96 → 96 | 96 → 96 | 96 → 95 |
| Nightmare | end | 98 (86–100) | 100 | 100 | 96 → 95 | 96 → 96 | 96 → 96 | 96 → 95 |
| Doom | 10 | 20 (3–91) | 91 | 85 | 59 → 7 | 59 → 7 | 59 → 7 | 57 → 7 |
| Doom | 50 | 72 (45–100) | 100 | 98 | 98 → 96 | 88 → 85 | 94 → 89 | 94 → 91 |
| Doom | 200 | 97 (65–100) | 100 | 100 | 100 → 99 | 100 → 95 | 100 → 99 | 99 → 99 |
| Doom | end | 90 (34–100) | 100 | 98 | 72 → 67 | 82 → 70 | 82 → 70 | 63 → 63 |
| Insanity | 10 | 16 (2–78) | 78 | 74 | 43 → 7 | 43 → 7 | 43 → 7 | 39 → 6 |
| Insanity | 50 | 78 (60–100) | 100 | 100 | 81 → 75 | 80 → 70 | 81 → 75 | 80 → 72 |
| Insanity | 200 | 96 (67–100) | 100 | 100 | 97 → 97 | 97 → 95 | 97 → 97 | 97 → 96 |
| Insanity | end | 88 (28–100) | 100 | 99 | 64 → 64 | 77 → 67 | 76 → 63 | 60 → 63 |
| Madness | 10 | 12 (3–47) | 47 | 42 | 18 → 5 | 18 → 5 | 18 → 5 | 16 → 6 |
| Madness | 50 | 38 (19–98) | 98 | 86 | 28 → 25 | 31 → 23 | 28 → 25 | 25 → 22 |
| Madness | 200 | 47 (10–100) | 100 | 100 | 90 → 83 | 72 → 47 | 78 → 68 | 73 → 66 |
| Madness | 500 | 33 (0–93) | 93 | 37 | 29 → 27 | 37 → 15 | 35 → 17 | 25 → 22 |
| Madness | end | 4 (0–31) | 31 | 3 | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |

#### Seconds of fighting per monster (lower is faster)

| Difficulty | Stage | Classes: median (range) | Dragon | Seraph | Beast | Fiend | Mixed | Beast, no Command |
| --- | --- | --- | ---: | ---: | --- | --- | --- | --- |
| Normal | 10 | 1.84 (0.29–4.58) | 0.29 | 1.45 | 0.81 → 1.64 | 0.53 → 1.12 | 0.81 → 1.64 | 2.27 → 1.75 |
| Normal | 50 | 1.54 (0.26–6.57) | 0.26 | 1.43 | 0.42 → 0.53 | 0.21 → 0.42 | 0.25 → 0.42 | 0.57 → 0.79 |
| Normal | 200 | 0.74 (0.12–4.20) | 0.12 | 0.63 | 0.50 → 0.74 | 0.17 → 0.39 | 0.25 → 0.48 | 0.58 → 0.84 |
| Normal | end | 0.89 (0.05–3.96) | 0.05 | 0.82 | 0.84 → 1.07 | 0.29 → 0.60 | 0.41 → 0.71 | 0.91 → 1.25 |
| MAW | 10 | 2.00 (0.38–7.82) | 0.38 | 1.93 | 1.10 → 2.40 | 0.59 → 1.48 | 1.10 → 2.40 | 1.16 → 2.46 |
| MAW | 50 | 1.65 (0.33–7.62) | 0.33 | 1.89 | 0.51 → 0.66 | 0.28 → 0.51 | 0.32 → 0.52 | 0.74 → 1.03 |
| MAW | 200 | 0.96 (0.15–6.26) | 0.15 | 0.98 | 0.70 → 1.01 | 0.24 → 0.55 | 0.34 → 0.67 | 0.81 → 1.27 |
| MAW | end | 1.09 (0.07–4.74) | 0.07 | 1.26 | 0.95 → 1.34 | 0.31 → 0.70 | 0.46 → 0.87 | 1.06 → 1.55 |
| Hard | 10 | 2.23 (0.40–6.40) | 0.40 | 3.19 | 1.40 → 4.81 | 0.68 → 1.66 | 1.40 → 4.81 | 1.44 → 3.24 |
| Hard | 50 | 1.79 (0.39–11.2) | 0.39 | 1.93 | 0.61 → 0.79 | 0.33 → 0.62 | 0.39 → 0.63 | 0.90 → 1.28 |
| Hard | 200 | 0.98 (0.21–6.81) | 0.21 | 1.03 | 0.72 → 0.99 | 0.26 → 0.57 | 0.37 → 0.68 | 0.82 → 1.29 |
| Hard | end | 1.12 (0.15–7.00) | 0.15 | 1.25 | 1.15 → 1.64 | 0.45 → 0.91 | 0.59 → 1.09 | 1.36 → 2.01 |
| Hell | 10 | 2.41 (0.47–8.66) | 0.47 | 3.22 | 1.47 → 6.20 | 0.72 → 1.79 | 1.47 → 6.20 | 1.57 → 4.17 |
| Hell | 50 | 2.10 (0.41–11.4) | 0.41 | 2.52 | 0.69 → 0.91 | 0.38 → 0.70 | 0.42 → 0.71 | 1.09 → 1.51 |
| Hell | 200 | 1.12 (0.22–8.48) | 0.22 | 1.27 | 0.79 → 1.14 | 0.28 → 0.63 | 0.40 → 0.75 | 0.93 → 1.40 |
| Hell | end | 1.59 (0.16–8.68) | 0.16 | 1.74 | 1.32 → 1.84 | 0.50 → 1.05 | 0.64 → 1.21 | 1.55 → 2.24 |
| Nightmare | 10 | 3.28 (0.59–15.3) | 0.59 | 3.65 | 1.99 → 10.5 | 0.84 → 2.37 | 1.99 → 10.5 | 4.90 → 10.0 |
| Nightmare | 50 | 2.42 (0.51–11.1) | 0.51 | 2.77 | 0.74 → 0.97 | 0.43 → 0.76 | 0.48 → 0.79 | 1.21 → 1.74 |
| Nightmare | 200 | 1.65 (0.33–11.1) | 0.33 | 1.66 | 1.08 → 1.58 | 0.44 → 0.90 | 0.56 → 1.12 | 1.44 → 2.28 |
| Nightmare | 500 | 1.88 (0.19–18.0) | 0.19 | 1.68 | 1.74 → 2.40 | 0.65 → 1.32 | 0.86 → 1.64 | 2.12 → 3.08 |
| Nightmare | end | 1.88 (0.19–18.0) | 0.19 | 1.68 | 1.74 → 2.40 | 0.65 → 1.32 | 0.86 → 1.64 | 2.12 → 3.08 |
| Doom | 10 | 4.34 (0.88–25.4) | 0.88 | 4.05 | 17.2 → 32.5 | 17.2 → 32.4 | 17.2 → 32.5 | 18.9 → 13.3 |
| Doom | 50 | 3.31 (0.67–14.4) | 0.67 | 3.95 | 1.00 → 1.28 | 0.56 → 1.04 | 0.63 → 1.09 | 1.84 → 2.59 |
| Doom | 200 | 1.48 (0.25–13.0) | 0.25 | 1.40 | 0.79 → 1.11 | 0.32 → 0.65 | 0.42 → 0.76 | 1.04 → 1.58 |
| Doom | end | 2.04 (0.21–24.4) | 0.21 | 2.05 | 2.12 → 2.58 | 0.75 → 1.63 | 1.12 → 2.16 | 2.88 → 3.97 |
| Insanity | 10 | 5.03 (0.95–29.1) | 0.95 | 4.93 | 19.6 → 21.3 | 19.6 → 21.2 | 19.6 → 21.3 | 18.4 → 22.2 |
| Insanity | 50 | 2.59 (0.40–9.64) | 0.40 | 2.71 | 2.21 → 3.73 | 1.22 → 2.11 | 2.21 → 3.73 | 2.63 → 4.79 |
| Insanity | 200 | 1.33 (0.20–8.84) | 0.20 | 1.36 | 0.67 → 0.95 | 0.28 → 0.55 | 0.37 → 0.64 | 0.87 → 1.32 |
| Insanity | end | 2.16 (0.20–29.5) | 0.20 | 2.40 | 2.05 → 2.69 | 0.81 → 1.66 | 1.17 → 2.15 | 3.02 → 4.11 |
| Madness | 10 | 4.87 (1.30–86.5) | 1.30 | 11.2 | 32.7 → 27.3 | 32.7 → 27.3 | 32.7 → 27.3 | 43.4 → 15.5 |
| Madness | 50 | 3.55 (0.71–11.5) | 0.71 | 3.52 | 5.32 → 5.72 | 1.92 → 2.90 | 5.32 → 5.72 | 6.06 → 6.60 |
| Madness | 200 | 2.72 (0.34–81.8) | 0.34 | 3.16 | 1.09 → 1.69 | 0.59 → 1.27 | 0.67 → 1.38 | 1.81 → 3.05 |
| Madness | 500 | 4.41 (0.59–158.0) | 0.59 | 5.39 | 4.68 → 6.74 | 1.34 → 2.61 | 2.01 → 4.16 | 7.07 → 11.1 |
| Madness | end | 4.46 (0.00–25.7) | 1.55 | 9.87 | 9.20 → 13.0 | 3.10 → 0.00 | 0.00 → 0.00 | 0.00 → 0.00 |

#### Party: clear time / members' damage taken against the reference party (before → after)

| Difficulty | Stage | Reference s/monster (before → after) | Sorcerer → Beast | Sorcerer → Fiend | Sorcerer → Beast + Fiend | Cleric → Beast | Two | Three |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Normal | 10 | 0.43 → 0.55 | 0.61/0.15 → 0.87/0.19 | 0.44/0.51 → 0.72/0.79 | 0.87/0.19 | 0.52/0.11 → 0.80/0.19 | 0.35/0.05 → 0.66/0.21 | 0.27/0.00 → 0.72/0.26 |
| Normal | 50 | 0.23 → 0.38 | 1.46/0.00 → 1.26/0.00 | 0.86/0.95 → 1.10/1.31 | 1.26/0.00 | 0.73/0.00 → 0.78/0.00 | 0.70/0.00 → 0.99/0.00 | 0.77/0.00 → 1.11/0.00 |
| Normal | 200 | 0.31 → 0.44 | 1.24/0.00 → 1.21/0.00 | 0.74/0.91 → 0.98/1.18 | 1.06/0.04 | 0.90/0.00 → 0.91/0.00 | 0.70/0.00 → 1.02/0.00 | 0.59/0.00 → 1.10/0.00 |
| Normal | end | 0.47 → 0.64 | 1.40/0.00 → 1.32/0.00 | 0.94/1.16 → 1.12/1.34 | 1.19/0.13 | 0.97/0.00 → 0.96/0.00 | 0.90/0.00 → 1.16/0.02 | 0.91/0.00 → 1.30/0.03 |
| MAW | 10 | 0.55 → 0.71 | 0.76/0.36 → 0.95/0.03 | 0.53/0.54 → 0.88/0.95 | 0.95/0.03 | 3.44/23.64 → 0.87/0.02 | 0.46/0.13 → 0.79/0.04 | 0.39/0.07 → 0.86/0.00 |
| MAW | 50 | 0.34 → 0.48 | 1.24/0.02 → 1.24/0.07 | 0.80/0.94 → 1.07/1.25 | 1.24/0.07 | 0.74/0.00 → 0.82/0.02 | 0.65/0.00 → 0.96/0.06 | 0.66/0.00 → 1.07/0.02 |
| MAW | 200 | 0.50 → 0.73 | 1.29/0.19 → 1.13/0.31 | 0.85/0.99 → 0.92/1.08 | 0.99/0.55 | 0.95/0.07 → 0.93/0.18 | 0.76/0.04 → 0.98/0.33 | 0.66/0.00 → 1.07/0.39 |
| MAW | end | 0.67 → 0.95 | 1.37/0.10 → 1.25/0.13 | 0.92/1.17 → 1.04/1.34 | 1.13/0.34 | 0.98/0.02 → 0.91/0.05 | 0.88/0.00 → 1.10/0.14 | 0.79/0.00 → 1.16/0.18 |
| Hard | 10 | 0.64 → 0.82 | 0.79/0.00 → 0.96/0.07 | 0.52/0.53 → 0.89/0.92 | 0.96/0.07 | 0.74/0.00 → 0.92/0.05 | 0.47/0.00 → 0.82/0.08 | 0.41/0.00 → 0.92/0.03 |
| Hard | 50 | 0.44 → 0.64 | 1.19/0.02 → 1.19/0.09 | 0.80/0.92 → 1.03/1.24 | 1.19/0.09 | 0.78/0.00 → 0.83/0.01 | 0.68/0.00 → 0.96/0.11 | 0.67/0.00 → 1.01/0.01 |
| Hard | 200 | 0.56 → 0.79 | 1.14/0.11 → 1.07/0.13 | 0.77/0.91 → 0.87/1.06 | 0.94/0.30 | 0.88/0.08 → 0.85/0.11 | 0.70/0.04 → 0.93/0.13 | 0.63/0.00 → 0.98/0.14 |
| Hard | end | 0.84 → 1.19 | 1.46/0.20 → 1.31/0.22 | 0.97/1.21 → 1.07/1.39 | 1.16/0.61 | 0.95/0.12 → 0.92/0.13 | 0.90/0.14 → 1.04/0.24 | 0.84/0.12 → 1.14/0.25 |
| Hell | 10 | 0.76 → 0.94 | 0.84/0.00 → 0.97/0.14 | 0.55/0.61 → 0.86/0.98 | 0.97/0.14 | 0.76/0.00 → 0.87/0.15 | 0.43/0.00 → 0.82/0.18 | 0.44/0.00 → 0.92/0.07 |
| Hell | 50 | 0.55 → 0.77 | 1.20/0.06 → 1.20/0.19 | 0.79/0.86 → 1.04/1.17 | 1.20/0.19 | 0.75/0.01 → 0.82/0.05 | 0.66/0.02 → 0.98/0.18 | 0.67/0.00 → 1.07/0.02 |
| Hell | 200 | 0.65 → 0.90 | 1.16/0.15 → 1.12/0.01 | 0.76/0.99 → 0.90/1.24 | 0.97/0.35 | 0.92/0.13 → 0.88/0.01 | 0.69/0.02 → 0.91/0.17 | 0.63/0.00 → 0.98/0.13 |
| Hell | end | 0.99 → 1.37 | 1.52/0.37 → 1.38/0.31 | 0.98/1.23 → 1.11/1.42 | 1.20/0.75 | 1.02/0.16 → 1.00/0.18 | 0.94/0.08 → 1.13/0.38 | 0.89/0.01 → 1.24/0.40 |
| Nightmare | 10 | 1.08 → 1.37 | 0.82/0.10 → 0.97/0.37 | 0.55/0.60 → 0.87/0.91 | 0.97/0.37 | 0.73/0.08 → 0.89/0.34 | 0.44/0.01 → 0.83/0.40 | 0.44/0.00 → 0.92/0.20 |
| Nightmare | 50 | 0.67 → 0.95 | 1.16/0.16 → 1.16/0.33 | 0.76/0.89 → 0.99/1.14 | 1.16/0.33 | 0.75/0.02 → 0.83/0.17 | 0.64/0.01 → 0.92/0.35 | 0.62/0.00 → 0.96/0.13 |
| Nightmare | 200 | 1.04 → 1.37 | 1.16/0.60 → 1.10/0.73 | 0.78/1.02 → 0.96/1.40 | 1.07/1.02 | 0.93/0.37 → 0.99/0.53 | 0.71/0.32 → 0.97/0.86 | 0.66/0.26 → 1.03/0.48 |
| Nightmare | 500 | 1.63 → 2.19 | 1.31/0.57 → 1.24/0.38 | 0.86/1.18 → 1.01/1.30 | 1.10/0.85 | 0.92/0.22 → 0.92/0.20 | 0.81/0.19 → 1.05/0.44 | 0.74/0.13 → 1.12/0.38 |
| Nightmare | end | 1.63 → 2.19 | 1.31/0.57 → 1.24/0.38 | 0.86/1.18 → 1.01/1.30 | 1.10/0.85 | 0.92/0.22 → 0.92/0.20 | 0.81/0.19 → 1.05/0.44 | 0.74/0.13 → 1.12/0.38 |
| Doom | 10 | 2.74 → 3.00 | 0.51/0.09 → 1.00/1.03 | 0.51/0.09 → 1.00/1.03 | 1.00/1.03 | 0.45/0.08 → 1.12/1.09 | 0.44/0.03 → 1.01/0.92 | 0.46/0.01 → 1.13/1.03 |
| Doom | 50 | 1.21 → 1.65 | 1.18/0.52 → 1.13/0.77 | 0.86/1.08 → 0.97/1.23 | 1.13/0.77 | 0.77/0.20 → 0.87/0.51 | 0.69/0.21 → 0.87/0.70 | 0.58/0.05 → 0.86/0.45 |
| Doom | 200 | 1.01 → 1.36 | 1.16/0.38 → 1.13/0.29 | 0.71/0.84 → 0.88/1.00 | 0.98/0.56 | 0.87/0.21 → 0.93/0.26 | 0.62/0.15 → 0.88/0.36 | 0.53/0.06 → 0.88/0.20 |
| Doom | end | 2.01 → 2.77 | 1.28/0.88 → 1.14/0.79 | 0.86/1.17 → 0.91/1.08 | 0.98/0.92 | 0.95/0.62 → 0.90/0.57 | 0.77/0.64 → 0.92/0.77 | 0.77/0.48 → 1.06/0.71 |
| Insanity | 10 | 4.62 → 6.65 | 1.29/1.22 → 0.99/0.99 | 1.29/1.22 → 0.99/0.99 | 0.99/0.99 | 0.98/0.96 → 1.60/1.54 | 0.34/0.03 → 1.43/1.33 | 0.34/0.01 → 1.47/1.61 |
| Insanity | 50 | 0.86 → 1.18 | 1.58/0.87 → 1.34/0.93 | 1.26/1.35 → 1.24/1.37 | 1.34/0.93 | 0.92/0.32 → 0.96/0.55 | 1.17/0.68 → 1.19/0.95 | 1.16/0.36 → 1.18/0.72 |
| Insanity | 200 | 0.89 → 1.31 | 1.26/0.44 → 1.15/0.35 | 0.77/0.91 → 0.91/1.04 | 1.03/0.60 | 0.88/0.19 → 0.85/0.19 | 0.69/0.18 → 0.91/0.35 | 0.62/0.10 → 0.97/0.27 |
| Insanity | end | 1.91 → 2.38 | 1.16/0.86 → 1.19/0.84 | 0.84/1.17 → 0.96/1.14 | 1.04/1.02 | 0.95/0.56 → 0.99/0.54 | 0.75/0.52 → 0.98/0.68 | 0.74/0.42 → 0.99/0.69 |
| Madness | 10 | 22.26 → 25.71 | 0.80/0.72 → 0.90/0.85 | 0.80/0.72 → 0.90/0.85 | 0.90/0.85 | 0.48/0.48 → 0.97/0.91 | 0.88/0.82 → 1.15/1.54 | 0.48/0.51 → 0.87/0.84 |
| Madness | 50 | 2.03 → 2.25 | 0.92/0.63 → 1.01/0.83 | 0.72/0.83 → 0.93/0.95 | 1.01/0.83 | 0.87/0.55 → 0.95/0.69 | 0.67/0.49 → 0.87/0.77 | 0.74/0.26 → 0.95/0.70 |
| Madness | 200 | 1.65 → 2.12 | 1.23/0.67 → 1.21/0.80 | 1.01/1.13 → 1.15/1.36 | 1.21/0.80 | 0.89/0.46 → 0.96/0.52 | 0.91/0.58 → 1.06/0.91 | 1.04/0.24 → 1.39/0.66 |
| Madness | 500 | 4.48 → 5.41 | 0.97/0.73 → 1.14/0.96 | 0.66/0.88 → 0.86/0.93 | 0.99/1.00 | 0.70/0.43 → 0.77/0.44 | 0.58/0.47 → 0.82/0.57 | 0.55/0.31 → 0.79/0.50 |
| Madness | end | 4.97 → 0.00 | 0.99/0.80 → - | 0.72/0.81 → - | - | 1.16/0.89 → - | 0.70/0.55 → - | 0.71/0.64 → - |

#### Standard at 10/30/60 (damage a second against the median monster of the level; the Summoner rows phase 7 → v2)

| Level | Class | HP | AC | Effective HP | Melee /s | Bow /s | Spell /s (best) | Pets /s | Damage /s | Effective HP with the Beast |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10 | Knight | 130 | 34 | 333 | 4.9 | 0.0 | 0.0 (-) | 0.0 | 4.9 | 333 |
| 10 | Sorcerer | 46 | 16 | 85 | 2.3 | 0.0 | 12.6 (Fireball) | 0.0 | 12.6 | 85 |
| 10 | Archer | 69 | 13 | 119 | 2.6 | 2.7 | 4.4 (Fire Bolt) | 0.0 | 4.4 | 119 |
| 10 | Cleric | 56 | 22 | 116 | 3.9 | 0.0 | 10.2 (Harm) | 0.0 | 10.2 | 116 |
| 10 | Summoner | 46 | 16 | 85 | 2.3 | 0.0 | 8.4 (Fireball) | 4.1 | 12.5 | 85 |
| 30 | Cavalier | 413 | 67 | 870 | 14.1 | 0.0 | 0.0 (-) | 0.0 | 14.1 | 870 |
| 30 | Wizard | 128 | 26 | 189 | 3.8 | 0.0 | 24.0 (Lightning Bolt) | 0.0 | 24.0 | 189 |
| 30 | WarriorMage | 174 | 22 | 246 | 8.2 | 7.7 | 21.6 (Lightning Bolt) | 0.0 | 21.6 | 246 |
| 30 | Priest | 138 | 51 | 257 | 7.8 | 0.0 | 33.0 (Spirit Lash) | 0.0 | 33.0 | 257 |
| 30 | Conjurer | 128 | 26 | 189 | 3.8 | 0.0 | 16.8 (Fireball) | 13.0 | 29.8 | 189 |
| 60 | Champion | 819 | 135 | 1736 | 41.9 | 0.0 | 0.0 (-) | 0.0 | 41.9 | 1736 |
| 60 | ArchMage | 224 | 50 | 323 | 4.4 | 0.0 | 95.3 (Incinerate) | 0.0 | 95.3 | 323 |
| 60 | MasterArcher | 438 | 43 | 606 | 11.6 | 15.7 | 42.0 (Lightning Bolt) | 0.0 | 42.0 | 606 |
| 60 | PriestLight | 234 | 85 | 402 | 13.2 | 0.0 | 49.2 (Spirit Lash) | 0.0 | 49.2 | 402 |
| 60 | Archsummoner | 224 | 50 | 323 | 4.4 | 0.0 | 32.7 (Fireball) | 38.7 → 25.4 | 71.3 → 58.0 | 1576 → 1682 |

## Open points

- A monster's missile (arrows, bolts, its spells) meets no resistance on any actor (`applyMonsterAttackToMapActor`
  with the party-sized damage), so the mastery bonus works against blows only. `summonerfight.py` gives the bonus to
  blows only, as the game does, but resists missiles by the pet row's own resistances, which the game does not (a
  slight overestimate of the pets against casters). Resisting missiles on actors is a combat rule for all actors.
- Co-op: the inspect panel's bonus comes from the runtime actor state; a client's panel shows it only if that state
  carries it (`petResistanceBonus`), not checked on a guest.
- A ring or amulet "of Summoning" (Standard special 75, MAW 81/82) is not modelled: the simulation's builds carry no
  school rings. Under MAW it adds item power / 4 + 5, at most the trained skill.
- Level 10 is a tension between the party (level 4-5 at stage 10, the pets still the quick side) and the solo hero on
  Doom to Madness (level 10-12, now at the bottom of the range); a party-size term on the pets would separate them.
- The anchor's shape: `level_scale` corrects MAW's Vitality and Power growth for pets; if the balance model changes,
  rerun this calibration.
- The model fights stand and trade: no walk-in, line of sight or fleeing (the validation's slower kill times are
  walk-in and goblins fleeing). Bulwark and Sacrifice Ally are not cast in the model.
- Standard: an Expert or Master Beast alone against three monsters of its level dies in seconds; fine in a party, a
  point to watch for a Standard solo Summoner. Standard's level scale also shrinks Ward and Mend past level 30.

## Levels 1-9 (2026-12-12)

The MAW `level_scale` taper below level 10 (pets.yml, `[[1, 0.5], [5, 0.38], [10, 0.3], ...]` in place of a flat 0.3)
checked against the v2 party calibration at stage 10, where the party is level 4-5 (Expert; Novice on Doom, Insanity
and Madness, so their Fiend and Beast + Fiend parties are a Beast party). Ruling to meet: the Fiend party no faster than
about 0.82 of the reference, the Beast party no faster than about 0.88, no variant markedly faster and safer.

Method: `summonerfight.py` with `TUNE` on v2b's stage-10 harness rows (no harness run). With the old points it
reproduces `results_v2b/` record for record (280 of 280) once Ward and Mend are rounded as `anchoredAmount` rounds them
(the shared script leaves them fractional under `TUNE`; the run used a copy with that one change). The solo Summoners
at stage 10 are level 10-12: the factor there is unchanged and every pet, Ward and Mend number equals the harness's,
so the solo results do not move. Work: `output/maw_solo_sim_summoner/results_early_levels/` (`stage10_inputs/`,
`tune/<candidate>.json`, a folder of `real_*` results per candidate, the scripts in `scripts/`: `prep.py`,
`run_fights.sh` with `summonerfight_r.py`, `table.py`, `common.py`).

At level 4-5 a pet's blow is 2-7, so the factor moves the numbers in whole steps: every level-5 point from 0.33 to 0.36
gives the Expert Beast 5 a blow instead of 4 (+25 %) and the Fiend 6 instead of 5 (+20 %); 0.38 gives the Fiend 7.
0.32 keeps the Beast at 4 and gives the Fiend 6.

Clear time / members' damage taken against the reference party, medians of five seeds: v2b → the current points
(0.5 at 1, 0.38 at 5) → the proposal (0.416 at 1, 0.32 at 5).

| Difficulty | Reference s/monster (beaten) | Sorcerer → Beast | Sorcerer → Fiend | Cleric → Beast | Two | Three |
| --- | --- | --- | --- | --- | --- | --- |
| Normal | 0.55 (98 %) | 0.87/0.19 → 0.78/0.16 → 0.87/0.18 | 0.72/0.79 → 0.69/0.74 → 0.71/0.78 | 0.80/0.19 → 0.72/0.15 → 0.79/0.19 | 0.66/0.21 → 0.62/0.17 → 0.66/0.21 | 0.72/0.26 → 0.67/0.22 → 0.70/0.26 |
| MAW | 0.71 (98 %) | 0.95/0.03 → 0.99/0.01 → 0.95/0.02 | 0.88/0.95 → 0.84/0.92 → 0.85/0.93 | 0.87/0.02 → 0.85/0.00 → 0.87/0.01 | 0.79/0.04 → 0.73/0.01 → 0.79/0.06 | 0.86/0.00 → 0.72/0.00 → 0.82/0.00 |
| Hard | 0.82 (98 %) | 0.96/0.07 → 0.94/0.04 → 0.96/0.07 | 0.89/0.92 → 0.84/0.88 → 0.85/0.90 | 0.92/0.05 → 0.87/0.03 → 0.91/0.05 | 0.82/0.08 → 0.78/0.03 → 0.82/0.07 | 0.92/0.03 → 0.81/0.00 → 0.88/0.02 |
| Hell | 0.94 (98 %) | 0.97/0.14 → 0.93/0.08 → 0.96/0.13 | 0.86/0.98 → 0.82/0.93 → 0.84/0.95 | 0.87/0.15 → 0.85/0.07 → 0.86/0.12 | 0.82/0.18 → 0.78/0.10 → 0.81/0.15 | 0.92/0.07 → 0.88/0.01 → 0.92/0.04 |
| Nightmare | 1.37 (91 %) | 0.97/0.37 → 0.93/0.25 → 0.94/0.31 | 0.87/0.91 → 0.82/0.86 → 0.85/0.89 | 0.89/0.34 → 0.91/0.27 → 0.88/0.30 | 0.83/0.40 → 0.78/0.27 → 0.82/0.34 | 0.92/0.20 → 0.87/0.14 → 0.88/0.17 |
| Doom | 3.00 (76 %) | 1.00/1.03 → 1.14/1.07 → 1.13/1.07 | (Novice: as the Beast) | 1.12/1.09 → 0.65/0.21 → 0.64/0.21 | 1.01/0.92 → 1.52/1.71 → 1.49/1.71 | 1.13/1.03 → 1.70/2.05 → 1.23/1.16 |
| Insanity | 6.65 (64 %) | 0.99/0.99 → 0.75/0.64 → 0.75/0.67 | (Novice: as the Beast) | 1.60/1.54 → 1.17/1.27 → 1.60/1.59 | 1.43/1.33 → 0.98/0.87 → 1.44/1.46 | 1.47/1.61 → 0.86/0.69 → 1.67/2.02 |
| Madness | 25.71 (42 %) | 0.90/0.85 → 1.14/1.04 → 0.81/0.76 | (Novice: as the Beast) | 0.97/0.91 → 1.11/1.07 → 1.04/0.99 | 1.15/1.54 → 1.62/1.84 → 1.19/1.74 | 0.87/0.84 → 0.78/0.65 → 1.05/1.02 |

Doom, Insanity and Madness at stage 10: the reference beats 42-76 % of the monsters at 3-26 s each, and these medians
jump by 0.2-0.5 between candidates one HP point apart, in no order. Counted on the groups both parties beat (same
groups, per seed, then the median), the Novice Beast in the Sorcerer's place is: Doom 1.01/0.88 → 1.01/0.85 → 1.02/0.85,
Insanity 0.71/0.67 → 0.53/0.43 → 0.71/0.62, Madness 0.99/1.10 → 0.89/0.81 → 0.89/0.81.

Verdict:

- **The current points fail.** The Beast party at Normal 0.78 (v2b 0.87); the Fiend at Hell and Nightmare 0.82, on the
  line; three Summoners at MAW and Hard 0.72-0.81 with no damage taken (v2b 0.86-0.92); on Insanity the Novice Beast
  0.53/0.43 on the shared groups (v2b 0.71/0.67).
- **0.33-0.36 at level 5** (level 1 at 1.3× it) pass MAW to Nightmare (Fiend 0.84-0.85, Beast 0.94-0.99) but give the
  same Normal Beast 0.78 and three Summoners 0.73 at MAW: these points all give the Beast 5 a blow.
- **Proposal: `[[1, 0.416], [5, 0.32], [10, 0.3], ...]`** (level 1 at 1.3× the level-5 point; factors 0.416, 0.372,
  0.348, 0.332, 0.320 at levels 1-5, 0.303 at 9, 0.3 at 10). From Normal to Nightmare every cell is at most 0.04 faster than v2b:
  the Beast 0.94-0.96 (Normal 0.87), the Fiend 0.84-0.85 (inside the ruling), three Summoners 0.82-0.92 (v2b
  0.86-0.92). On Doom to Madness the shared-group check matches v2b except Madness's Novice Beast (0.89/0.81 against
  0.99/1.10), as for every candidate. Normal's Fiend (0.71) and two Summoners (0.66) are below the ruling's lines as they
  were in v2b (0.72, 0.66). A level-1 Novice wolf gets about 21 HP and 3 a blow (0.3: 15 HP; 0.5: about 25 and 4).
- The pass at 0.32 rests on a rounding edge: at 0.33 the same Beast reaches 5 a blow. A real level-5 Summoner's other
  numbers (Intellect, Summoning) move that edge, so the table is a guide to the size of the change, not an exact line.

Applied (2026-12-12): `[[1, 0.36], [5, 0.32], [10, 0.3], ...]`. The proposal's level-1 point 0.416 made the pets' blows
fall from level 1 to 2 (MAW's anchor damage grows 4-5 % a level there against the taper's 11 %: an Expert Bear 5 to 4),
which the unit test "early levels in both rulesets" refuses; 0.36 is the strongest level-1 point without that, and lies
below the checked 0.416, so the stage-10 verdict holds. A level-1 Novice wolf: 18 HP and 3 a blow (was 15 and 2).
Ward and Mend now take the mastery's step (pets.yml mastery_step, 0.6-1.2; Master unchanged) in the game, the harness
and `summonerfight.py` `TUNE`, which now also rounds them as the game does; the stages were not rerun for it
(Novice and Expert Ward and Mend weaker, Grandmaster's 20 % stronger).

## Standard Beast and damage rolls (2026-12-14)

Standard's called Beast now starts at a damage rating of 3. Each positive Intellect bonus point adds 0.1 to that
minimum before rounding, so 25 Intellect (+5) reaches 4. Each positive Personality bonus point adds at least 1 HP.
The usual percentages take over once they give more. Fiends, Swarm, Champion and MAW keep their stat formulas.
All pets using rolled damage now average their rating. Even ratings used to lose half a point per hit.

Five fixed seeds per encounter, 40 seconds per attempt. The owner stood still, used Ward and cast Mend at or below
65% pet HP when ready and able to pay. No chasing or resummoning. A clear requires every goblin dead and the owner
conscious. Counts below are goblins killed across all five attempts.

| Standard encounter | Before | After | Full clears after |
|---|---:|---:|---:|
| Level 1, Summoning 3, wolf vs one | 1/5 | 5/5 | 5/5 |
| Same vs two | 1/10 | 6/10 | 1/5 |
| Same vs three | 0/15 | 6/15 | 1/5 |
| Level 5, Expert 6, bear vs five with Empower and support | 3/25 | 23/25 | 3/5 |
| Same plus owner firing a bow | 23/25 | 25/25 | 5/5 |

At 20 Intellect and 18 Personality the wolf went from 30 HP and rating 2 to 32 HP and rating 3. It killed a lone
goblin in a median 9 seconds. Four surviving goblins in the pairs fled beyond 1,536 units. Against three the owner
fell once. A separate test with 25 Intellect and 30 Personality gave 36 HP and rating 4, with 8/10 kills against
pairs and 10/15 against triples. Those stats were set directly to isolate the effect.

The level-5 save used Potbello, Ironfist, the Dagger Wound deliveries through Ravenshore and four horseshoes.
It had 12,000 XP and 42 SP. The bear went from 49 HP and rating 2 to 50 HP and rating 3. Against five New Sorpigal
goblins with the owner shooting, clears went from 3/5 to 5/5. Median successful clear time went from 35 to 25
seconds, median Mends from five to one and median remaining SP from 16 to 26.

In the Standard table the level-10 bear moved from 53 HP and rating 3 to 56 HP and rating 4. The level-30 and
level-60 rows matched exactly. All 6,120 MAW Summoner builds matched the previous calibration inputs, so the MAW
fight model was not rerun. Actual rolls can still change. The MAW one-hero bear with owner attacks cleared 5/5
both times, with a median of 22 seconds before and 20 after. MAW Solo with a bow stayed at 5/5 in 9 seconds.

## Beast melee accuracy (2026-12-14)

All pets fighting as Beasts, including Swarm and Champion in that role, skip the target's armour roll in Standard
and MAW. Fiends, attacks on pets, reach, damage rolls, resistance and immunity keep their previous rules.

A level-1 Summoner with Summoning 3 called a wolf and ordered it to attack a paralysed Plane Overlord (level 90,
100 AC, no physical resistance in Standard). Over 30 seconds per run, five seeds per map, the debugger counted the
melee attempts and armour rolls. We sampled target HP every second, faster than the wolf's attack interval.

| Standard map | Hits before | Hits after |
|---|---:|---:|
| New Sorpigal | 16/85 | 85/85 |
| 6d17 | 19/80 | 80/80 |

The new build made zero armour rolls for those 165 attacks. A physically immune Nightmare took zero damage from
33 attacks across the same two maps. In one MAW run per map the wolf hit 7/7 both outdoors and indoors, then died
when the hold wore off. The regression scenario is `tests/scenarios/summoner/beast_accuracy.yml`.

Replaying the quest route's five-goblin fight with the bear, Ward, Empower, Mend and owner attacks kept all five
clears in each mode. Median times went from 25 to 15 seconds in Standard, 20 to 15 in MAW and 9 to 10 in MAW Solo.
Without owner attacks the Standard bear still killed 23/25 but cleared four groups instead of three.

The Standard table's lone Beast went from 2.22 to 3.00 damage per second at level 10, 4.52 to 8.40 at 30 and
10.01 to 13.71 at 60. The MAW group model reused the same builds. Across 34 difficulty and stage combinations,
median time per beaten enemy fell 33% for solo Beast builds and 13% for mixed builds. Fiend times stayed the same.
At the final stage solo Beast builds took 52% less time across the eight difficulties. At stage 50 the Beast was
faster than the fastest comparison class on six difficulties, up from four. These are model estimates.

## Beast damage after guaranteed hits (2026-12-14)

The Beast damage share fell from 0.35 to 0.28 in both rulesets. This cuts the unrounded damage formula by 20%
for called Beasts, Beast Swarms and Beast Champions. The Standard minimum still applies to called Beasts.
The level-1 wolf kept a rating of 3 in both rulesets. Standard's single Beast at levels 10, 30 and 60 went
from 4, 7 and 16 to 4, 5 and 13.

In 40 goblin replays the Standard wolf kept 5/5 kills against singles, 6/10 against pairs and 8/15 against
triples. The trained bear with the owner shooting still cleared the five-goblin group five times in each mode.
Median times stayed at 15 seconds in Standard and 10 seconds in MAW Solo. MAW one-hero went from 15 to 21 seconds.

Recomputed 6,120 MAW Summoner builds. Only Beast damage ratings changed. Across the 34 stage and difficulty
combinations the median time per beaten enemy rose 16% for solo Beast builds, 5% for mixed and 0% for Fiends
compared with guaranteed hits at 0.35. Compared with the original armour rolls at 0.35, Beast builds took 20%
less time overall and 43% less at the final stage. The stage-50 Beast still beat the fastest comparison class
on six of eight difficulties. These are simulated fights.
