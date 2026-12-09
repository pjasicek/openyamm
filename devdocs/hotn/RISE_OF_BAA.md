# Rise of Baa: the occupation and the plague

Status (2026-12-08): design. Part of [the HotN project](README.md), phase H3. Models: [MODELS_3D.md](MODELS_3D.md).

An optional content layer chosen at party creation: the Cult of Baa has seized power on all three continents, its
soldiers hold the towns, and a plague it made turns peasants into infected and the dead into zombies. The normal
MMMerge campaign, maps, quests and endings stay as they are.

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

## Our design

### Package

A content layer `rise_of_baa` (`assets_dev/engine/layers/rise_of_baa/layer.yml`, mechanism in [README](README.md)):

```
layers/rise_of_baa/
  layer.yml                       id ranges, tables, overlays, scripts, models
  tables/monster_data.append.txt  the families, ids 14000+, A/B/C tiers
  tables/*.append.txt             hostility, monster kinds, portraits (as the rulesets' patch formats)
  tables/map_stats.override.txt   encounter families swapped per map (the occupation of spawn points)
  tables/npc_text.override.txt    the rewritten dialogue
  maps/<world>/<stem>_zz_baa.scene.yml   garrisons and infected, authored per map
  events/Global_RiseOfBaa.lua     intro, plague rules, clearance rewards
  models/actors.yml               bindings to engine or world models with Baa tiers
```

It works without the density mutator: the occupation is authored, not cloned. The mutator's density still multiplies
it when chosen.

### Bestiary

Our own families in ids 14000-14999, each one family with A/B/C tiers sharing one model (Rise of Baa gives every tier
its own sprite set; we use tiers and colour ramps). Looks follow Maestro's art (README, "Rights"; MODELS_3D.md);
names may follow Rise of Baa ("Plague Rat", "Templar of Baa"); stats, texts and behaviour are ours, balanced against
the world's tiers.

| Group | Families (first wave in bold) |
|---|---|
| Cult | **Acolyte / Devotee / Apostle of Baa**, **Prophet of Baa**, **Archpriest of Baa** (boss), **Monk / Penitent / Flagellant of Baa** |
| Soldiers | **Recruit / Footman / Militia**, **Soldier / Guard / Lieutenant of Baa**, **Crossbowman / Veteran / Marksman of Baa**, **Swordsman / Templar / Crusader of Baa**, Veteran / Zealot / Executioner of Baa |
| Plague | **Infected peasants** (every peasant model, see below), **Infected Dead / Putrid Walker / Plague Zombie**, **Plague / Rotting / Pestbringer Ghoul**, **Blackfang / Blood / Plague Rat**, **Night / Blood / Plague Bat** |
| Corrupted | **Brute / Raider Goblin**, Wolf Raider, Corrupted Elf (3), Corrupted Druid (3), Dwarf Brute / Raider / Warleader, Outlaw / Cutthroat / Master Assassin, trolls, troglodytes, skeleton knights, vampires, wraiths, witches |
| Demons | **Imp**, **Horned Demon**, **Pit Fiend / Pit Lord**, **Hell Hound / Cerberus**, Magog King, **Archdevil** (boss), Archdevil Executioner |
| Beasts and powers | spiders, serpentflies, griffins, harpies, rocs, manticores, hydras, drakes, dragons, gorgons, djinn, titans, eyes, elementals, fallen and corrupted angels |

Dropped: B1 Battle Droid, B2 Super Battle Droid, Droideka (Star Wars). If a machine enemy is wanted, a "Baa war
automaton" tier on the MM6/MM7 robot models.

### Occupation

- **Garrisons**: per town map a scene overlay places Baa soldiers at gates, squares and temples, and cultists at the
  shrines, on ground the Map Studio's checks accept. This replaces `spawnbaa.lua`'s "a guard next to every
  townsperson", which crowds doorways and shop fronts. Order of work: the MM6 towns first (New Sorpigal, Castle
  Ironfist, Free Haven, Mist, Silver Cove, Bootleg Bay, Darkmoor, Kriegspire, Blackshire, White Cap, Frozen Highlands,
  Paradise Valley, Hermit's Isle, Eel Infested Waters, Dragonsand, Sweet Water), then MM7 and MM8 towns.
- **Spawn points**: `map_stats.txt` encounter families swapped per map in the layer's override (the same idea as Rise
  of Baa's 190-map table, as data). Placed monsters are never repurposed, so dungeons and quests keep their foes.
- **Town services**: guards of Baa are hostile to the party; townspeople are not. Shops, temples and quests keep
  working. Whether a town can be "liberated" (garrison cleared, a qbit set, a text change) is an open question for the
  user (below).

### The plague

- **Infected peasants**: each peasant family gets an infected twin row (ids in the layer's range) that uses the same
  peasant model with an "infected" tier: skin ramp to grey-green, clothes darkened, and the actor colour overlay for
  sores (MODELS_3D.md). Overlays add infected beside peasants on outdoor town maps (Rise of Baa: two per peasant). They
  are hostile and wander; friendly-fire protection never covers them.
- **The dead rise**: an actor script on the infected families (`devdocs/ACTOR_SCRIPTING_INVESTIGATION.md`): on death,
  30 % a plague zombie of the map's tier rises where it fell after two seconds, with a rising clip.
- **Clearance**: when the last infected of a map dies, a reward and a line from the plague NPC, once per map, recorded
  in a qbit of the layer (123000+). The amount scales with the map's level instead of a flat 5,000.
- **Our addition, optional**: an infection counter per region that grows while its maps stay uncleared and adds
  infected at the next refill. Decide after the first wave plays.

### Story and text

- **Intro**: at a new game, a speech from a plague-doctor NPC in the starting town (a new NPC in the layer, not the
  Ogre Peasant).
- **Dialogue**: the about 42 rewritten records become rows in the layer's text override, written by us to the same
  effect; new lines go through table localisation (`devdocs/LOCALIZATION.md`).
- **Title and menu art**: none; the layer shows its name on the Rules panel and the Load badge only.
- **New game**: no pre-baked map state; the starting town's overlay places its garrison and infected.

### Kreegan campaign overlap

The Kreegan design ([devdocs/kreegan/](../kreegan/README.md)) uses Baa priests as allies and plans to roll "Baa's
people" on fallen maps (its item E27). The cult families of this layer (models, rows, clips) are made once and used by
both, from the engine's model folder.

## Work items

| # | Item | Size | Notes |
|---|---|---|---|
| B1 | Layer mechanism (shared with the class pack) | M | README, H0 |
| B2 | Bestiary rows, hostility, kinds, portraits for the first wave | M | ids 14000+ |
| B3 | Models of the first wave | L | MODELS_3D.md |
| B4 | Garrison overlays for the 16 MM6 towns | M | Map Studio checks |
| B5 | Spawn-point family swaps for MM6 | S | `map_stats.override.txt` |
| B6 | Infected twins, overlays, the infected tier and overlay | M | actor colour overlay (MUTATORS M10) |
| B7 | Rising dead actor script; clearance rewards and qbits | S | actor scripting, `MonsterKilled` (fires indoors only today: make it fire outdoors, CLASSES item C10) |
| B8 | Intro NPC, dialogue overrides, translations | M | |
| B9 | MM7 and MM8 towns and spawn points | L | second wave |

## Tests

- A new game with the layer: New Sorpigal holds its garrison and infected; shops and quests still work; the clearance
  reward fires once and survives save/load.
- The same new game without the layer: identical to today (actor counts, texts).
- Rising dead: a scenario kills infected until one rises (seeded).
- Co-op: a guest joining a layer game sees the same garrison; a guest without the layer is refused at admission.
