# Mutators: difficulty, density and bosses (from Doomfall)

Implemented 2026-12-12. Open **New Game → Doomfall** at the continent selection screen. The settings follow the
party if you switch rulesets before starting. They apply to party and solo games under Standard MMMerge and MAW,
including MM6, MM7, MM8, MM9, Xeen and Hesper. The Load screen shows the choices for future encounters.

## Changing an existing game

Pause and open **Settings → Gameplay → Doomfall**. Adjust any slider in either direction, choose **Done**, then
**Apply**. Save the game to keep the new settings. **Defaults** restores normal difficulty, normal density,
native boss rules and density scaling. Co-op, MAW Nightmare and challenge games show the controls read-only.

New settings take effect the first time you enter a map or when it repopulates. The panel shows the current map's
settings below the sliders. Already visited maps keep their monsters, remaining health, boss powers and reward
rates until they refill, including across saves. Changing a slider never triggers a refill.

The console command `ruleset doomfall` lists both sets. For example, `ruleset doomfall df_brutal:density_plenty`
changes two sliders, `ruleset doomfall bosses_rare` changes just one, and `ruleset doomfall reset` restores defaults.
Use `full_rewards` or `scaled_rewards` for the reward switch. The menu and console share the same restrictions.

## What Doomfall does (source behaviour)

Read from Doomfall 5.4's Lua (`Scripts/General/zzzzHOTN-DifficultySettings.lua`, `zzzHOTN-PseudoSpawnMonster.lua`,
`zzzHOTN-PseudoSpawnBoss.lua`, `zzzHOTN-BOSS.lua`, `Scripts/HOTN_Boss/*.lua`; local copy in `reference/hotn_mods/`).

| Slider | Levels | Effect |
|---|---|---|
| Difficulty | 12: Piece of Cake, Very Easy, Easy, Vanilla, Hard, Hell, Doom, Nightmare, Cataclysm, Extinction, Annihilation, Doomfall | Monster HP x0.25 to x4 (bosses x0.5 to x7). From Hard up, damage gets a flat bonus of +3 to +245 chosen by the **map's average monster level**, and speed x1.03 to x1.3. No change to AC, resistances, spells, experience or gold. Applied after load by a tick scanner, so it stacks with MMMerge's Bolster (which Doomfall turns off by default) |
| Density | 9: Vanilla, Light, Plenty, Abundant, Horde, Legion, Swarm, Overrun, Flood | Clones live monsters in pairs within 96 units of an anchor (tier odds 50/35/15 %) up to a share of the 1500-monster limit: Light adds 75, Flood up to about 1200; small maps get a quarter to half. A hand-written allow-list per map (about 150 maps) names which families may be cloned. Once per map, rolled again when the map refills. Experience x1.0 to x0.1 and gold x1.0 to x0.3 on every monster of the map (a toggle, on by default) |
| Bosses | 0-8 | Per map, by population, capped at 50. A boss is the C tier of a common family; 85 % get one of 51 weighted affixes, 15 % an elite combo of 2-4 affixes with HP x1.25 or x1.5. Name "<Affix> <Monster>", drawn x1.25 (a memory hook), gold dice x3, no extra experience or loot, not synced in co-op |

Also in its menu: auto-repair (a party member with the Repair skill fixes one broken item every 2 game minutes) and
friendly-fire protection (party damage to non-hostile monsters is 0).

Known weaknesses we do not copy:

- Cloning at load puts monsters in doors, water and walls. MAW's design rejected it for that reason
  (`docs/maw/MM9_BALANCE_DESIGN.md`, around line 140).
- Damage by the map's average level makes a rat on a high-level map hit like its neighbours.
- Seven affixes are stubs or switched off, one is missing, several have bugs (double-counted Bleeder damage, a 90°
  knockback, two affixes sharing one state).
- Bosses are not synced in co-op; difficulty refills a monster's HP when it re-applies.

## Native implementation

The independent settings live in `RulesetOptions::doomfall`. Save version 225 stores them in the summary.
Earlier saves keep Normal difficulty, Normal density, Off for bosses and the reward adjustment enabled.
Save version 229 stores the four options on each map snapshot as well. Older maps inherit the save's choices.
The loader checks the layout with the saved density before switching to new settings on a refill.
MAW’s own difficulty can still change when its rules allow it. Co-op requires matching Doomfall options. The host rolls the
monsters, including bosses. Replicas receive their facts, while Leecher and Shadow measure each player’s distance.

For scenarios use a scalar such as `ruleset: "standard:df_brutal:density_plenty:bosses_some"` or
`ruleset: "maw:hell:horizontal:df_easy:density_horde:bosses_many:full_rewards"`. The command line uses
`--ruleset mmerge:df_brutal:density_plenty:bosses_some` for Standard. The ids and factors used by the UI and game
are in `game/content/RulesetOptions.cpp`.

### Difficulty

`MonsterRules::resolveMonster` applies these factors after the ruleset resolves the monster. A reload or a change
to MAW difficulty resolves the original stats again. The attack multiplier scales the average die and the bonus.
MAW also uses its own attack values and computes damage for player-school spells directly. The inspect panel uses
the same numbers. The extra HP stays out of Standard bolster rewards and MAW’s kill XP calculation.

| Level | HP | Damage (dice and bonus) | Speed | Spell skill | Kill XP bonus | Loot upgrade chance |
|---|---|---|---|---|---|---|
| Very Easy | x0.5 | x0.6 | x1.0 | x0.75 | — | — |
| Easy | x0.75 | x0.8 | x1.0 | x0.9 | — | — |
| Normal | x1.0 | x1.0 | x1.0 | x1.0 | — | — |
| Hard | x1.5 | x1.25 | x1.05 | x1.1 | +10% | 25% |
| Brutal | x2.0 | x1.5 | x1.1 | x1.2 | +20% | 50% |
| Nightmare | x3.0 | x1.8 | x1.15 | x1.3 | +35% | 75% |
| Doom | x4.0 | x2.2 | x1.2 | x1.4 | +50% | 100% |

The kill XP bonus multiplies the usual award after MAW’s cap and stacks with the density adjustment.
For example, Doom with Horde and density scaling on pays 60% XP and 40% gold per kill. Turning scaling off
gives 150% XP and 100% gold. Quest XP stays unchanged.

When a monster or boss drops a random item, an upgrade raises its treasure grade by one. For drops already
at grade six, an upgrade raises Standard’s rare-item roll from 5% to 10% where allowed, or adds one tier to
MAW’s enchantment and rarity roll. The monster’s drop level and the item drop chance stay the same.
Ordinary devils in Standard’s Hive give bonus XP but have no random item roll. Chests, fixed drops, crafting
materials and shops keep their usual rules. Previously rolled items, including those seen with Telepathy, stay put.

### Density

| Level | Spawn-point factor | Reserve factor |
|---|---|---|
| Normal | x1 | 1.0 |
| Light | x1.5 | 1.25 |
| Plenty | x2 | 1.5 |
| Horde | x3 | 2.0 |
| Legion | x4 | 2.5 |

These are upper targets. On maps with precomputed reserves (MM9 and Xeen dungeons), Standard reads only the
`pack_reserve` from the engine’s MAW scene file. MAW multiplies its own density by the reserve factor. A map
can run out of checked positions before the requested level, so Horde and Legion may give the same population.

Elsewhere, during the initial fill, the world checks candidate positions near eligible hostile groups using its
collision checks. A successful placement creates a fresh monster of the same type. This keeps the original actor
indices and avoids copying a quest item, NPC identity or script state. Monsters that never walk grow only from spawn
points (the Tularean Forest's Treants), not where the map places one (turrets). Monsters that the map's load script
makes hostile, as it does those Treants until their quest is solved, get their packs right after it. The runtime stops
adding monsters at 1,500. Tight spaces can produce fewer. Refills repeat placement. Saved maps keep their actors and
the density is part of the layout identity. Summons during play do not grow the pack.

With **Scale XP and gold with density** on, the selected level gives 100%, 75%, 55%, 40% or 30% of normal
kill XP and rolled monster gold respectively. This depends on the selected level, even on a sparse map.
Quest rewards, chest gold and the proceeds of MAW’s loot filter keep their own rules. `full_rewards` turns off
the adjustment.

### Bosses

**Off** leaves each ruleset’s native boss selection alone. Rare, Some, Many and Swarm use one boss per 200, 120,
60 or 30 eligible hostiles, rounded up, with at least five candidates and a cap of 20 before MAW map modifiers.
Under MAW this replaces the normal frequency and also works on Easy and Normal. The rules prefer C-tier monsters,
then choose among the remaining eligible rows. Scripted actors, named NPCs, quest targets and protected actors
stay out of the draw.

MAW keeps its own 18 regular powers and the Broodlord, Broodling and Omnipotent special bosses
(`game/rules/BossAffixes.cpp`, `BossRuntime.cpp`). Standard rolls only Doomfall’s powers (below); a boss saved in an
older Standard game keeps the MAW power it had until its map refills. `ActorRulesetFacts` keeps the affix, hidden
Cryptic power, rolled multipliers and a limited power’s uses in saves and replicas.
The name, skull, available affix icons and draw scale are shared. Standard keeps its own combat and progression,
with double kill XP, triple gold dice and a guaranteed equipment roll one tier above the map, capped at six.
MAW keeps its own level, damage, loot and challenge rules.

### Standard’s boss powers

The 43 working affixes of Doomfall 5.4 and its 12 elite combinations, rebuilt in `game/rules/DoomfallAffixes.cpp`
(rolls, blows, wards) and `DoomfallBossRuntime.cpp` (auras and timed powers). 15 % of the bosses are elites, each as
likely; the others draw one power, Stinky a tenth as often. The affixes the mod switches off (Adamantite, Chieftain,
Pain Diffuser, Shell Guardian, Veilmaster, Woundweaver, Wrath Animator) are left out. Forced ids (`boss_affix`) are
the `DoomfallAffix` values, 64 up, elites 128 up.

| Kind | Powers |
| --- | --- |
| A blow’s condition | Enfeebler weak, Morpheus asleep, Terror afraid, Brewmaster drunk, Horror insane, Venomous severe poison, Plagueborn severe disease; at 50 % Paralyser, Petrifier, Voodoo (zombie) |
| Harder blows | Bleeder +10 % of the victim’s full health; Smasher 33 % for three times; Berserker up to 2.5 times and 1.25 times faster below 30 % health; Punisher eradicates a member at 30 % health or less (physical) |
| Draining blows | Lifedrinker heals 7 %; Mana Vampire empties spell points; Souldrinker ages by a year |
| Wards | Thorn and Reflecting return physical or other damage; Stormshell takes physical alone; Diamondskin takes 2.2 × level^1.05 less physical, at least 45 %; Elusive parries 33 % |
| Moves the party | Puller, Ironram (away), Skyshaker (up), Swapper (50 %, and shuffles up to three pairs of monsters) |
| Auras | Shadow ends light and Wizard Eye, Watcher Invisibility, Grounder Fly, Demoralizer Bless and Heroism; Leecher and Mana Leecher drain; Mudguard halves the party’s speed; Immolator burns 10 % every 10 s; Stinky sickens |
| On its own | Regenerating 2 % a second, less by level; Healer 25 % (six times) or a boss near it 30 %, every 25 s; Survivor whole again once, 10 s after falling to 30 %; Clayey buds at 80/60/40/20 % and five at death; Blinker every 5 s in front, Void Stalker every 3 s behind with a stab; Summoner; Swift |

Where this differs from the mod:

- Its cooldowns are written in seconds but count game seconds, 30 to a real one, so most of them hardly exist. The
  cooldowns here are the written numbers in real seconds. Blinker and Void Stalker keep the pace they have in play
  (150 and 90 game seconds), and so do the leeches.
- Regenerating would restore 15 % a real second in the mod; here 2 %.
- A Void Stalker’s stab is twice its blow’s average; the mod’s 24 × level kills any Standard character.
- Bleeder counts once (the mod adds it twice), Ironram throws straight away from the boss (the mod is 90° off) and
  Plagueborn gives disease (the mod poisons).
- A Clayey’s buds are worth their normal experience (the mod: 60 %).

### Checks

- `tests/DoomfallAffixTests.cpp` covers the rolls, every blow, ward, aura and timed power.

- `tests/scenarios/rulesets/doomfall_mutators.yml` covers changing existing games, old populations, saves and refills.

- `tests/scenarios/rulesets/doomfall.yml` covers both rulesets, HP, changes in MAW difficulty, loading and defaults.
- `doomfall_hive.yml` checks the Hive’s Devil Master and MAW’s capped kill XP with and without Doom.
- `doomfall_bosses.yml` and `doomfall_world_bosses.yml` exercise both rulesets’ powers, hatching and world-specific monsters.
- `doomfall_density.yml` covers all six worlds, both rulesets and a save across a new game.
- `tests/scenarios/coop/net_doomfall.yml` checks mismatched settings, a matching guest, health, boss identity and a Leecher’s reach.
- Unit and runtime cases matching `*Doomfall*` cover selection, scaling, rewards, placement and party creation.
