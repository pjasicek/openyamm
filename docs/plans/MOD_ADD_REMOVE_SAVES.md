# Switching content mods on and off in an existing adventure

Built 2026-12-27 (save version 245, content API 1.3). Extends [mod updates in saves](MOD_SAVE_COMPATIBILITY.md) to mods that are added
or removed. Sources: five Astra reports in `output/mod_save_change/` (inventory, removal, activation, pipeline, and an
adversarial review of the first draft of this design), their deciding claims checked in the code by the lead.

## Rules

- Format 2 gameplay mods can be added to and removed from a save **by default**. Losing mod content is fine; a crash, a
  damaged save or a duplicated item is not.
- The player always sees why and what will happen first, and the original save is kept (`protectSave`).
- What is put away returns when the mod does.
- Two optional `mod.yml` keys, both `true` when absent: `allow_add_to_save`, `allow_remove_from_save`. The save records
  the second, because the mod may be uninstalled when it matters.

## Decision

One function replaces the separate checks of the Load screen and `contentModLoadProblem`: Exact, Confirm or Blocked.

| Difference | Result |
|---|---|
| Same mods and releases | Exact |
| Mod added / removed | Confirm, unless its author forbids it |
| Newer release of a mod | Today's `compatible_from` rule; may combine with the above |
| Mods both sides share, in another order | Blocked, as today |
| Enabled but refused at the start (broken, missing dependency) | Blocked with its reason, **never** taken as removed |
| Co-op | Refused, as today |

It is judged for each mod, so four mods and a fifth, eight and one less, or one swapped for another are one case; the
mods that stay keep everything. The confirmation is asked wherever a mod update's is: on the Load screen, which a
quick load opens for such a save.

**Ordinary loads.** A save whose mods are the ones that are on, or that has none while none are on, takes none of this:
`GameApplication::contentModSetChange` compares the two lists and returns. What every save with mods gains is
bookkeeping (each mod's facts, each map's identity without additions, timer owners); a save without mods gains one
empty list of four bytes.

Code: the decision `game/content/ContentModSetChange`, the change of the save `game/maps/ModSaveChange`, the load
`GameApplication::loadSaveData`, the texts `game/ui/ModsPageText`.

## What happens when a mod is removed

Works on the decoded copy, before the owner, missing-map and package checks, so a refusal changes nothing.

| In the save | Treatment |
|---|---|
| Party on the mod's map | Moved to its world's start (MM6: New Sorpigal) by the defeat code's choice, without its penalties |
| The mod's own maps' states | Put away whole, but the player's drops and core quest items in opened chests come along |
| The mod's items the party owns: worn, bags, pouches, inn, cursor, pending gifts, implants | Hidden store, full item data and who had it |
| The mod's items in shops, corpses, chests, on the ground of other maps | Dropped |
| Quest bits, awards, notes, player bits in the mod's ranges | Left in place: nothing reads them without the mod, and its ranges stay reserved in the save |
| What its scripts changed about NPCs, or about its own | Put away; returns unless changed since |
| `mod:<id>:` variables | Left; the names cannot collide |
| Beacons, saved destinations | Cleared |
| The way out of a MAW rift entered from its map | Leads to that world's return place |
| Followers from the mod | Dismissed |
| Portrait, doll or voice from the mod | Replaced by a shipped one of the same race and sex; the original is remembered |
| Its timers on shipped maps | Put away with their stopped state |
| Quick slots and orders naming its items | Cleared |
| A class or race that does not exist | Blocked. Format 2 has no such id range, so no mod can cause it today |

The defeat code matters for MM7 and MM8, whose return place depends on progress (`EmeraldIslandFinishedQBit`,
`RavenshoreVisitedQBit`); `resolveContinentStartDestination` alone always picks the first.

The put-away mod keeps its id ranges and map names reserved in that save: another mod that takes one is blocked, with
both named. Two mods in the test fixtures already share NPC 7101.

## What happens when a mod is added

- Its put-away data returns if the release is the same or `compatible_from` covers it. Any other release is
  **blocked**: starting afresh beside the old data would pay its rewards twice (Three Knocks: 15,000 gold behind bit
  453902).
- Items go to the backpack of whoever had them, then to anyone with room; never into equipment. The rest waits and is
  tried again at each load. An item leaves the store in the same step that grants it.
- Portrait and voice return unless the player chose others since. The party is not moved back.
- A number of the mod already used in the save by something else blocks the load.
- `new_game` hooks do not run. Mods set themselves up on first map entry; the modding guide must say so.

## Shipped maps a mod changes

Adding even one entrance changes the map's layout identity (Three Knocks adds one to the Mire), and
`judgeSavedMapStateOnEntry` then resets the map: exploration and, usually, kills stay; chests, doors and **items the
player stored there** do not. This already happens for mod updates.

- **Kept, in the first release:** a map where the mod only adds or removes entrances and plain decorations. Additions are
  appended after the map's own entities, so the identity without them can be computed and compared.
- **Reset, named in the dialog:** a visited map where it adds actors, chests, items, decorations the party uses (barrels,
  crystals) or anything else. The adversarial
  report wants these refused; the owner accepts losses and mod updates already reset them, so they are warned about.
- Other mods' bindings on the map can shift when one leaves (they are numbered in order): that counts as a reset too.
- Left out: merging actors and chests into a saved map, most of the cost in every report.

## Save format

Version 245. Behind the mods' record, so only with mods: per mod its removal permission, id ranges, map files and the
names of its items the party holds; per map state the identity without additions and the owner of each timer. Always:
the list of removed mods with their release, items, map states, NPC changes, timers and looks. Older saves lack the
facts: the player is told to load once with the mod on and save. Any save can have a mod added.

## Cases that would break it

| Case | Answer |
|---|---|
| Off/on to duplicate an item | The store entry goes with the grant; a mod map returns as it was put away |
| Off/on to refill a shipped map's chests | Possible where the map resets; accepted in single player |
| Core quest item left in a mod's chest | Comes along when the map is put away |
| Timers: identity has no owner, and an unmatched one starts again | Save the owner (`ScriptedEventProgram::eventOwner`), keep the others' |
| Core key used, then its door's map resets | The remaining risk of a warned reset; the backup is the way back |
| Removing the last mod | The same full check of the save against the tables as with mods on |
| A mod updated and another added before a map with a new `map_state_revisions` was entered | Each map is judged by its own revision, so its rebuild still comes |
| The numbers a removed mod keeps, taken by an update of one that stays | Blocked, as for an added mod |
| A mod's script hid a topic of an NPC that is not its own | Stays hidden; the save does not say who did it |
| A mod switched on whose folder is gone | Counts as removed: the player is asked and a backup kept |
| Co-op: a guest's copy of the host's world | Without what the save keeps of removed mods, else both would get it |
| A mod's Lua changed shared quest state | Cannot be undone; such a mod sets `allow_remove_from_save: false`; `oymap mod check` warns when a mod replaces events or writes foreign quest bits |

## Tests

`python3 tests/scenarios/mods/mod_set_change.py [standard] [maw]`: separate launches with four mods and a fifth, eight
and seven, a swap, all off and on again, a party in a removed map, the vetoes and a full backpack.
`tests/ContentModSetChangeTests.cpp`: the decision, the change of a save, its file and the timers.
