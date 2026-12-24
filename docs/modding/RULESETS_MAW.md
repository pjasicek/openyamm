# A content mod under the MAW ruleset

For agents making a content mod ([the modding root](README.md)). A player may start a game under MAW instead of the
standard rules, and your mod's items, maps and monsters must play there too. Most of it is automatic; this page says
what is derived, when to give MAW data yourself, and how to test it.

## What MAW changes

MAW (Might and Wonder, `assets_dev/engine/rulesets/maw/`, [handoff](../maw/HANDOFF.md)) levels everything by the
party's progress: each map has a level band (low, mid, high), monsters take their level from it, drops roll an item
power from it, weapons and armour grow with item power, items need a character level, and artifacts give bonuses that
grow with the party's total level. Its numbers live in its own data (`data/items.yml`, `data/map_levels.yml`), keyed by
item id and map file, so an item or map it does not know would play flat. [BALANCE_MODEL.md](../maw/BALANCE_MODEL.md)
has the formulas; [GAME_MODES.md](../GAME_MODES.md) where rulesets sit.

## What happens to your content

| Content | Without MAW data | Give it yourself when |
|---|---|---|
| Weapon, armour, ring, amulet | Borrows the base of the nearest MM6-MM8 item of its equip stat and skill (weapons by average damage, armour by AC, jewels by value): same damage, AC, level requirement and value at every level | It should sit on another rung (stronger or weaker than its Standard peer) |
| Other items (quest items, gems, scrolls) | Plays its Standard row | Never |
| Artifact or relic (`material: artifact` / `relic`) | A MAW artifact: a top-rung weapon of its kind (or its armour), a budget of 3 units split over its item_effects bonuses, scaling with the party's level; a relic's drawbacks scale too | It needs an on-hit effect, a spell bonus, an attack delay, or other shares |
| New map | The band of the map it is reached from (boat, stable, entrance, a `MoveToMap` in your new map's own Lua or in a script of `scripts:`; the lowest if several); with no way in, the world's start map's band and a warning | The map is a harder or easier step than its way in, or needs natives, story bands, density |
| `monster_drops` | MAW cancels four in five, whatever their chance, and of the reagents left four in five again; its own loot comes on top | An item must fall: give it by an event of the kill, not as a drop |
| Monster | Levelled by the map's band like the game's (families A/B/C) | It is a boss (health multiplier) or must stay out of Beyond Madness's map level |

How a `MoveToMap` in the mod's `scripts:` counts (the game and `oymap mod check` read it the same way): a script bound
to a map (`{file, map}`) leads from that map; a global script leads from the map of each house where an NPC stands whose
topics include one of the mod's own `npc_topics` (an NPC with house 0 leads from nowhere). A map reached only some other
way, say by a teleport a predicate decides, gets the start map's band: give it one yourself in `balance.yml` (below),
which the check's warning names when the mod already has its `maw_balance` binding.

Refused, at the check and at the game's start whatever ruleset is on: an artifact with Spirit resistance (MAW has
none) or with drawbacks and no bonus, an id or map in your MAW files that is not your own, and keys that change MAW's
own data. Everything else in MAW (classes, crafting, arenas, promotions, MAW's own artifacts' special powers) is
listed hook by hook in [MAW_MOD_AUDIT.md](../plans/modding_finish/MAW_MOD_AUDIT.md).

## The MAW files

Both optional, declared as bindings in `mod.yml`:

```yaml
bindings:
  - {kind: maw_items, file: rulesets/maw/items.yml}
  - {kind: maw_balance, file: rulesets/maw/balance.yml}
```

**`rulesets/maw/items.yml`**: a world's `item_bases.yml` format (precedent: MM9 in
[MM9_SUPPORT.md](../maw/MM9_SUPPORT.md), `assets_dev/engine/rulesets/maw/worlds/mm9/item_bases.yml`). Only `bases`
and `artifacts`, only for your own items.

```yaml
bases:
  # id: [rung 1-6, dice count, two-handed 0/1, AC at power 0, AC of the family's top rung, strength (optional)]
  14001: [2.25, 3, 0, 0, 0]          # a sword on the second rung of MAW's sword ladder
  14010: [3.5, 0, 0, 20, 40]         # a breastplate: no dice, its armour
artifacts:
  # MAW's artifact format (data/items.yml `artifacts`), drop always 0 (a mod's artifact never drops at random)
  14020: {drop: 0, base: weapon, slot_mult: 1, two_handed: false, dice: 3,
          stats: {Might: 1.5, FireResistance: 1.5}, on_hit: {kind: Fire, damage: 1}}
  14021: {drop: 0, base: flat, slot_mult: 0.75, stats: {Luck: 3, Personality: -0.8}}   # a relic ring
```

Rungs, dice and AC of shipped items are in `assets_dev/engine/rulesets/maw/data/items.yml` (`bases`, keyed by the
item's number in `assets_dev/engine/data_tables/items.txt`): copy a peer's and adjust. Artifact budget: stat names
Might, Intellect, Personality, Endurance, Accuracy, Speed, Luck, HP, SP, ArmorClass, Fire/Air/Water/Earth/Mind/Body
Resistance; skills by name; the positive shares of MAW's own artifacts add up to about 3, drawbacks are negative.
`slot_mult`: 1 one-handed, 2 two-handed, 1.25 bow, helm, gauntlets, boots, 1.5 body armour, 0.75 ring, 1 otherwise.
Other fields: `rung`, `printed_ac`, `reference_ac` (armour), `flat`, `spell_bonus`, `attack_delay`, `strength`,
`own_effects: true` (keep the item's own Standard bonuses instead of a budget).

**`rulesets/maw/balance.yml`**: a world's `balance.yml` format (`assets_dev/engine/rulesets/maw/worlds/mm9/balance.yml`).
Only `maps` (your new maps, each with its band), `bosses` and `madness_map_level_exclusions` (your monsters).

```yaml
maps:
  bloodmoonisle.odm: {band: [24, 27, 30]}
  bloodmoon.blv: {band: [28, 31, 34], madness_level: 3, natives: [Pit Wisp], density: 1.2,
                  excluded_affixes: [Swapper]}
bosses:
  20004: 3           # monster id: health multiplier (above 0, at most 20)
madness_map_level_exclusions: [20004]
```

Per-map keys: `band` (required), `madness_level`, `natives`, `story_bands`, `story_empty`, `completion_exclude`,
`density`, `ranged_free`, `horizontal_starter`, `madness_start`, `madness_traps` (B rows of families meant to stay far
above the map: Beyond Madness pulls them only halfway to its `madness_level`), `excluded_affixes` (affixes no boss of
the map rolls, hides as a Cryptic boss or has as an Omnipotent one: a `Swapper` trades places with the party, which
carries it past a locked door. Names as the game shows them: Summoner, Venomous, Plagueborn, Fixator, Exploding, Thorn,
Reflecting, Adamantite, Swapper, Regenerating, Puller, Leecher, Swift, Shadow, Unstoppable, Berserker, Cryptic, Skilled.
Bosses already in a save keep theirs; Standard's Doomfall mutators do not read it; it needs
`api: "1.2"`), `reset_unasked`. Any other key is refused. Bands of the game's maps are in
`assets_dev/engine/rulesets/maw/data/map_levels.yml`.

## Testing under MAW

- `openyamm-studio/build/oymap mod check <mod> --assets assets_dev` prints a line per item and new map:
  `item 14001 Moonsilver Blade: MAW: derived from 2 (...)`, `map bloodmoonisle.odm: MAW: derived from out09.odm
  (24/27/30)`, `MAW: explicit` for your own entries; problems as for any refusal.
- A scenario under MAW: `new_game_flow: {start_map: <map>, ruleset: {id: maw}}`, then the console's
  `ruleset mod <item id> [item power]` (origin, damage or armour at that power; a level is power x 5) and
  `ruleset mod <map file>` (origin and band) with `expect_contains`. Example:
  `tests/scenarios/mods/content_maw.yml` ([scenario steps](../../tests/scenarios/README.md#mods-2026-12-20)).
- By hand, a new MAW game on one of your maps until you close the window: `./tools/run_game.sh --isolated <id>
  --world <world> --map <map> --ruleset maw --mods <absolute repo path>/mods --visible --seconds 0
  --set video.vsync=true --set debug.console=true`, and the same console lines.
- The engine's own cases: `tests/ContentModMawTests.cpp`.

The example mod gives the Moonsilver Blade an explicit entry: `examples/mods/bloodmoon_isle/mods/bloodmoon_isle/`
`rulesets/maw/items.yml`. Ruleset package and its data: `assets_dev/engine/rulesets/maw/ruleset.yml`,
`data/`.
