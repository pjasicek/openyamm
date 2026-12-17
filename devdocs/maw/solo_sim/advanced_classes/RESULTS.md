# The advanced classes: calibration results (phase 7, 2026-12-12)

Phase 7 of [the implementation plan](../../../plans/ADVANCED_CLASSES_IMPLEMENTATION.md) measured the Barbarian, the
Jarl and the Marksman against the band in the plan's "Next steps", under MAW (solo and party) and under Standard. It
then moved each number that fell outside the band to the band's nearest edge. The scripts here are copies of the
shared solo_sim pipeline (`../scripts/`, owned by the Summoner session) with the three classes added. The shared
scripts are unchanged.

## What changed

| Number | Before | After | Why |
|---|---|---|---|
| Bar gains, both classes (user, 2026-12-12) | 3/5 per blow, kills, drain 5/s | WoW's rage rules: 6 per second of recovery (off hand 3), 3 per hit taken at most once a second, no kill gain, drain 1.25/s after 4 s | the user's ruling |
| Hits taken, both bars (user, 2026-12-12) | 3 a hit, at most once a second | every hit 3 + 1 for each per cent of full HP it took, at most 25 (`per_health_percent_taken`, `hit_taken_cap`); no gate; the 20/s guard, the 100 maximum and the Barbarian's x1.5 stay | "the rage is ramping up too slowly; every attack received should ramp up the rage: some minimal value + more if the blow is big"; three deciders, unanimous (B of five variants) |
| Cleave's share | (30 + 0.25 s) % | (26 + 0.25 s) % | Barbarian party page, L50 gated median 1.51, ceiling 1.45 |
| Marksman's infusion | 25 % | 20 % | Marksman vs the Archer line, L50 1.55, ceiling 1.50 |
| Blasters I-IV | in no random table | random drops from treasure level 3 (`random_items_blasters.append.txt`); every rung `NoShop` | the loot placement |
| The Jarl's MAW mace speed | MAW's Mace row (none a point) | the Sword's row, 0/0/1/1/2 % a Mace point, paid once for both maces (`maw_skill_speed`) | the Jarl ruling, item 1: the Axe's row 0/0/1/1/1 left late at 0.97, under the 1.10 floor |
| The Jarl's Standard mace pair | both maces' damage rows whole | 0.65 of each (`standard_pair`) | the Jarl ruling, item 2: 0.7 left the page at 1.61 at level 10 |
| The Runes casts' recovery | the spell rows' 1.33-2 s (Thunder Bolt: a third of a blow) | a third of the Jarl's current melee recovery, all three (`melee_recovery_divisor: 3`) | the Jarl ruling, item 3 |
| Thunder Bolt's cost | 15 | 10 | the Jarl ruling, item 3 |
| Thunderclap | a full bar | 40 Runic Power (`spend: cost`, `cost: 40`; order `bar_at_least: 40`, `distance: [0, 407]`); cooldown unchanged | the Jarl ruling, item 3, then the second ruling: 0.1-0.9 a minute from a full bar and from the whole bar at 80 |
| Thunder Rune on a lone target | nothing | the jump's share, (25 + 0.25 s) %, at most 40 %, on the struck monster itself, as Air, when no other monster is within 512 | the Jarl ruling, item 4, then the second ruling (one rule; (15 + 0.15 s) %, at most 30 % between them) |
| Standard's Axe caps, Barbarian / Warmonger / Chieftain | M / M / G | E / E / G under Standard only (the layer's `rulesets/mmerge/class_skills.txt`), then E / E / M | the third ruling (decider 3's lever): the Barbarian's Standard page at level 30 was 1.83; then the user's no Grandmaster Axe |
| The Barbarian's weapons (user, 2026-12-12) | two two-handed axes measured; starts with Axe | two two-handed swords measured (the axes kept as a comparison); starts with Sword (free) and may pick Axe; any two-handed sword, axe or mace still goes in either hand | "barbarian should be using dual wield 2h swords" |
| The Barbarian line's Sword and Axe caps (user, 2026-12-12) | Sword M / M / G, Axe M / M / G | Sword M / M / G, Axe M / M / M (MAW); Standard Axe E / E / M | the user: Grandmaster Sword at the top promotion, no Grandmaster Axe |
| The Barbarian's MAW sword speed | MAW's Sword row, 0/0/1/1/2 % a point | 0/0/1/0/2 (`maw_skill_speed`), then MAW's own row again | the swords' second ruling, then the user: the row that drops at Master is removed |
| The Barbarian line's Armsmaster and Leather (user, 2026-12-12) | Armsmaster M / M / G (Standard E / E / G), Leather M / M / G | M / M / G in both rulesets; Standard's Armsmaster and Chain Expert rows removed (Chain M / M / M); the sims wear leather | "barbarian/warmonger should have armsmaster to master then last promo gm, same with leather armor. they use generally leather armor."; the Chain rows: three deciders (armour does not move the table) |
| The Barbarian's shield and kit (user, 2026-12-12) | a shield allowed; the kit's one-handed Sword | never a shield (`shield: false`, trait "Never a shield."); an Iron Two-Handed Sword (or Two-Handed Axe) in the kit and on hired Barbarians (`starter_weapons`) | "barbarian - cant wield shield, starts with a two handed weapon instead" |
| Whirlwind (user, 2026-12-12) | 6 spins (Grandmaster 8) | 8 spins (Grandmaster 10), one each 0.5 s | "whirlwind - make it last 1 second more" |
| Standard table, the Warmonger's level-30 swords | two Dragonning Blades (4d4+16, item level 13) | two Minotaur Battleswords (4d5+8) | three deciders, unanimous: the Dragonning Blade outranked every level-30 Knight weapon (11-12); with it the page read 1.86 |
| The Barbarian's MAW reference | the better Champion (sword and shield or two-handed axe) | the best of three: adding the Champion with a two-handed sword (Excalibur-line swords, `knight_2hs`); the Jarl keeps the two | the swords' first ruling: a sword fighter against a sword Champion |
| Standard's reference | the better of the Knight's sword and shield and two-handed axe, whole-step fights | the best of five Knight builds (adding spear and shield, mace and shield, two swords from Sword Master) on a continuous clock; the Barbarian's axes matched by tier | the second ruling: "cut nothing first; fix the reference" |

The Marksman's Blaster skill is gone, Mana Shield is at Master and Body Building E M M (the brief). The blaster's
divisor stays ÷ 1.7 (the coordinator's call; ÷ 1.8 measures 0.04-0.07 higher).

## Method

- **Pipeline.** `gen_pool.py` builds the cases, with `adv_builds.py` adding the three lines and the party variants.
  `../harness/SoloHarness.cpp` copies the shared harness and adds `class_probe` and `marksman_probe`. `advfight.py`
  fights the real groups and imports `realfight.py` unchanged. `adv_tables.py` writes the tables. `run_all.sh` runs
  the whole chain. The work directory is `output/maw_solo_sim_advanced` (`setup_workdir.sh`).
- **Seeds and difficulties.** Five seeds, eight difficulties, and the stages L10, L50, L200, L500 and late (9999;
  late and L500 are the same cell where the route stops earlier).
- **The metric is the coordinator's:** damage a second = 1 / seconds per monster on real groups, as a ratio to the
  reference for each seed, then the median over seeds.
  - The reference is the better Champion: sword and shield or two-handed axe. For the Barbarian (two-handed swords,
    since 2026-12-12) also the Champion with a two-handed sword (`knight_2hs`), the best of the three.
  - The Marksman's reference is `archer@resolver`: the Archer line's top step with a bow, shot by the same harness
    probe and shot model as the Marksman's. `archer` is realfight's own model of him; it is shown in the tables, but
    its late ratios of up to 2.1 come from the two models differing.
- **The tuning cell is the gated median:** the median of the five gated difficulties' medians (Hard through Road to
  Insanity). One difficulty's cell moves by 0.1-0.3 between seeds and difficulties, which is more than the band is
  wide. Beyond Madness is reported but not gated.
- **The class model** (`advfight.py`, docstring):
  - the bars with WoW's gains;
  - the default orders;
  - each cast's recovery as the rules charge it;
  - stuns and fear through MAW's diminishing returns;
  - the bar and the cooldowns carried from group to group: the bar less 5 for a walk, the cooldowns less 8 s;
  - Thunder Rune's jump, or its lone strike when no other monster is near.
  Knockback and the mace's paralysis are not modelled; both would help the Jarl.
- **Single-target view.** The class page plays 60 s on one monster that never dies, never hits back and resists
  nothing. Its damage a second is divided by the better Champion's plain swing.
- **Party view.** The new class replaces the two-handed Champion (Barbarian, Jarl) or the Archer (Marksman) in the
  reference party of five. A Barbarian or a Jarl in a party fight plays his plain swing, scaled by his page's
  single-target gain. Splash, jumps and cones are not counted, so the view is conservative.
- **Standard** (`std_table.py`, the harness's "standard table" case):
  - the reference is the best of five Knight builds at each level: sword and shield, spear and shield, mace and shield
    (the Jarl's maces 66/74/75, shields 99/102/103), two swords from Sword Master (two Knightly Broadswords at 30, two
    Archangel Broadswords at 60) and the two-handed axe (Battle Axe, Elite Minotaur Axe, Minotaur Herdsman Axe);
  - the Archer, the Barbarian (two-handed swords, one in each hand: Iron Two-Handed Sword, Minotaur Battlesword,
    Headsman's Reaver; leather; `barbarian_axe` keeps the two-handed Knight's axes as the comparison) and the Jarl (Sturdy
    Mace, Sun Hammer, Trollish Maul), at levels 10, 30 and 60;
  - three of Standard's median monsters of the level;
  - a continuous clock: the time is the three monsters' HP over the build's damage a second, and a class page divides
    it by the page's gain. The gain is the stepped plain fight's time over the stepped page fight's (advfight's class
    model with the build's real blow and recovery, no diminishing returns, stuns counted), averaged over the
    monsters' HP × 1.0-1.8 so that where the last blow falls does not decide it. The old whole-step clock put the
    level-10 Jarl at 1.61 from one step.

## MAW: the band (gated medians)

| Build, reference | L10 | L50 | L200 | late | Band (L50 / L200 / late) |
|---|---|---|---|---|---|
| Barbarian, two-handed swords, party page, best of three Champions | 1.39 | **1.53** | 1.29 | 1.38 | 1.10-1.45 / 1.15-1.60 / 1.25-1.75 |
| Barbarian, swords, solo page (Terrify, Second Wind, Whirlwind) | 1.32 | **1.55** | 1.41 | 1.38 | same |
| Barbarian, swords, plain swing | 1.37 | 1.55 | 1.48 | 1.53 | — |
| Comparison: two-handed axes (Axe M / M / M), party page | 1.10 | 1.41 | 0.96 | 1.21 | not gated |
| Comparison: axes, solo page | 1.27 | 1.25 | 1.06 | 1.25 | not gated |
| Comparison: axes, plain swing | 1.38 | 1.25 | 0.98 | 1.26 | — |
| Jarl, Runes page, Champion | 1.18 | 1.25 | 1.29 | 1.39 | 1.05-1.50 / 1.10-1.60 / 1.10-1.60 |
| Jarl, plain swing | 1.02 | 0.99 | 0.94 | 0.88 | — |
| Marksman, bow, `archer@resolver` | 1.09 | 1.49 | 1.39 | 1.26 | 1.05-1.50 all three |

All the gated cells are in the band but the Barbarian's at L50: party 1.53 and solo 1.55 (1.551 unrounded) against
1.45, accepted over (the user: within about 0.1 is "a bit strong"; three deciders, unanimous). The excess is MAW's own
Sword row and the pair, not the bar (the rage change moved them 0.00-0.01); a class speed row comes back only above
about 0.15 over, and the user ruled out one that drops at Master. Before the user's second round (chain, the row
0/0/1/0/2, 6 spins, the old hit-taken rule): party 0.76 / 1.38 / 1.18 / 1.31, solo 1.31 / 1.45 / 1.41 / 1.46; with the
row gone and the leather, before the rage change: party 1.37 / 1.52 / 1.22 / 1.28, solo 1.32 / 1.55 / 1.37 / 1.44.
Single difficulties outside the band:
- Barbarian, swords, party: L50 Hell to Road to Insanity 1.49, 1.53, 1.81, 1.92; Hard and Hell L200 0.90 and 0.96;
  Hard late 1.16; solo: L50 Hell to Road to Insanity 1.55, 1.53, 1.64, 1.95; Hard L200 1.10.
  The L10 cells on Hell and Road to Insanity (0.60-0.82) are the loot's: no second two-handed sword drops by then.

**The Barbarian on two-handed swords (2026-12-12).** The user: "barbarian should be using dual wield 2h swords"; the
line starts with Sword, reaches Grandmaster Sword with the Chieftain and never Grandmaster Axe. MAW's swords recover
fastest (base 80 against the axe's 140, and 2 % a point at Grandmaster against the axe's 1 %), so against the old
reference the swords read party 0.78 / 1.64 / 1.49 / 1.36 and solo 1.48 / 1.67 / 1.79 / 1.51. Three deciders ruled:
(1) his reference adds the two-handed-sword Champion (unanimous; the Jarl keeps his); (2) the lever is his own MAW
Sword row, Master lowered until the solo page reads 1.45 (half a percent a point: 1.54; none: 1.45), Expert and
Grandmaster kept, the party page at L200 at least 1.15 (it is 1.18); (3) the axes become a comparison under the floor
at L200, not gated. Against today's two-Champion reference the axes read party 1.23 / 1.44 / 1.30 / 1.20 and solo
1.29 / 1.28 / 1.33 / 1.31 (before the Axe cap, at Grandmaster: party 1.23 / 1.44 / 1.34 / 1.41, solo 1.29 / 1.28 /
1.38 / 1.52). On the swords' reference the two-handed sword Champion is 1.04 / 1.08 / 1.42 / 1.00 of the old best.

**The user's second round (2026-12-12).** Never a shield, a two-handed sword in the kit; Armsmaster and Leather
M / M / G (he usually wears leather); the MAW sword row removed; Whirlwind 8 spins; every hit taken fills the bar by
its size. Re-measured together (the table above). The rage ramp (`scripts/ramp.py`: from an empty bar against one
monster of each real group, the one of median damage, its HP x1000; MAW medians over the gated five x five seeds,
Standard over `std_table.py`'s three monsters), seconds to the first Cleave / to a full bar on the plain swing:

| Barbarian | MAW L10 | L50 | L200 | Std 10 | 30 | 60 |
|---|---|---|---|---|---|---|
| before (3 a hit, once a second) | 2.8 / 9.5 | 2.2 / 10.3 | 2.0 / 11.0 | 2.8 / 9.5 | 2.6 / 8.8 | 2.0 / 9.6 |
| after (3 + 1 a per cent, at most 25) | 1.4 / 7.1 | 2.2 / 8.5 | 1.8 / 9.9 | 1.4 / 5.5 | 1.3 / 5.4 | 1.0 / 5.8 |

The Jarl (first Thunder Rune / full bar): before 4.2 / 9.8, 5.7 / 9.9, 5.0 / 10.8 (MAW), 5.0 / 9.0, 5.0 / 9.0,
4.4 / 9.2 (Standard); after 2.8 / 7.0, 4.8 / 8.4, 4.4 / 9.6 and 3.5 / 6.0, 7.0 / 5.9, 2.4 / 5.4 (at level 30 Thunder
Bolt spends the bar first). One monster lands 0.33-0.53 hits a second on him, a median hit 2-3 % of his HP in MAW
(L10 4.5 %) and 6-8 % in Standard; real groups put 2-6 monsters on him, so the change weighs more in real fights.
The proposal (2 + 0.5 a per cent) moved MAW by 0.3-1.3 s only; a faster hitting gain (8 a second) was not needed
(three deciders). The cap of 25 never binds today: the 20-a-second guard binds first.
- Jarl: Hard late 1.04, Road to Insanity L200 1.66 (with every hit taken filling the bar; before, Hard late 0.97 and
  Nightmare L200 1.01).
- Marksman: Hard L50 1.69, Nightmare L50 1.53, Hard and Hell L200 1.52-1.55.

The Jarl before the ruling: the page 0.97 / 0.82 / 0.68 and the plain swing 0.93 / 0.73 / 0.51. With the Axe's row
in place of the Sword's, late was 0.97.

**Enrage replaces the held-Rage bonus (2026-12-12; the plan's ruling block).** The table above is the held bonus's. Enrage (20 % x spent / (spent + 15), 10 s, the larger of two spends) with the pair share 0.74: MAW (gated medians L10 / L50 / L200 / late, best of three Champions, harness at pair 0.74): party page 1.16 / 1.30 / 1.07 / 1.35, solo page 1.18 / 1.21 / 1.06 / 1.32, plain swing (hoarding) 1.19 / 1.20 / 0.98 / 1.27, so casting is ahead in every gated cell (party +0.10 / +0.09 / +0.08, solo +0.01 / +0.08 / +0.05); Standard page 1.37 / 1.37 / 1.15 (plain 1.20 / 1.06 / 0.90), in the band. Open: MAW L200 is under the 1.15 floor (party 1.07, solo 1.06); the pair share hardly moves it (0.6 -> 0.74: +0.02). A second deciders' round ruled the fix, applied the same day (Standard with it: page 1.44 / 1.44 / 1.22 (plain 1.20 / 1.06 / 0.90), in the band; MAW with it (sim, harness pools at 0.74): party 1.26 / 1.37 / 1.17 / 1.39, solo 1.18 / 1.21 / 1.15 / 1.41): Cleave 32 + 0.25 s %, at most 55; Frenzy +30 % damage and speed, cooldown 25 s (GM 20); Whirlwind 55 + 0.25 s %, at most 75, cooldown 35 s; measured MAW party 1.26 / 1.37 / 1.17 / 1.39, solo 1.18 / 1.21 / 1.15 / 1.41 (class_abilities.yml variant in the session scratchpad, mk_abil3.py 'R2'). The curve variants (half at 15 or 30; 6, 8, 10 or 12 s; larger or added) moved the gated cells by at most 0.03. Single target (page / the better Champion's plain): party 1.17 / 1.10 / 1.09 / 1.29, solo 1.19 / 1.11 / 0.92 / 1.08. Party of five (median): 0.90 / 0.93 / 0.86 / 0.92. Casts a minute at L200 / late: Cleave 22, Frenzy 1.5-1.6, Whirlwind 4.0-4.1. Scratchpad tables: ratios_enrage.txt, std_table_enrage.md, casts_enrage.txt.

**Why the Jarl was slow (corrected).** MAW has no delay floor in real time: `mawAttackDelay` sets
`damageMultiplier = delay / before`. A two-hander's larger damage multiplier is therefore cancelled by its longer
delay, so it is not the cause. The gap had three causes:
- speed from skill points: the Axe gives +1 % a point from Expert (+37 % at Grandmaster at L200), MAW's Mace row
  gives nothing;
- the damage roll: about 718 against 858 at L200;
- the Grandmaster Axe's critical blow.
The Sword's speed row closes most of the first cause.

### Single target (page ÷ the Champion's plain swing, median of the gated five)

| | L10 | L50 | L200 | late |
|---|---|---|---|---|
| Barbarian, swords, party page (÷ the better of the three Champions' plain swings) | 1.43 | 1.26 | 1.27 | 1.38 |
| Barbarian, swords, solo page | 1.63 | 1.42 | 1.17 | 1.21 |
| Barbarian, swords, plain swing | 1.11 | 1.01 | 0.94 | 1.06 |
| Comparison: axes, party page | 1.38 | 1.23 | 1.04 | 1.15 |
| Comparison: axes, solo page | 1.52 | 1.39 | 1.00 | 1.03 |
| Jarl, Runes page | 1.21 | 1.01 | 0.94 | 1.03 |
| Jarl, plain swing | 1.09 | 0.86 | 0.77 | 0.80 |
| Jarl, page ÷ his plain swing | 1.11 | 1.19 | 1.23 | 1.29 |

The Jarl's gate is the real-group median, as every class's (the second ruling); this view is context. The lone rune at
the jump's share lifts it by 0.05-0.12 (from 1.14 / 0.96 / 0.86 / 0.91). Before the first ruling it was
0.88 / 0.55 / 0.48.

### Cast rates (casts a minute of fighting, five seeds; Hard to Road to Insanity)

| Build, stage | Melee | Ability casts |
|---|---|---|
| Jarl L50 | 52-59 | Thunder Bolt 13-17 (none on Road to Insanity), Thunder Rune 7-8 |
| Jarl L200 | 95-114 | Thunder Bolt 17-27, Thunder Rune 7-10, Thunderclap 3.0-6.9 (median 6.1) |
| Jarl late | 113-124 | Thunder Bolt 17-25, Thunder Rune 9-10, Thunderclap 2.2-8.2 (median 4.1) |
| Barbarian, swords, party L200 / late | 98-133 | Cleave 14-24, Frenzy 1.3-3.7 |
| Barbarian, swords, solo L200 / late | 117-140 | Whirlwind (8 spins) 2.9-4.6, Terrify 0-0.3 |
| Comparison: axes, party L200 / late | 57-76 | Cleave 14-22, Frenzy 2.6-4.1 |
| Comparison: axes, solo L200 / late | 64-87 | Whirlwind 2.8-4.3 |

**Thunderclap at 40** (the second ruling) came 1.6 a minute at L200 and 1.0 late (medians of the gated five;
decider 2 measured 1.72 / 1.18); with every hit taken filling the bar (2026-12-12) it comes 6.1 and 4.1. On Hard and Hell it stays rare (0.2-0.8), which the ruling accepts: their groups die
before the cooldown and the bar meet. From a full bar, and then from the whole bar at 80, it came 0.1-0.9 a minute:
the bar fills at about 9 a second of swinging, Thunder Rune (35) and Thunder Bolt (10) spend about 4 a second, and late
groups die in a few seconds.

The Bolt's rate above 10 a minute is not a bug: the denominator counts fighting time only, and the 6 s cooldown also
runs during the walks between groups.

### Party of five (seconds per monster ÷ the reference party's; below 1 is faster)

| Variant | L10 | L50 | L200 | late |
|---|---|---|---|---|
| Barbarian (swords) for the two-handed Champion | 0.77-0.94 (median 0.84) | 0.88-0.92 (0.89) | 0.78-0.90 (0.79) | 0.85-0.91 (0.90) |
| Jarl for the two-handed Champion | 0.69-0.97 (median 0.96) | 0.95-0.97 (0.96) | 0.95-1.04 (0.97) | 0.95-1.08 (1.05) |
| Marksman for the Archer | 0.89-0.96 | 0.83-0.92 | 0.86-0.90 | 0.75-0.93 |

Whole groups beaten stay within 1-4 points of the reference party's.

**The Jarl's party late is 5 % slower (median 1.05; Hard 1.08), on the limit** (1.07 before the lone rune's raise).
This model gives him no splash, since his page's gain comes from a single target, so the real figure is better.

## The Marksman

**Blaster ÷ bow** (kill-time view, the character never hit; Blaster V at the bow's item power; band 0.90-1.10):

| | L50 | L200 | late |
|---|---|---|---|
| Hard / Hell / Nightmare / Doom / Road to Insanity | 1.07 / 1.02 / 0.99 / 1.07 / 1.12 | 0.94 / 0.96 / 1.05 / 0.99 / 1.01 | 1.07 / 0.98 / 1.00 / 1.16 / 1.14 |
| Median | 1.07 | 0.99 | 1.07 |

Below Bow Master (L10) one arrow is fired and the divisor does not apply (1.26-1.61). ÷ 1.8 would add about 0.06.
÷ 1.7 is kept.

**Survival** (whole groups beaten without potions, rank among the 22 builds and the Marksman; a rank of 16 or worse is
the bottom third):

| | L10 | L50 | L200 | late |
|---|---|---|---|---|
| Hell | 65 % (19) | 96 % (11) | 100 % (1) | 100 % (1) |
| Nightmare | 32 % (18) | 89 % (11) | 89 % (15) | 96 % (12) |
| Doom | 10 % (18) | 75 % (9) | 94 % (19) | 84 % (14) |
| Road to Insanity | 12 % (14) | 81 % (7) | 89 % (21) | 82 % (15) |

**The Marksman fails the survival floor at L10 and at L200.**
- Medians of the four: rank 18 at L10 and 17 at L200, against rank 10 at L50 and 13 late.
- At L200 most builds beat every group, so the ranks are ties at 100 %. Six points of whole groups (89 % against
  95-100 %) cost ten places.
- At both stages he survives better than the Archer line itself (Archer L10 53 / 20 / 6 / 6 %, L200 100 / 85 / 93 /
  90 %).
- None of his per-point numbers is defensive, so this is left for a decision; a guard (HP or armour) would be the
  lever.

**Blaster loot (decision).** Rungs I-IV now drop from random treasure in MAW only, through
`rulesets/maw/content/random_items_blasters.append.txt`:
- the Blasters: I at treasure levels 3-4 (weights 2 and 1), II at 3-5, III at 4-6 and IV at 5-6 (weight 1 each);
- the Blaster Rifles: one level each, I at 3, II at 4, III at 5 and IV at 6;
- the unit test checks that, at every level from 3 to 6, all blasters together weigh at most a third of the bows'
  weight.
No shop sells any rung (`NoShop`). V, the top of the ladder, stays out of random drops; it comes from the Emerald
upgrade and the crafted line. Standard keeps its own tables.

## Standard (÷ the best Knight build; the Marksman ÷ the Archer; the L50 band at levels 10, 30 and 60)

The second ruling fixed the reference first ("cut nothing first"). Three monsters' HP over each build's damage a
second, a class page divided by its gain (Method):

| Level | Knight builds: sword & shield / spear & shield / mace & shield / two swords / two-handed axe (÷ the best) | Barbarian plain / page | Jarl plain / page | Marksman ÷ Archer |
|---|---|---|---|---|
| 10 | 0.60 / **1.00** / 0.96 / — / 0.75 | swords 1.03 / 1.42; axes 0.96 / 1.31 | 1.09 / 1.41 | 1.38 |
| 30 | 0.61 / 0.85 / 0.81 / **1.00** / 0.72 | swords 0.92 / 1.41 (1.86 with two Dragonning Blades); axes 0.98 / 1.58 | 0.96 / 1.43 | 1.29 |
| 60 | 0.66 / 0.78 / 0.74 / **1.00** / 0.78 | swords 0.79 / 1.26; axes 0.82 / 1.26 | 0.85 / 1.25 | 1.38 |

Bands: Barbarian 1.10-1.45, Jarl 1.05-1.50, Marksman 1.05-1.50. Page gains (every hit taken filling the bar):
Barbarian (swords) 1.38 / 1.54 / 1.58, Jarl 1.29 / 1.49 / 1.46. Under the old reference (the better of sword and shield and the two-handed axe) the same clock
gives the Jarl 1.88 / 1.86 / 1.53 and the Barbarian 1.55 / 2.54 / 1.54: the old table's verdicts came from the
reference, not the class.

- **The Jarl** is in the band at all three levels, so his `standard_pair` share stays 0.65 (the ruling: 0.60 only
  if a cell is above 1.50, back toward 0.70 only if level 60 falls under 1.05).
- **The Barbarian on two-handed swords: 1.42 / 1.41 / 1.26, in the band** (2026-12-12, after the user's second
  round: leather, Armsmaster and Leather M / M / G, every hit taken filling the bar; before it 1.23 / 1.37 / 1.20 with
  Standard-only Armsmaster and Chain at Expert). With Armsmaster at Master the Warmonger's two Dragonning Blades read
  1.76 at level 30 (1.86 with the new hit-taken rule). Three deciders (unanimous): fix the table, not the class; the
  Dragonning Blade (item level 13) outranked every level-30 Knight weapon (Knightly Broadsword, Elite Minotaur Axe
  11-12; 600 and 1400 gold against its 1500), so the Warmonger carries two Minotaur Battleswords (4d5+8): 1.41. A
  Warmonger who finds two Dragonning Blades reads about 1.8, a loot spike accepted as a Knight's would be. Armour does
  not move the table (chain and leather read the same), so Standard's Chain Expert rows went too (Chain M / M / M).
  The axes (the comparison) read 1.31 / 1.58 / 1.26, Axe E / E / M (their level-30 Elite Minotaur Axe stays).
- **The Barbarian on axes (before the swords) at level 30 was 1.83, over the 1.45 ceiling; it was 1.50 after the
  Standard Axe caps, 0.05 over.** Levels 10 and 60 were in. Why level 30:
  - with Axe at Master a Warmonger's two Elite Minotaur Axes made 27.8 a second, his plain swing alone 1.20 of the
    best Knight (two swords, 23.2), while a Cavalier stops at Axe Expert (the two-handed Knight 16.7). At Expert the
    Warmonger makes 22.7 (plain 0.98);
  - Fury's page adds 1.53 on top, its highest of the three levels, and that is what is left over the ceiling;
  - at level 60 the Champion's Sword Grandmaster and faster swing (0.85 s) close the gap.
  The Axe caps changed only the Axe; the swords' Armsmaster and Chain caps above took the rest.
- **The Marksman** is in the band against the Archer at all three levels.

### Standard: clear time (headless scenario fights)

The plan's other Standard condition: no new class above Standard's best existing class on scenario clear time
(CLASSES.md "How to measure and calibrate", item 3). `scripts/clear_fights.py` writes the fights:
- one character of each build alone, at levels 10, 30 and 60: the five Knight builds, the Archer, a Fire Sorcerer (Fire
  Bolt, Fireball, Incinerate by level) and the three new lines, with `std_table.py`'s stats, skills and gear (masteries
  cut to the class's caps);
- three monsters on New Sorpigal's map: Goblin Lords (level 10, 40 HP), Elven Lancers (level 30, 180 HP; the Ogre
  Warleader first tried breaks weapons) and Minotaur Warriors (level 59, 525 HP);
- Attack held (each class's default orders) until none is left;
- the clock: Immortal, the monsters held within reach (`actor immobile`), three rounds, the median. Walking monsters
  fled or were knocked out of reach and left runs unfinished at 240 s;
- the survival view beside it: the same fights, mortal, the monsters walking in.
The scenario Lua gained `hostiles(radius[, height])` (the count `clear_hostiles` would kill) and the HP in `party()`.

| Level | Best existing (seconds) | Barbarian | Jarl | Marksman |
|---|---|---|---|---|
| 10 | Knight, spear and shield (20.8) | swords **16.5 s, 1.26** (before the second round 22.0 s, 0.94); axes 19.2 s, 1.08 | **15.2 s, 1.36** | 64.2 s, 0.32 |
| 30 | Sorcerer, Fireball (23.8); best Knight two swords (34.0) | swords 27.8 s, 0.86 (÷ Knight 1.22; before 28.0 s); axes 28.0 s, 0.85 (with Axe Master once **18.0 s, 1.32**) | 26.5 s, 0.90 (÷ Knight 1.28) | 41.5 s, 0.57 |
| 60 | Sorcerer, Incinerate (25.5); best Knight two swords (37.0) | swords 31.8 s, 0.80 (÷ Knight 1.16; before 29.8 s); axes 33.8 s, 0.76 | 28.0 s, 0.91 (÷ Knight 1.32) | 49.0 s, 0.52 |

Ratios are the best existing class's time ÷ the build's (above 1 is faster). The other existing builds: at level 10
Sorcerer 25.2, Knight two-handed axe 27.5, mace and shield 29.8, sword and shield 36.2, Archer 71.2; at 30 spear and
shield 35.5, mace 47.5, two-handed axe 51.8, sword and shield 56.5, Archer 107.5; at 60 mace 39.0, spear 40.0,
two-handed axe 46.0, sword and shield 59.0, Archer 159.8.

**This condition is a sanity check that is reported, not a gate** (the third ruling: the band governs; at level 10
the best existing class is the best Knight, so the band's floor and this check cannot both hold, and the user allows
"a bit strong"). Above Standard's best existing class:
- **the Jarl at level 10, 1.36** of the spear-and-shield Knight; the table puts him at 1.41, inside his band.
  Accepted;
- the Barbarian at level 30 was 1.32 of the Fireball Sorcerer with Axe Master. After the Standard Axe caps he was
  1.01 (23.5 s: 34.0, 19.5, 23.5 by round), level with the Sorcerer, 1.45 of the best Knight;
- on two-handed swords (2026-12-12, five rounds each, Armsmaster and Chain at Expert) he was under the best existing
  class at every level: 22.0 / 28.0 / 29.8 s (rounds 24.5, 22.0, 19.8, 21.5, 25.8; 28.0, 34.0, 35.0, 21.0, 25.0;
  25.0, 32.0, 27.2, 38.2, 29.8). After the user's second round (leather, Armsmaster Master, every hit taken filling
  the bar, two Minotaur Battleswords at 30; this work's binary, five rounds): 16.5 / 27.8 / 31.8 s (rounds 14.0, 19.5,
  12.2, 17.8, 16.5; 25.2, 27.8, 27.8, 30.2, 20.5; 31.8, 30.2, 34.8, 33.8, 29.8). **Level 10 is 1.26 of the best
  Knight**, the cell the Jarl also holds (1.36): his bar now fills from the three Goblin Lords' blows, which an
  immortal fight takes in full; accepted like the Jarl's (his table page 1.42 is inside the band). The axes read
  19.2 / 28.0 / 33.8 s.
The fights are noisy: the Barbarian's level-10 rounds, unchanged by the caps, gave 31.2, 22.5, 31.2 s in one batch and
20.8, 15.5, 19.0 s in the next (level 60: 34.2, 30.0, 23.8 then 28.2, 23.5, 30.8).

**Survival** (mortal, three rounds; cleared with the HP left, or died): alone against three monsters of their level
the ranged builds die in every round (Archer, Sorcerer, Marksman), which says more about the test than the classes.
Among the melee builds the Jarl survives best at level 10 (three clears, 69-75 % HP left; Knights one or two of
three), and at 30 and 60 he and the Barbarian clear about as often as the Knights (Barbarian 6-40 %, Jarl 50-58 % at
30; at 60 Jarl two clears of three at 68-72 %, Barbarian three at 8-34 %, Knight two swords three at 19-59 %). On
swords the Barbarian clears three of three at 10 (14-33 %) and 60 (12-47 %) and one of three at 30; after the second
round two of three at 10 (21-34 %) and 30 (7-37 %), three of three at 60 (19-59 %).

## Running it

```
bash devdocs/maw/solo_sim/advanced_classes/harness/build.sh      # after the unit tests' build
bash devdocs/maw/solo_sim/advanced_classes/scripts/setup_workdir.sh
tools/heavy.sh 6 bash devdocs/maw/solo_sim/advanced_classes/scripts/run_all.sh     # about 50 minutes
python3 -I devdocs/maw/solo_sim/advanced_classes/scripts/cast_rates.py output/maw_solo_sim_advanced pool_out_<dk>.jsonl
python3 -I devdocs/maw/solo_sim/advanced_classes/scripts/std_table.py spec|table ...   # docstring
IMMORTAL=1 IMMOBILE=1 python3 -I devdocs/maw/solo_sim/advanced_classes/scripts/clear_fights.py <dir>   # then run each
python3 -I devdocs/maw/solo_sim/advanced_classes/scripts/clear_summary.py <immortal lines> <mortal lines>
```

Never rebuild `solo_harness` while `run_all.sh` runs: the link replaces the binary, and the cases started in that
window fail ("Permission denied").
