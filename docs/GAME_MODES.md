# Game modes: where a feature belongs

## New game and content layers

Choose the ruleset, party size and adventure scenario before starting. The save records all three.

| Part | Options | Owns | Whose balance |
|---|---|---|---|
| **Ruleset** | Standard (MMMerge), MAW | the core numbers and mechanics | upstream's: we stay faithful, every difference is logged (`docs/maw/DEVIATIONS.md`), and no power system of our own is added |
| **Party** | a party of five, a solo run | how many heroes; the solo presentation (arms, the solo HUD, the action bar) and **the talents** | ours: solo play is our mode |
| **Scenario** | Original (default), Rise of Baa, Mandate of the Hive (Enroth only) | changes to the adventure in the worlds it covers; a scenario may bring its own race and classes and offer only them | preserves the ruleset's progression and difficulty |
| **Permanent layers** | class packs such as the Summoner | always available at character creation | ours, with numbers for both rulesets |

Permanent layers stay enabled in every game (`rulesetLayers()` in `game/content/RulesetOptions.cpp`). The player
can ignore a class. A scenario changes the world around the party, so the player opts in on the continent screen.
`GameDataLoader` composes the ruleset, the permanent layers, then the selected scenario's layer. Each layer has
a manifest in `assets_dev/engine/layers/<id>/layer.yml`. Original adds nothing. A scenario layer may also lay scene
overlays over the worlds' maps (`maps/<stem>_<name>.scene.yml`, applied after the world's and the ruleset's), add
Lua to every map (`events/common/*.lua`) or to one (`events/maps/<stem>_<name>.lua`), add races (`races`), offer
its classes to them only (`classes[].races`, `exclusive_creation`) and keep a defeated party's gold
(`party_death`). A scenario played on one continent (Mandate of the Hive: Enroth) greys the other cards.

Saves from versions 215 to 217 still carry an obsolete layer list, read and discarded. Saves before version 228
open as Original. The scenario stays fixed. The [Doomfall sliders](hotn/MUTATORS.md) can change for future map
populations in single-player outside Nightmare and challenge modes. Both choices must match for co-op.

### Friendly fire

Use **Settings → Rules → Friendly fire** during play. MAW also offers it at character creation. This preference
belongs to the adventure and can change at any time. It starts on for Standard (MMMerge) and off for MAW.
Turning it off protects peaceful townsfolk and guards from direct hits and area spells. Hostile actors and
designated quest targets still take damage. Standard always protects Summoner pets. MAW includes pets in its
friendly fire setting.

Save version 230 gives the existing preference meaning in Standard. Earlier Standard saves open with it on,
preserving their combat behaviour. MAW saves keep their stored choice.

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
| [Lone hero](maw/UPSTREAM_SYNC_3c6c990f.md) | MAW | a party of one that chose it: MAW's one-hero bonuses, no recruiting, first person and the solo HUD, no talents, never a Solo run | — |
| Doomfall sliders (difficulty, density, bosses) | both | both | [Saved mutators](hotn/MUTATORS.md) |
| Rise of Baa | both | both | [Adventure scenario](hotn/RISE_OF_BAA.md) |
| Mandate of the Hive (Kreegan race 12, classes 77-84, Ashfall start) | both | both | [Adventure scenario](kreegan/README.md), `kreegan` |
| The Summoner and Summoning (with the solo Command path) | both | both | `summoner` ([CLASSES](hotn/CLASSES.md)) |

## Test corners

Every feature is tested in the corners it touches; a layer in all four, and checked to leave the other classes as
the base tables have them:

| | Party | Solo |
|---|---|---|
| **Standard** | Standard party | Standard solo |
| **MAW** | MAW party | MAW solo |

Balance is checked with the MAW simulation (`docs/maw/solo_sim/`: solo and party runs). Standard has no balance
model: it is checked against Standard's classes with the same harness and headless scenario fights.

## Parked

- **Talents in Standard's solo run.** The same table with Standard's numbers. It has no upstream balance to break.
- **Shield or two-hander in the Arms path.** A solo run has no one to protect, so tank against damage is not a role
  there. The difference could come from what the hero holds: some Arms talents stronger with a shield (Challenge,
  Outnumbered), others with a two-handed weapon (Heroic Strike, Battle Frenzy). Revisit only if solo melee feels
  samey after more play.
