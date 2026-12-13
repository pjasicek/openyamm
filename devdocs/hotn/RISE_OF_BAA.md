# Rise of Baa: the occupation and the plague

Implemented 2026-12-13. Part of [the HotN project](README.md), phase H3.

Choose **New Game → Scenario → Rise of Baa → Use This Scenario** on the continent screen. Original is the default.
The choice follows the adventure, including travel between worlds. It changes MM6, MM7 and MM8 only. Houses,
services, trainers, existing quests and endings stay in place. The occupation and the plague are optional objectives.
The [asset handoff](../../level_generation/creatures/rise_of_baa/handoff_20261212/RESUMED.md) documents the art
available before gameplay integration and the inherited visual issues.

## What Rise of Baa does (source behaviour)

Read from Rise of Baa 2.0 against Doomfall 5.4 (local copy in `reference/hotn_mods/rise_of_baa_2.0/`).

- **No map is edited.** Map LODs and map scripts are byte-identical to the base; MM7 and MM8 stay playable.
- **Bestiary**: 258 monster rows appended (ids 656-913 in its tables): the Baa cult (Servant of Baa, level 3, to
  Executioner of Baa, level 80), Baa soldiers, demons, corrupted beasts, elementals, titans and dragons up to level 100,
  30 infected-peasant looks (levels 1-3, "Wimp" AI) and three Star Wars droids. 31 existing rows are retuned (Minotaurs
  and Rooks get more HP and damage, ice spells become poison and acid). 178 sprite sets, 166 used (737 MB).
- **Spawns, all at map load** (Lua in `Scripts/General/`):
  - Doomfall's density gains a table for about 190 maps that turns cloned originals into Baa families (New
    Sorpigal: Goblin 550 becomes Brute Goblin, Apprentice Mage 610 becomes Servant of Baa). Density can no longer be
    switched off.
  - `paysan.lua`: on listed outdoor maps of all three continents, every peasant gets two infected copies that start
    as calm as the peasant.
  - `spawnbaa.lua`: one Baa guard beside each living townsperson ("Wimp" AI), up to 10-100 by density.
  - `spawnzombie.lua`: a dead infected rises as a Rotted Corpse or Ghast 30 % of the time, always hostile.
  - `InfectedCheck.lua`: when every infected on a map is dead, 5,000 gold and a line from the Ogre Peasant NPC, once
    per map. This is the only plague goal.
  - `oracle.lua`: up to 100 demons and cultists in the Oracle's dungeon on the first visit.
  - `HelloNPC.lua`: the intro speech at a new game, from an existing NPC.
- **Text**: about 42 `npctext.txt` records rewritten across the three continents to mention the cult and the plague
  (Escaton, the Ravenshore council, Catherine Ironfist, the Free Haven guild, Kriegspire). Seven title and menu images.
- **New game**: a pre-baked New Sorpigal map state (`Data/new.lod`) already holding 112 cult and infected monsters,
  apparently a developer's snapshot.

## How it plays in OpenYAMM

On the first visit to an occupied district, a plague doctor explains the outbreak in four short subtitles.
Each district gets a journal entry for the garrison. The 32 inhabited districts get a separate entry for the
infected. Map notes point to the commander and a patient, then update to surviving targets after kills and on
return. Clearing either objective pays the district's posted bounty once. New Sorpigal pays 175 gold per
objective, for example. A survivor elsewhere on the map from a random encounter never prevents liberation.

The 36 scripts cover 29 outdoor maps, Stone City, Celeste, the Pit, Goblinwatch, two Temples of Baa and the Oracle.
They place 210 fixed troops, the local militia, 188 infected and up to 12 reinforcements. Existing civilians stay in
place. Baa troops use short detection range, infected use close range, and raised corpses attack immediately.
Each infected death has a 30% chance to raise a corpse at that position after two seconds. Each patient can rise
only once. The last infected death ends the outbreak even if a corpse is about to rise.

| Where | Encounter |
|---|---|
| New Sorpigal | Below 60% health the Plague Shepherd calls up to two fallen infected. Below 30% he calls rats. |
| Goblinwatch, Castle Ironfist, Harmondale, Ravenshore | Approaching the leader starts a four-second warning. Kill that actor in time to prevent the reserves joining the garrison. |
| Temple of Baa | Every six seconds the ritualist can recall one dead follower. Each can return once. Killing the ritualist ends the rite. |
| Free Haven | The Crimson Inquisitor's two attendants sustain a projectile ward and heal him. Step inside the ward or remove the attendants. |
| Supreme Temple of Baa | The Herald fights under a ward, calls demons in two phases and retaliates when the ward breaks. |
| Oracle | A second wave arrives one second after the last of the first wave dies. The bounty waits for both waves. |

Ordinary encounters on 153 maps use 219 family substitutions in Standard and 220 in MAW. Both name columns
of each affected spawn slot change together. White Cap's friendly tower guards (group 39) draw Fire Archers
from slot 3 in Standard and slot 2 in MAW. Only MAW can use slot 3 for the hostile Baa elves.
For example New Sorpigal draws Brute Goblins and Servants of Baa. Placed actors keep their IDs. Encounter slots
needed for specific kills stay intact, including Stone City's troglodytes for Spark Burnkindle. On outdoor maps
keep airborne spawn slots airborne. The Barrow Downs retains its ghosts and uses crossbowmen in the Gog slot.
Ground melee packs there can spend considerable time seeking routes over the steep slopes.
The 28 return greetings and 19 topic texts include Ravenshore rumors, council votes, quest reminders and Seer
hints. Where generated global events embed a reply, the scenario reads its table row and leaves hand-ins to
the original handlers.

### Town garrison size

In the 32 occupied towns, each map chooses a local Baa troop type. One rule determines the size of the
additional militia in Standard and MAW. Multiply the number of eligible villagers by the current
[encounter density](MUTATORS.md#density), divide by four and round to the nearest whole soldier.
Each soldier joins a different villager. In districts without eligible villagers, the existing garrison
posts apart from the commander serve as the starting points for the same calculation.

For example, New Sorpigal has 38 eligible villagers and five fixed posts. A fresh MAW game gave these totals
before any combat, including the Plague Shepherd.

| Density | Normal | Light | Plenty | Horde | Legion |
|---|---:|---:|---:|---:|---:|
| Extra soldiers | 10 | 14 | 19 | 29 | 38 |
| Total garrison | 15 | 19 | 24 | 34 | 43 |

The script skips locations within 3,000 units of the arriving party. Soldiers need room on walkable ground
near the chosen actor. Crowding and the 1,500 actor limit can reduce the count. The original commander,
patrols, alarms, infected and four dungeon encounters keep their authored numbers.

The militia belongs to the occupation. Guards can fight it after the commander falls, and liberation waits
for the last soldier. Changing density affects new deployments and refills. Saved maps keep their actual
troops, including maps visited before militia was introduced. A liberated district never gets a new garrison.

### Hostility and friendly fire

Garrison troops and infected are hostile before the first hit. They have separate alert groups, so striking a
recruit can bring nearby troops without calling in the infected. A hit on either leaves peaceful guards alone.
Infected use human combatant records and have no peasant reputation penalty.

In 20 towns the surviving local guards can join the fight. The first garrison post is the commander.
Until that actor dies the watch stays out of the occupation. Then friendly guards within close range attack
the remaining garrison, including any reserves already deployed. Troops can retaliate. If a guard lands the
last blow the town still pays the liberation bounty once. The normal rules for kill credit apply.

While the order is active, each guard group's combat stats are capped using the local garrison. Count each
post, militia member and deployed reserve once, including casualties and the commander. Resolve their monster
types under the current map, party, ruleset and difficulty. A casualty therefore cannot make the remaining
guards stronger. The occupation sets ceilings, so a weak guard gets no boost.

- Maximum health, armor class and level are capped at the corresponding rounded averages. The level cap
  also limits spell ranks and attack accuracy against the assigned garrison.
- Both attacks are limited to 75% of the garrison's mean primary damage, with a minimum ceiling of one.
  Standard uses dice averages. MAW also caps the base damage used by its combat rules.
- Changing allegiance affects targeting immediately. The group keeps its limits until liberation. Survivors
  regain ordinary stats then, keeping the fraction of health left to the nearest hit point.

For example, New Sorpigal with MAW Free, Doom difficulty and Legion density gives the watch 101 maximum
HP during the rebellion, down from 436. A recruit has 96. Density affects the average through troop counts.

Each town names its defender groups in its own orders. The watch includes White Cap's archers and Nighon's
resident warlocks. No extra guards spawn. Quest and reputation changes still decide which guards are friendly.
Villagers, hirelings and named NPCs keep their routines. The order never targets the infected, risen corpses
or ordinary encounters, even if they use the same monster type as a soldier.

[Friendly fire](../GAME_MODES.md#friendly-fire) starts on in Standard and off in MAW. Turning it off
protects peaceful townsfolk and guards from attacks and splash damage. Baa troops and infected remain targets.
An attack that damages a peaceful guard can turn the town against you. Watch where area spells land.

### Balance and persistence

- Both Standard (MMMerge) and MAW support a party or solo hero. The normal monster and bolster tables supply
  tiers and scaling. MAW applies its own progression and difficulty. Scripted posts stay out of Nightmare's
  ordinary dungeon revival pool. Dimension runs skip the occupation deployment. See the
  [MAW tuning notes](RISE_OF_BAA_MAW.md) for starter encounters, bosses, fixed levels and measurements.
- The scenario works at default density. Ordinary encounters and random bosses use the existing systems.
  Density changes the militia count and leaves the scripted bounty alone.
  In MAW each point of map bolster adds 1% at completion, capped at triple pay and rounded to 25 gold.
- The save stores the scenario from version 228. Older saves open as Original. A co-op guest must match the
  host's scenario. The host runs the map hooks.
- QBit 123000 records the introduction. For map number N, 123500 + N starts the journal, 123000 + 2N records
  liberation and the next bit records containment. Per-map variables retain actor indices, alarm progress and
  individual resurrections. Saved map timers handle delayed actions. Completed objectives stay cleared even if
  the map repopulates or its layout changes. An unfinished objective can repopulate with the map.

## Package and extension points

[The layer](../../assets_dev/engine/layers/rise_of_baa/layer.yml) is part of the engine package. It uses the
existing ruleset table composer after permanent class layers. Table contributions use keyed cell overrides
and appended rows. The loader checks declared ID ranges against worlds, the selected ruleset and other layers.
Switching scenarios reloads the data and actor bindings before constructing the party or loading the saved map.
See [Game modes](../GAME_MODES.md).

- The three appended monster tables and `actors.yml` add 263 descriptors. The 164 fantasy combatants and 90
  infected variants use source row + 13344 to preserve A/B/C grouping. Three unrelated droids are omitted.
  Nine additional rows cover the three commanders' tiers. The 90 infected use peasant rigs with a procedural
  grey-green tint and sores, including on inspection. They rush for melee using the existing jog motion.
- `relations.yml` supplies faction awareness. `behaviors.yml` binds the three scripts under `behaviors/`.
- `evt.GetMapPeasants()` lists living, visible, peaceful villagers without NPC or quest protections.
  `evt.RulesetInfo().encounterDensity` reads the current map's spawn multiplier. The `nearActor` field
  of `evt.SummonMonstersById` requests a collision-checked spot. A failed placement returns no actor.
  The saved `BaaMilitia` count puts the militia after the fixed posts and before any reserves.
- `evt.SetGuardEnemyGroup(guardGroup, enemyGroup)` assigns one enemy group per guard group on this map.
  Zero clears the assignment. The map saves it with its relation overrides. The load hook also checks
  the commander for adventures saved before guards could join the fight.
- `encounters.txt` patches `map_stats.txt`. `quests.txt` appends journal records. `greetings.txt` and
  `dialogue.txt` patch the two NPC tables. `events/Global_Baa.lua` overrides selected replies.
- A map uses its regular program and world and ruleset overlays, followed by the scenario's `events/common.lua`
  and `events/maps/<stem>_baa.lua` when present. Posts are explicit coordinates. Native map geometry and
  generated events stay untouched. Keep post order stable because saves address posts by group and index.
- `AdventureScenario` in `RulesetOptions` selects the final layer by ID. The CLI options are
  `--ruleset mmerge:rise_of_baa` and `--ruleset maw:rise_of_baa`. New adventures use the same path for
  scenario selection in the menu, saves and network identity.

## Verification

Run the YAML files in `tests/scenarios/rise_of_baa/` with the headless scenario runner. They cover all
36 locations, event timing, save/load, layout changes, both rulesets, solo play, Doomfall, a teacher and a
transport service, Spark Burnkindle's hand-in, travel from MM9 through Xeen, and dialogue isolation.
`tests/scenarios/coop/net_rise_of_baa.yml` checks admission, the host's garrison and both parties' journals.
`density.yml` checks the five density settings, a setting change, save/load, and reserves after the militia.
`guard_balance.yml` checks the wounded guard in New Sorpigal under MAW, Doom and Legion across a reload.
`rebellion.yml` checks the gate guard, a hostile town, a reload and the bounty on Emerald Island.
`stone_guard.yml` checks indoor combat under MAW. The all-map test uses directed damage, so it checks
state transitions and placements without measuring combat difficulty. The model loader check is
`tools/heavy.sh 6 build/game/openyamm --headless-validate-actor-models --scenario rise_of_baa --all-worlds`.
