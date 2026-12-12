# Game modes: where a feature belongs

Status (2026-12-10; layers always on since 2026-12-11): agreed with the user. This note answers "which mode does this
go into" for new features. It records no code that exists beyond what the table below cites.

## Two choices at new game, and the layers

A game is not one of six modes. It is two independent choices, made at party creation and saved with the game, played
with every layer.

| Part | Options | Owns | Whose balance |
|---|---|---|---|
| **Ruleset** | Standard (MMMerge), MAW | the core numbers and mechanics | upstream's: we stay faithful, every difference is logged (`devdocs/maw/DEVIATIONS.md`), and no power system of our own is added |
| **Party** | a party of five, a solo run | how many heroes; the solo presentation (arms, the solo HUD, the action bar) and **the talents** | ours: solo play is our mode |
| **Layers** | content packs (the Summoner; planned: the Barbarian, the Jarl and the Marksman, Rise of Baa) | our own content, **always on**: no choice at new game, nothing in the save | ours, with numbers for both rulesets, calibrated in the simulation |

Layers are not chosen (the user, 2026-12-11): every game, under every ruleset, plays with every layer the code knows
(`rulesetLayers()` in `game/content/RulesetOptions.cpp`). A layer is a package `assets_dev/engine/layers/<id>/layer.yml`
whose table patches `GameDataLoader` applies after the ruleset's on every load; a new class is simply offered at
character creation, and a player who does not want it does not pick it. Saves of versions 215 to 217 still carry the
list of layers chosen then; it is read and dropped. The co-op rules text names no layer. The Doomfall sliders change
existing play and have settings of their own; how a game chooses them is open ([the HotN README](hotn/README.md), "Our
approach").

## Rules

1. **Talents are the solo run's power system.** They stand in for the four heroes a solo run does not have, so they
   exist only in solo play and never in a party game of either ruleset. Today only MAW's solo run has them
   ([solo action](solo_action/README.md)); Standard's solo run should get them too, with Standard's numbers (parked
   below).
2. **Rulesets do not receive our content directly.** A new class, a new rule set or a new bestiary arrives as a
   layer. Arcane Magic went into the base game in both rulesets (2026-12-08), which fitted because it adds a school to
   existing classes. A whole new class is a larger change and goes into a layer.
3. **A layer works in every combination** of ruleset and party: Standard and MAW, a party and a solo run, beside the
   other layers. Its data gives numbers for both rulesets; if it has solo rules or talents, they are part of the
   layer. It leaves the other classes as they were: a game played without its classes plays as before it.

## Where things stand

| Feature | Ruleset | Party | Layer |
|---|---|---|---|
| MAW's classes, auras, crafting, Ascension | MAW | both | — |
| Arcane Magic (skill 49, spells 133-143) | both, own numbers each | both, own solo rules | base game |
| Talents (Arms, Archery, Arcana) | MAW today | solo only | — |
| [One-hero bonuses](maw/UPSTREAM_SYNC_3c6c990f.md) | MAW | regular party started with one hero, recruitment locked, never Solo | — |
| Doomfall sliders (difficulty, density, bosses) | both | both | planned ([MUTATORS](hotn/MUTATORS.md)) |
| Rise of Baa | both | both | planned ([RISE_OF_BAA](hotn/RISE_OF_BAA.md)) |
| The Summoner and Summoning (with the solo Command path) | both | both | `summoner` ([CLASSES](hotn/CLASSES.md)) |

## Test corners

Every feature is tested in the corners it touches; a layer in all four, and checked to leave the other classes as
the base tables have them:

| | Party | Solo |
|---|---|---|
| **Standard** | Standard party | Standard solo |
| **MAW** | MAW party | MAW solo |

Balance is checked with the MAW simulation (`devdocs/maw/solo_sim/`: solo and party runs). Standard has no balance
model: it is checked against Standard's classes with the same harness and headless scenario fights.

## Parked

- **Talents in Standard's solo run.** The same table with Standard's numbers. It has no upstream balance to break.
- **Shield or two-hander in the Arms path.** A solo run has no one to protect, so tank against damage is not a role
  there. The difference could come from what the hero holds: some Arms talents stronger with a shield (Challenge,
  Outnumbered), others with a two-handed weapon (Heroic Strike, Battle Frenzy). Revisit only if solo melee feels
  samey after more play.
