# The Mandate of the Hive: a Kreegan campaign for MM6

Status: design, 2026-12-08. Nothing here is built, and no number has been played. This folder is the complete
design for a second way to play Enroth (the MM6 world): the party are Kreegans, the devils of MM6, and they
finish what the Hive came to do.

This file holds the decisions every other chapter follows. Read it first. Short on time: read this file, then
STORY.md, then the build order in IMPLEMENTATION.md.

## Chapters

| File | What it covers |
|---|---|
| [STORY.md](STORY.md) | Main storyline, acts, the four heroes, endings |
| [CLASSES.md](CLASSES.md) | Race, the Spawn class, the two promotion paths, skills, teachers |
| [SPELLS.md](SPELLS.md) | The three Kreegan spell schools, every spell, books and vendors |
| [GRAFTS.md](GRAFTS.md) | Grafts (the implant system) instead of equipment, artifacts turned into grafts |
| [HUB.md](HUB.md) | The Hive as home: rooms, doors, NPCs, services; Sweet Water and the Supreme Temple of Baa |
| [DUNGEONS_EARLY.md](DUNGEONS_EARLY.md), [DUNGEONS_MID.md](DUNGEONS_MID.md), [DUNGEONS_LATE.md](DUNGEONS_LATE.md) | Every MM6 dungeon and region: what the Queen says on entry, the quest if any, the reward |
| [TOWNS.md](TOWNS.md) | Towns and castles: garrisons, raids, human bosses, what a fallen town becomes |
| [BATTLES.md](BATTLES.md) | Staged battles: the town bell, the Four, the crystal defence, the siege of the Hive |
| [BALANCE.md](BALANCE.md) | The final numbers: level bands, damage, hit points, prices, enemy strength |
| [IMPLEMENTATION.md](IMPLEMENTATION.md) | How it is packaged, what the engine already does, the new engine work, build order |

Who decides what: this file decides names and rules. BALANCE.md decides numbers (its section "Final numbers").
IMPLEMENTATION.md decides ids and file names. Every other chapter follows these three.

## The idea in ten lines

1. The party is one to five Kreegans hatched in the Hive at Sweet Water. Humans are the enemy.
2. The four heroes of the original game still exist and still follow the original plot. They are the rival.
3. The party works through the same dungeons as MM6, weakest first, with the purpose turned around.
4. The Hive Queen gives the quests. She speaks in the party's head, usually when they enter a dungeon.
5. Towns are never neutral. A town is a garrison to avoid, then a place to raid, then a place to take for good.
6. Kreegans wear no weapons or armour. They fight with claws, cast their own magic and grow grafts instead.
7. Every Kreegan starts as a Spawn and later chooses one of two paths: fighter or caster.
8. Teachers, spell books, grafts, healing and levelling are all at the Hive. Baa temples are smaller outposts.
9. The story ends with the heroes' assault on the Hive, fought as a staged battle at Sweet Water.
10. Gold stays the only currency. No second resource to track.

## Decisions from the user (do not change without asking)

- Scope is MM6 only, under Standard rules. MAW and solo play come later and must not be designed against.
- A Kreegan can never be neutral in a human town, walk through it peacefully or talk to anyone inside it.
- All Kreegans start as one class. They are promoted in one of two ways, chosen per character:
  a fighter path (some magic, never Master or Grandmaster) and a caster path (attack, defence and healing).
- Two or three new spell schools that only Kreegans have. This design uses three.
- The implant system is reused in place of equipment, with new implants (called grafts here) and ways to get them.
  Artifacts can be turned into grafts.
- Skills: the miscellaneous skills (Bodybuilding, Meditation, Regeneration and the like), Unarmed, Dodging, magic.
- Teachers can stand in the Hive, outdoors at Sweet Water and in the Supreme Temple of Baa. One teacher may teach
  Expert, Master and Grandmaster of a skill, to avoid travel for its own sake.
- The Queen gives quests; many are given on entering a dungeon. Not every dungeon needs a quest: some only get a
  line of dialogue.
- New Sorpigal is weak and can be cleared early. Castle Ironfist, Free Haven and Silver Cove are very hard, with
  generals and strong named humans as bosses. The other towns are in between.
- Flight must be learnable.
- Named human bosses (lords, generals, master teachers) are wanted.
- The Hive map is changed into a home with doors to quest givers, teachers and vendors.

## Fixed names and rules (every chapter uses these)

### Words

| Word | Meaning |
|---|---|
| The Hive | The Kreegan ship at Sweet Water. The party's home |
| The Queen | The Hive Queen (MM6 "Demon Queen"). Quest giver. Lives in the Hive. She has no other name |
| The Voice | The Queen speaking in the party's head, anywhere in the world |
| The Four | The four heroes of the original game: Zoltan, Roderick, Serena and Alexis |
| Baa | The Temple of Baa, the human cult that serves the Kreegans |
| Nest | A place the party owns outside the Hive: a Baa temple or a fallen town. Heals, trades, links to the Hive |
| Landing | A bare arrival point of the Hive Gate in a region the party cannot reach on foot. No services |
| Molt | A promotion |
| Graft | A piece of grown or stolen body that fills one of six sockets. The engine calls these implants |
| Trophy | What a named boss drops. The Fleshwright turns it into a unique graft |
| Vassal | A lair whose residents stop fighting the party after their leader dies or submits |
| Raid | Entering a town that still stands. The bell rings and defenders keep arriving |
| Fall | A town taken for good after its commander dies |

### The party

- Race: Kreegan. One to five characters; balance for four. The race exists only on this campaign's start card.
- Start class: **Spawn**.
- First Molt, chosen per character: **Warrior** (fighter path) or **Herald** (caster path). The choice is final.
- Second Molt, following the path: **Warlord** or **Hierarch**.
- Both Molts are granted by the Queen in her chamber after a quest.

| | Spawn | Warrior | Warlord | Herald | Hierarch |
|---|---|---|---|---|---|
| Role | Start | Claws, toughness | Claws, toughness | Spells | Spells |
| Hellfire, Brood, Void | Basic | Expert | Expert | Master | Grandmaster |
| Unarmed | Expert | Master | Grandmaster | Expert | Expert |
| Dodging | Expert | Master | Master | Expert | Expert |
| Armsmaster | Basic | Master | Grandmaster | Basic | Basic |
| Hit points | Low | High | Highest | Low | Low |
| Spell points | Low | Low | Low | High | Highest |

Dodging stops at Master because its Grandmaster rank only adds leather armour in the engine, which a Kreegan
cannot wear. The other skills and their caps are in CLASSES.md.

### The three schools

| School | Job | Examples |
|---|---|---|
| **Hellfire** | Attack | Fire and dark flame: the bolt, fireball, meteor shower and incinerate that MM6 devils cast |
| **Brood** | Defence and healing | Mend flesh, harden carapace, regrow, cure, raise the fallen, hatch small helpers |
| **Void** | Movement and control | Soar (flight), short blink, gate to the Hive and to nests, shroud (unseen), fear, dominate, sight |

- The first school was called Inferno in the first draft. Inferno is already a Fire spell, so the school is Hellfire.
- Each school has 11 spells: places 1–4 need Basic, 5–7 Expert, 8–10 Master, 11 Grandmaster.
- The flight spell is **Soar**, a Void spell that needs Expert, so both paths can cast it. It carries the whole
  party and works outdoors only. (The name Flight already belongs to the dragon ability.)
- Spells are learned from books bought at the Hive, as in MM6. No human guild sells them.
- A Kreegan spell never shares its name with an existing spell.

### Body instead of equipment

- A Kreegan cannot use weapons, shields, armour, helmets, belts, boots, cloaks, bows or gauntlets.
- A Kreegan can wear rings and an amulet. Ordinary MM6 rings and amulets stay useful loot.
- Six graft sockets replace the rest, one per kind: **Talons** (claw damage), **Carapace** (armour class),
  **Sinew** (body statistics), **Ganglion** (mind statistics and spell points), **Gland** (resistances),
  **Crown** (special powers).
- Graft tiers are named **Soft**, **Hardened**, **Elder**, **Royal**. A reward is written `Graft: Elder Carapace`.
- The claws are the weapon. The fitted Talons give the damage dice, the Unarmed skill adds to them, and a claw
  recovers as fast as a one-handed sword (CLASSES.md has the rule, BALANCE.md the numbers).
- A graft grows once after enough kills. Grafts are fitted and swapped like any item, anywhere.
- Grafting (the engine's skill 48, Implants) has levels but no ranks. Every Spawn hatches with Grafting 1,
  Soft Talons and Soft Carapace.
- Everything else the party finds is sold to the Renderer for gold.
- Artifacts and trophies are turned into unique grafts by the Fleshwright for a fee. An artifact can be sold
  instead. A graft the Queen gives as a quest reward is ready to fit and costs nothing.

### Who does what at home

Chapters refer to these people by title. [HUB.md](HUB.md) gives them personal names, rooms and looks.

| Title | Where | Does |
|---|---|---|
| The Queen | Hive | Quests, Molts, rewards |
| Pit Warden | Hive | Training (levelling) |
| Talonmaster | Hive | Teaches the body skills: Unarmed, Dodging, Bodybuilding and the like |
| Flamekeeper | Hive | Teaches Hellfire |
| Broodwarden | Hive | Teaches Brood; heals at the Brood Pool |
| Voidseer | Hive | Teaches Void; tends the Hive Gate |
| Fleshwright | Hive | Sells grafts, turns artifacts and trophies into grafts |
| Keeper of Whispers | Hive | Sells spell books |
| Renderer | Hive | Buys everything the party finds; sells food and a few plain potions |
| Lorekeeper | Sweet Water, outdoors | Teaches the mind skills: Meditation, Learning, Perception and the like |
| Baa tutors | Supreme Temple of Baa | Teach what humans know: Merchant, Identify Item, Disarm Trap, Alchemy and the like |
| Baa quartermaster | Supreme Temple of Baa | Trades with the human world for the party: reagents, bottles, rings |

One teacher teaches a skill and every rank of it. In the engine this is one new kind of topic, "teach the next
rank". Nobody else sells the skill.

### Services, all by ordinary means

- Levelling is training, as in MM6, at the Hive (no level limit) and at nests (limited).
- Skills are taught by the named teachers for gold.
- Healing and raising the dead are at the Brood Pool in the Hive and at nests.
- Human temples, shops, guilds, inns, banks, stables and ships do not serve the party.
- Kreegans eat. Food is bought from the Renderer and at nests.
- A party that dies wakes at the Hive and keeps its gold.

### Travel

- On foot between regions that share an edge, as in MM6.
- **The Hive Gate**, a ring in the Hive tended by the Voidseer, and the Void spell of the same name. It goes
  from the Hive to any nest or landing the party has opened, and back. It is free.
- Soar, the flight spell (Void, Expert).
- No stables and no ships. Regions that cannot be walked to (the Misty Islands, the Eel Infested Waters) get a
  landing. So does the Devil Outpost in Kriegspire, which is the Hive's own post, and the Arena.
- The Supreme Temple of Baa is reached by the Gate, straight into the temple, from the first Molt onward. The
  party does not have to cross Hermit's Isle, whose titans are far above its level.
- The Free Haven Sewer is entered through the cult's tunnel from the Supreme Temple of Baa. Its other exits come up
  inside houses in Free Haven and start a raid from inside the walls.

### Towns

- Every town has a garrison. Entering rings the bell: defenders arrive in waves until the party leaves, the
  commander dies or the town's reserve of waves is spent. The reserve refills over the next days.
- Defenders who arrive with the bell give no experience and drop nothing. The garrison and the bosses do.
- The bell does not ring while the party is under Shroud. Shroud ends on the first attack or spell.
- Every human house is barred. During a raid a house can be broken into once, for loot or for an objective.
- A town falls when its commander (and for the hard towns, each of its generals) is dead. Generals stay dead.
- A council lord's company marches at the siege if the Four won him. The Four win a lord when the party loses
  his counter-quest, or at the latest when the act of that quest ends. A lord who dies before that is denied: a
  dead lord cannot be won. A lord the Four won first has already sent his company, and killing him later does not
  call it back.
- Commanders, generals and the bosses listed in GRAFTS.md drop a trophy. Other named humans drop a ring or an amulet.
- A fallen town has no free humans left. Baa's followers and Devil Workers move in and it becomes a nest.
- Difficulty: New Sorpigal easy and early. Castle Ironfist, Free Haven and Silver Cove very hard. Others between.

### Friends and enemies

- Friendly: Kreegans; Baa's own people (clerics, followers, and the named Baa men of the story).
- Hostile: every other human, and every wild monster, unless a dungeon entry makes its lair a vassal.
- Thieves, mercenaries and monks are not Baa's. They are hostile.
- A vassal lair is safe to walk through. Vassals do not fight in the party's battles.
- When the Prince of Thieves submits, every Shadow Guild lair follows him.
- The Silver Helm Stronghold is not a nest, even with Gerrard Blackames on Baa's side.
- No nest can be lost once it is opened.
- A Baa temple becomes a nest, and its Gate ring opens, when its quest ends. The first visit is on foot.
- Named bosses and the Four cannot be dominated, and Hold stops them for only a few seconds (the engine's rule
  for bosses; BALANCE.md).

### Quests

- The Voice gives a quest or a remark when the party enters a dungeon or a region.
- Experience is given at once when the objective is done. Gold, grafts and other rewards wait in the Queen's chamber.
- Three kinds of dungeon: **story** (part of the main line), **directive** (a side quest from the Queen),
  **remark** (a line of dialogue, no objective).
- A quest may have a time limit only if failing it loses just the reward and what the Four gain from it.
- Talking with choices happens only in the Hive, in Baa temples, and with the leader of a lair who can become a
  vassal. Never with anyone in a town. Enemies may shout a line in a fight. Two others talk, and neither is a
  townsman: the Oracle's machine, and Archibald once his statue is reached.
- The Four are fought only at the four meetings in BATTLES.md. Elsewhere the party finds only their traces.
- Every act begins at one event the game can check. STORY.md, "What starts each act", lists them; shops, books,
  landings and quests that say "from Act 3" mean that event.
- A Molt task is given by the Voice; the Molt is granted in the Queen's chamber.
- A Molt is never lost: if a Molt quest goes wrong, the Queen still grants the Molt and only the extra reward is gone.
- The obelisks, shrines, fountains and other wilderness finds of MM6 work as they always did.

### How the Queen talks

Short sentences. She says "we" for the Hive and "you" for the party. She is cold, patient and practical, never
theatrical. She does not shout, joke or explain twice. She calls humans "the soft ones" and the party "little ones"
only while they are Spawn. She values metal, heat, flesh and time. Examples of the register:

- "Goblins. They killed a servant of ours and kept what he carried. Take it back."
- "This place was ours before the spiders. Clean it."
- "The soft ones pray here to a sun. Leave nothing that can pray."
- "You are late. The Four have been and gone. Learn from what they left alive."
- "Nothing here feeds us. Pass through."

Baa cultists speak like frightened, eager servants. Human enemies speak plainly and are not caricatures: they are
defending their homes.

### Packaging, in three lines

The campaign is its own world package, `assets_dev/worlds/kreegan/`, with its own start card, id ranges and its
own copies of the MM6 map rows named `kg_` plus the MM6 stem (`kg_hive`, `kg_oute3`). A normal MM6 game never
loads them, and the package works under any ruleset. Chapters write the MM6 stem (`oute3`) and mean the copy.

## Decisions the lead made that the user may want to change

These were open after the first draft. Each was settled so the chapters agree; none came from the user.

1. The first school is named Hellfire, not Inferno.
2. Gauntlets are forbidden, like every other piece of armour.
3. Grafting has no ranks and no teacher. Its level raises what grafts give.
4. A Spawn learns only Basic magic. Expert books are sold from Act 2, Master and Grandmaster books from Act 3.
   A Grandmaster book needs a Hierarch to read it, so in practice it waits for the second Molt.
5. A party of fighters only has no spell that raises the dead (it is a Master spell of Brood). It uses the Brood
   Pool.
6. The party keeps its gold on death. MM6 takes it.
7. Kreegans need food.
8. Alchemy is a Kreegan skill; the Baa quartermaster sells what it needs.
9. Wave defenders give no experience and no loot, so a raid cannot be farmed.
10. Vassals do not fight at the siege, and no nest can be lost.
11. The Four cannot be killed before the last act: Falagar pulls them out.
12. Castle Ironfist does not have to fall for the story. One of its generals carries the key to the King's Library,
    so at least one raid there is required.
13. If the Four reach the Hive's heart with neither the blasters nor the Ritual of the Void, they destroy the
    reactor in despair and the world ends.
14. Play continues after victory.
15. Monsters from MM7 and MM8 may be used as human defenders where a 3D model exists.
16. Baa's own temple houses inside standing towns still open to the party during a raid, for healing and one line
    from the cleric. Nothing else in a town ever talks to the party.
17. Gerrard Blackames and his inner circle of the Silver Helms are Baa's own and friendly; the rest of the order
    is not.
18. Each of the Four leaves a trophy at Victory.
19. The siege begins when the party tells the Queen it is ready ("Let them come"), not on a clock.
20. A council lord killed before the Four have won him is denied. One they won first still sends his company.

## Rules for writing the chapters

- Plain English, short sections, tables for lists. Define a term once, then keep using the same word.
- Start each chapter with a summary of at most eight lines.
- When a chapter says the engine already does something, give the file path. Do not guess.
- Mark every piece of new engine work with **New work (S/M/L)**: S is about a day, M about a week, L more.
- Prefer what exists (house types, training halls, shops, spell mechanics, the implant system, scripts) over a
  new mechanic. A new mechanic needs a reason.
- Use MM6 map file stems from `assets_dev/engine/data_tables/map_stats.txt` (for example `oute3` New Sorpigal).
- Numbers come from BALANCE.md, section "Final numbers". Ids and file names come from IMPLEMENTATION.md.
- A chapter ends with "Open questions" only for things that are still undecided. Answered questions are removed.
