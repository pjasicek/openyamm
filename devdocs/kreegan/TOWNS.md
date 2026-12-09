# Towns and castles

Status: design, third pass, 2026-12-08. Nothing here is built. [README.md](README.md) decides the rules,
[BALANCE.md](BALANCE.md) ("Final numbers") the numbers and [BATTLES.md](BATTLES.md) how the bell runs. This chapter
gives each town its people, places and objectives.

## Summary

- Every settlement of Enroth is an enemy post: a bell zone, a standing garrison and a commander. Eleven can fall.
- The bell rings unless the party is under Shroud. Waves come until the reserve is spent; they pay nothing.
- Every human door is barred. In a raid a door breaks once, for loot or for an objective.
- New Sorpigal is the lesson. Castle Ironfist, Free Haven and Silver Cove have generals, who stay dead.
- A fallen town has no free humans left. It becomes a nest, and no nest can be lost.
- Fleise's counter, "The price of horses": break five of the nine stables before Act 3 ends.
- Two story scenes are here: the circus (Prince Nicolai, the second meeting with the Four) and Archibald's library.
- Nearly all of it is scripts and data. New engine work is listed near the end.

## Rules for every town

### Never neutral

What the data does today:

- The MM6 defender families are hostile to the party in `assets_dev/engine/data_tables/hostile.txt`
  (`MonsterTable::isHostileToParty`, `game/tables/MonsterTable.cpp`). Guards are peaceful only because each MM6
  town script clears the bit on load, for example `evt.SetMonGroupBit(55, MonsterBits.Hostile, 0)` in
  `assets_dev/worlds/mm6/events/maps/oute3_1.lua`. The guard groups are 55, 38 (`oute2`) and 39 (`outc1`, `outb2`).
- `applyReputationGuardHostility` in `game/gameplay/ReputationRuntime.cpp` makes groups 38 and 55 peaceful again
  whenever reputation changes while it is 20 or less. Killing a peasant changes it.
- Peasants are 0 in the table and have the Wimp AI type, which always flees
  (`GameplayActorService::shouldFleeForAiType`, `game/gameplay/GameplayActorService.cpp`).
- The MM7 and MM8 human families are 0 toward the party.

The campaign's maps are copies with their own scripts (`kg_oute3` and so on), so nothing there calms the guards.
Friend and foe is declared once for every `kg_` map in the campaign's common script. It is not in `relations.yml`
and cannot depend on a quest bit (IMPLEMENTATION.md, "Friend and foe: one mechanism"). What changes in play uses
`evt.SetMonGroupBit` and `evt.SetMonsterRelation`. On load a town's script:

1. moves the placed guards into a campaign group (`evt.ChangeGroupToGroup`) and sets it hostile
   (`evt.SetMonGroupBit`), out of the reputation code's reach;
2. sets the peasant group (85) hostile: a hostile Wimp runs from the party, so nobody stands and watches;
3. summons the garrison (`evt.SummonMonstersById`, with `hostile = true` for MM7 and MM8 families).

### The raid

- Each town has a **bell zone**, a circle around its houses. Outside it the map is ordinary wilderness: the party
  can cross `outd3` to the Temple of Baa (`6t1`) in Act 1 without waking Castle Ironfist.
- The bell rings when the party is inside the zone and not under Shroud. A shrouded party walks the streets
  unseen. The bell rings when Shroud ends inside the zone: at the first attack or spell, a broken door included,
  or when the spell runs out.
- The **standing garrison** is at its posts. It gives experience and loot the first time it is killed. It is whole
  again the next day and from then on gives nothing.
- **Waves** of `wave` defenders arrive every `every` seconds while fewer than `alive` wave defenders live, at the
  **muster point** BATTLES.md's helper picks by its distance from the party. They give no experience, no loot and
  no graft growth.
- A raid has a **reserve** of waves: 6 in easy, low and medium towns, 8 in hard towns, 12 in very hard ones. When
  it is spent no more come, and the commander still stands. The reserve refills over the next days (BATTLES.md).
- The bell also stops when the party has been outside the zone for 60 seconds, leaves the map or dies, and for
  good at the fall.
- Named humans stay dead: a general or elite killed in one raid is gone in the next. This is how the hard towns
  are worn down.

| Town | Zone (x, y, radius) | Muster points (x, y) | Standing garrison | `wave` | `every` | `alive` | Reserve |
|---|---|---|---|---|---|---|---|
| New Sorpigal | -9900, -6200, 6000 | Town Hall -11240, -6536; Training Grounds -13944, -6952 | 5 placed Guards, 1 militia squad | 4 | 60 s | 10 | 6 |
| Bootleg Bay | -10800, -11700, 4500 | The Goblin's Tooth -10208, -10960; Training-by-the-Sea -11568, -9104 | 2 militia squads of sailors | 4 | 60 s | 10 | 6 |
| Mist | 1900, -13800, 5500 | Town Hall 5184, -15032; Island Testing Center 4488, -12896 | 4 placed Sorcerers, 1 mages, 1 town guard | 5 | 50 s | 14 | 6 |
| Darkmoor | -19000, 13300, 6000 | The Haunt -20296, 12928; Blunt Trauma Weapons -18560, 9600 | 5 placed Apprentice Mages, 2 town guard | 5 | 50 s | 12 | 6 |
| Kriegspire | 6500, -17300, 4000 | Lone Tree Training 7392, -16144; The Broken Promise 4704, -16128 | 2 knights | 4 | 60 s | 8 | 6 |
| White Cap | -7500, 15800, 5000 | Riverside Academy -9928, 18192; The Frosty Tankard -4480, 16128 | 2 knights, 1 mages, the castles' Fire Archers | 6 | 45 s | 16 | 8 |
| Blackshire | -14200, 11100, 7500 | Wolf's Den -17696, 13120; Blackshire Temple -16744, 6944 | 8 placed, 2 knights | 6 | 45 s | 16 | 8 |
| Silver Cove | 11300, -9700, 7500 | Town Hall 14264, -9208; Abdul's training centre 7928, -9612 | 7 placed Magicians, 3 mages, 2 knights | 7 | 40 s | 20 | 12 |
| Paradise Valley | -5200, 3200, 3000 | The Sparring Ground -4000, 3888 | 2 royal guard | 5 | 45 s | 12 | 6 |
| Free Haven | 5000, 9500, 10000 | Free Haven Academy 6848, 11768; High Council 12488, 5368 | 4 knights, 2 mages, 2 royal guard | 8 | 35 s | 24 | 12 |
| Castle Ironfist | 16100, 8600, 12000 | Royal Gymnasium 17180, 12574; Berserkers' Fury 15200, 4600 | 11 placed, 3 royal guard, 2 knights, 1 mages | 8 | 30 s | 24 | 12 |

Six zones come from where the placed people stand in `assets_dev/worlds/mm6/maps/<stem>.scene.yml`. Bootleg Bay,
Kriegspire, White Cap, Paradise Valley and Free Haven have nobody placed, so theirs are drawn around the house
doors. Muster points are house doors. The Ironfist zone leaves the road to the `6t1` door outside.

Three castles stand apart from their towns. Each has a circle of its own, 5,000 units around the throne room door,
which rings the same bell and is its own muster point: Castle Newton (-5368, -5920), Castle Temper
(16896, -12288) and Castle Stone (11280, -3088).

If Prince Nicolai is returned to the Regent (see the circus), every standing town's `wave` is one larger and its
garrison has one more squad. `alive` does not change.

### Doors

A human door says "Barred". In a raid, clicking it breaks it. The people inside step out (summoned at the door);
when they are dead the loot appears there (`evt.SpawnLootContainer`, `evt.SummonGold`). Each house pays once in the
whole game, and what it holds is worth at most Small gold of the town's act: 300, 1,000, 3,000 or 6,000.

| House | Who steps out | What it holds, once |
|---|---|---|
| Residence | Nobody, or the named teacher who lives there | A little gold; one house in four holds a ring or amulet |
| Weapon or armour shop | Nobody | Three items of its stock, for the Renderer |
| Magic shop, alchemist | Nobody | One ring or amulet, two potions |
| Guild | Half a mage squad | Books for the Renderer. Mages leave this town's waves |
| Temple | Two clerics | Altar plate. Healers leave this town's waves |
| Tavern | Three armed patrons | Food, a little gold |
| Training hall | The instructor as an elite, two trainees | Gold |
| Town hall | The commander, where there is no castle | Story papers |
| Stable | Two coach guards; the stablemaster runs | Nothing. It is an objective: see "The price of horses" |
| Bank | Does not break | Its vault opens at the fall |

Ships hold nothing. A raid objective pays Medium experience and gold of its act. For objectives and falls alike,
experience comes at once and the gold waits in the Queen's chamber (README.md).

**Temple Baa** (house 334) stands on six town maps, each time outside the bell zone. In a standing town its door
opens: the cleric heals (HUB.md has the price) and says one line. Nobody in a town talks with choices.
`game/gameplay/HouseInteraction.cpp` already tells the house apart (`isTempleOfBaa`).

| Map | The cleric's line |
|---|---|
| `outd3` Castle Ironfist | "The bishop mends the others. Begin with him." |
| `outd2` Bootleg Bay (on an island: Soar) | "No lord here. A ship's captain, and he drinks at the Goblin's Tooth." |
| `outc2` Free Haven | "Do not walk in by the road. The great temple knows a way up from below." |
| `outc3` Darkmoor | "Their mages are apprentices. The spearman is not." |
| `outb2` Blackshire | "After dark the wolves keep some of them indoors." |
| `outa2` Paradise Valley | "The dark woman steps away from spells. Go close." |

### Falls and nests

- A town with no generals falls when its commander dies.
- A hard town falls when every general is dead and then its lord dies. A lord sits in his throne room, which is a
  house and not a place on the map. He comes out with his guard when the party strikes the castle door, once the
  generals are dead and the town's act has come. Before that the door answers with one wave from the reserve.
- At the fall the bell stops for good, the survivors flee and the Voice speaks. The fall pays Large experience and
  Large gold of the town's act, and the bank's vault opens once with twice that gold. A town with no bank has no
  vault.

| Town's act | Fall: experience | Fall: gold | Vault |
|---|---|---|---|
| 1 | 4,000 | 2,000 | 4,000 |
| 2 | 20,000 | 8,000 | 16,000 |
| 3 | 30,000 | 20,000 | 40,000 |
| 4 | 50,000 | 40,000 | 80,000 |

On the next load the map's script builds the fallen state:

- No free humans are left. The human groups are hidden with the Invisible bit (`EvtActorAttribute::Invisible`,
  `game/events/EvtEnums.h`).
- Followers, Mystics and Fanatics of Baa (613 to 615) walk the streets, Clerics of Baa (490 to 492) keep the
  temple and Devil Workers (503) haul stone.
- Three doors reopen under Baa: the old temple (healing), the training hall and one shop, the trade door, where
  the Renderer's agent buys and sells food. The gate ring stands at the old temple's door. HUB.md owns rows and
  prices.
- The training hall teaches to the cap in the Summary table (Final numbers).
- A nest is never lost: nothing retakes a fallen town. Its garrison does not march at the siege (STORY.md).
- A dead lord cannot be won. A lord killed before the Four have won him is denied; one they won first has already
  sent his company, and killing him does not call it back (STORY.md, "The council").

### People the story needs

They are house residents, never actors on a map, and their doors do not break until STORY.md releases them.

| Person | Where | In this campaign |
|---|---|---|
| Andover Potbello (NPC 786) | A Lonely Knight, house 260, New Sorpigal | Baa's man. Keeps the nest after the fall |
| Falagar (839) | House 1351, New Sorpigal | With the Four (STORY.md). The house is empty: see New Sorpigal |
| Wilbur Humphrey (789) | Throne room 222, Castle Ironfist | Regent and commander. Dies if the castle falls |
| Nicolai Ironfist (798) | The circus, house 1595 | Taken alive. See Special places |
| Archibald Ironfist (797) | King's Library, house 1244 | A statue. See Special places |
| Six councillors (1084 to 1089) | High Council, house 209, Free Haven | Gone when the door breaks at the fall. Silvertongue is at `6t6` by then |

## The human roster

All rows are in `assets_dev/engine/data_tables/monster_data.txt`. Every family has a 3D model in its world's
`models/actors.yml`; `game/data/GameDataLoader.cpp` merges those files across mounted worlds.

| Family (world) | Rows: name, level/hit points |
|---|---|
| Guard (MM6) | 553 Guard 11/45, 554 Lieutenant 19/93, 555 Captain 33/207 |
| Nobleman (MM6) | 586 Swordsman 10/40, 587 Expert 17/79, 588 Master 24/129 |
| FighterChain (MM6) | 535 Fighter 14/61, 536 Soldier 24/129, 537 Veteran 35/227 |
| FighterLeath (MM6) | 538 Thug 8/30, 539 Ruffian 14/61, 540 Brigand 22/114 |
| BArcher (MM6) | 475 Archer 9/35, 476 Master Archer 19/93, 477 Fire Archer 29/171 |
| PeasantM2 (MM6) | 610 Apprentice Mage 2/6, 611 Journeyman 6/21, 612 Mage 10/40 |
| Sorcerer (MM6) | 631 Sorcerer 25/137, 632 Magician 35/227, 633 Warlock 50/400 |
| Druidess (MM6) | 517 Druid 10/40, 518 Great Druid 16/73, 519 Grand Druid 28/162 |
| BMonk (MM6) | 583 Novice 8/30, 584 Initiate 16/73, 585 Master Monk 27/153 |
| Fighter Plate (MM7) | 259 Initiate of the Sword 40/280, 260 Champion 60/540, 261 Master 80/880 |
| Archer (MM7) | 202 Archer 9/35, 203 Bowman 19/93, 204 Elite Archer 29/171 |
| Cleric Sun (MM7) | 217 Acolyte 10/40, 218 Cleric 20/100, 219 Priest of the Sun 30/180 |
| Mage (MM7) | 292 Sorcerer 25/137, 293 Wizard 35/227, 294 Archmage 50/400 |
| Dragon Hunter (MM8) | 43 Dragon Hunter 15/67, 44 Crusader 30/180, 45 Dragonslayer 45/337 |
| Human Mercenary (MM8) | 193 Soldier of Fortune 10/40, 194 Mercenary 17/79, 195 Captain 24/129 |
| Angel (MM7) | 199 Angel 30/180, 200 Angel Lord 50/400 |

### Standard squads

A squad is four or five defenders summoned together.

| Squad | Members | Levels | Act |
|---|---|---|---|
| Militia | 2 Guard (553), 1 Swordsman (586), 1 Archer (475). Sailors: Ruffians (539) and a Brigand (540) | 9 to 22 | 1, 2 |
| Town guard | 2 Lieutenant (554), 1 Expert Swordsman (587), 1 Master Archer (476), 1 Cleric of the Sun (218) | 17 to 20 | 2 |
| Knights | 2 Veteran (537), 1 Captain (555), 1 Crusader (44), 1 Fire Archer (477) | 29 to 35 | 3, 4 |
| Mages, Act 2 | 3 Sorcerer (631), 1 Cleric of the Sun (218) | 20 to 25 | 2 |
| Mages | 2 Magician (632), 1 Warlock (633), 1 Priest of the Sun (219) | 30 to 50 | 3, 4 |
| Royal guard | 2 Champion of the Sword (260), 1 Dragonslayer (45), 1 Elite Archer (204, +20 levels), 1 Archmage (294) | 45 to 60 | 4 |

`levelBonus` and `hpScale` on `evt.SummonMonstersById` lift rows that are too low for their town:

| Town | Lift |
|---|---|
| White Cap, Blackshire | Knights: hit points × 1.5 |
| Silver Cove | Knights: +10 levels, hit points × 1.5 |
| Free Haven, Castle Ironfist | Knights: +20 levels, hit points × 2. Magician and Priest of the Sun: +15 levels, × 1.5 |

### Bosses and elites by tier

Commanders' and generals' levels and hit points are in the town sections. A general's blow is the commander's,
except in Act 4.

| Tier | Towns | Commander's blow | Named elite: level, hit points, blow |
|---|---|---|---|
| Easy, Act 1 | New Sorpigal | 7 to 10 | 11; 150; 5 to 8 |
| Low, Act 2 | Bootleg Bay | 30 to 40 | 20; 400; 22 to 30 |
| Medium, Act 2 | Mist, Darkmoor | 35 to 55 | 26; 600; 26 to 41 |
| Low, Act 3 | Kriegspire | 60 to 85 | 37; 1,000; 45 to 64 |
| Hard, Act 3 | White Cap, Blackshire | 80 to 120 | 40; 1,400; 60 to 90 |
| Very hard, Act 3 | Silver Cove | 100 to 145 | 44; 1,800; 75 to 109 |
| Medium, Act 4 | Paradise Valley | 115 to 170 | 52; 2,000; 86 to 128 |
| Very hard, Act 4 | Free Haven, Castle Ironfist | 150 to 200; a general 120 to 180 | 55 or 56; 2,500 to 2,800; 90 to 135 |

Named **elites** use a family's top row for the look, this table for the numbers, and no boss flag. Each drops
gold and one ring or amulet, the loot a Kreegan can wear; a Master teacher drops the same. Killing teachers does
not weaken the Four.

## New Sorpigal (`oute3`): the first town and the lesson

Easy. Falls in Act 1, at about level 8.

**What is there.** Town Hall (house 208), The Knife Shoppe (22), two more shops, two guilds, the tavern A Lonely
Knight (260), the Savings House (297), the temple (325), the Training Grounds (1583), the coach company (470) and
22 residences. Placed: 5 Guards (553, group 55) and 38 peasants. The doors to Goblinwatch (`6d01`) and the
Abandoned Temple (`6d02`) are on this map, outside the zone.

**Commander.** Captain Bram Holloway (invented). Look: Lieutenant (554). Level 14, 500 hit points. Post: the Town
Hall. Signature, the horn: at half health one extra wave arrives at once (an `onHealthBelow` handler calling
`summon` and `say`, `assets_dev/engine/behaviors/behavior.lua`). Trophy: Holloway's Horn.

- "Stand with me! They bleed like anything else!"
- At the horn: "Ring it. Keep ringing."

**Named elites (2).** Nathan, instructor of the Training Grounds, and Dorf, the staff teacher.

**The first raid, step by step.**

1. At the edge of the zone the Voice speaks: "A bell hangs here. When it rings, they come. Kill the one who leads
   them."
2. The party crosses the line. The bell rings. The peasants run. The five Guards leave their posts and attack.
3. After 20 seconds the first militia squad comes from the Town Hall, then one every 60 seconds, six in all.
4. The party clicks The Knife Shoppe. The door breaks and three blades lie outside. The Voice: "Metal. The Renderer
   pays for it."
5. From the third wave an Acolyte of the Sun (217) heals each squad. Breaking the temple door brings out two
   clerics; when they are dead, healers stop coming. This teaches the temple rule.
6. Holloway holds the Town Hall with one squad. At half health he sounds the horn.
7. He dies. The bell stops, the militia runs, the fall pays. The Voice: "It is quiet. This place is ours."
8. The horn goes to the Fleshwright. On the next visit the town is a nest and Potbello keeps it.

A party that dies wakes at the Hive. Broken doors stay broken; Holloway and his men are whole again the next day.
The fall gives no graft: DUNGEONS_EARLY.md spends Act 1's Hardened graft.

**Falagar's house** (1351, event 69) stands alone at (11648, -15480), across the map from the town and outside the
zone. Its door breaks at any time. Nobody is home. Inside lie a little gold and one page: "Four, pulled out of
Sweet Water the night the king was lost. Three years of lessons. If they fall I will pull them out again. I can do
that a few times. Not for ever." The Voice: "The wizard who took the Four from us. He is not here. He is with
them."

## Castle Ironfist (`outd3`)

Very hard. Seen in Act 1, raided in Acts 2 to 4. It can fall in Act 4 and does not have to.

**What is there.** Four shops, three guilds, two taverns, the King's Temple (332), the Royal Lines stable (471),
the Royal Gymnasium (1589, instructor "Earl of Grey"), the King's Library (event 42) and the throne room (event
43, house 222). Placed: 7 Expert Swordsmen (587) and 4 Archers (475) in group 55, and 33 peasants. An Act 1 party
meets level 17 swordsmen at the edge and a royal guard wave behind them: a place to avoid.

| Boss | Post | Look | Level, hit points | Signature | Trophy |
|---|---|---|---|---|---|
| Regent Wilbur Humphrey, commander | Castle door | Master of the Sword (261) | 75, 14,000 | The standard: at 60 % and 30 % a ward dome stops projectiles for 20 s and a royal guard squad arrives; he heals his men | The Regent's Seal |
| The Earl of Grey | Royal Gymnasium | Champion of the Sword (260) | 68, 9,000 | `charge` with knockback, `never_staggers` | Grey's Medal |
| Helen Teal, mistress of the bowmen | The walls | Elite Archer (204) | 64, 6,500 | `true_aim`, `kites_party`, arrows that burst (`missile_blast`) | Teal's Bowstring |
| Magister Ansel Thorne (invented) | King's Library | Archmage (294) | 66, 7,000 | `blink`; calls Light Elementals (241 to 243) | Thorne's Focus, and the library key: Tanir's Bell |
| Bishop Iquisitorio, Master of Spirit | King's Temple | Priest of the Sun (219) | 64, 7,500 | Heals the other generals; at half health calls an Angel Lord (200) once | The Bishop's Censer |

- Humphrey: "Enroth has stood years without its king. It can stand an hour without me. Hold the gate."
- The Earl: "Thirty years I taught this kingdom to stand up straight. Come and see what it learned."
- Teal: "Pick your targets. Wings first."
- Thorne: "The library is closed."
- The Bishop: "I have buried too many of your dead to be afraid of you."

**Waves.** Each dead general removes his people: the Earl the knights, Teal the archers, Thorne the mages, the
Bishop the healers. With all four dead a wave is royal guards only.

**Named elites (5).** The Expert teachers Aaron Strongmun (Sword), Stephen Biggs (Axe), Benito Tellman (Plate),
Edgar Carpenter (Shield) and Terrance Smith (Dagger): level 56, 2,800 hit points.

**Raid objectives.** Act 1: skirt the zone to `6t1`. Acts 2 and 3: the Royal Lines stable. Act 4: kill Thorne for
the library key (Special places). The story needs that one raid and no more.

**The fall.** The largest nest outside the Hive; the Regent's treasury is its vault. The tribute paid while
Nicolai is held ends here: the man who paid it is dead.

## Mist, Misty Islands (`oute2`)

Medium. Falls in Act 2.

**What is there.** Three shops, guilds of Fire, Air and Water, Town Hall (210: Constable Charles D'Sorpigal), a
tavern, The Reserves bank (298), Mist Island Temple (330), the Island Testing Center (1590) and, 10,000 units
north-west, Castle Newton (event 30, throne room 223). Placed: 4 Sorcerers (631, group 38) and 18 peasants. A town
of mages, with no stable.

**Commander.** Lord Albert Newton, who made wizards of sorcerers. Look: Warlock (633). Level 32, 1,800 hit points.
He comes out at the castle door. Signature: `blink` and `kites_party`; at half health a ward dome for 15 seconds
while he casts lightning. Trophy: Newton's Prism.

- "I have read everything written about your kind. It was a short shelf. Let us add to it."

**Named elites (5).** Constable D'Sorpigal (Lieutenant look) leads the guard. The Masters Jezebel (Fire), Caao
Salem (Air), Harper Collins (Water) and Norio Ariganaka (Meditation, Master Monk look) each defend their own house.

**The fall.** The first nest across the sea. The Silver Helm Outpost door (`6d07`) is on this map.

## Bootleg Bay (`outd2`)

Low. Falls in Act 2. No lord and no placed guard: 16 peasants, a weapon shop, an armourer, a magic shop, the House
of Healing (333), Training-by-the-Sea (1587) and the tavern The Goblin's Tooth (266) on the mainland. The ships
Tsunami and Valkyrie lie out in the bay; the second tavern and Temple Baa are on islands. No stable. The circus
camps in the south-east (Special places).

**Commander.** Captain Blake of the Valkyrie (the ship's master in `house_data.txt`). Look: Brigand (540). Level
24, 1,000 hit points. Post: The Goblin's Tooth, where his crew drinks. Signature: `skirmisher`, and powder kegs
that burst after a count (`detonate`). Trophy: Blake's Compass.

- "Out of your cups, all of you! If the town goes, the ships have no port."

**Named elite (1).** Preston Harper, the chain teacher.

## Darkmoor, Mire of the Damned (`outc3`)

Medium. Falls in Act 2. A stockade town: Blunt Trauma Weapons (27), Mailed fist Armory (66), Smoke and Mirrors
(102), two taverns (270, 271), Darkmoor Travel (474). Placed: 10 peasants and 5 Apprentice Mages (610). The door to
Castle Darkmoor (`cd2`) is on this map, so the party returns in Act 3.

**Commander.** Burton Rutherford, Master of the spear. Look: Captain (555). Level 30, 1,600 hit points. Signature:
a lunge that throws the target back (`charge`). Trophy: Rutherford's Spearhead.

- "Darkmoor has held worse than you at this gate. Most nights."

**Named elites (3).** The Masters David Feather (Chain), Avinril Smythers (Axe) and Macro Caligula (Perception,
archer look with `true_aim`).

## Free Haven (`outc2`)

Very hard. Raided from the sewer in Acts 2 and 3. It always falls in Act 4: the story needs it before the siege
(STORY.md, step 2).

**What is there.** The largest town: seven shops, seven Adept guilds (133 to 169), the High Council (209), three
taverns, the Foreign Exchange bank (300), Temple Stone (326), two stables (472, 473), the Free Haven Academy (1584)
and six houses over the sewer. Castle Temper (throne room 224) stands apart, 25,000 units to the south-east.
Placed: 58 peasants and not one guard. The whole garrison is new.

| Boss | Post | Look | Level, hit points | Signature | Trophy |
|---|---|---|---|---|---|
| Lord Osric Temper, commander | Castle Temper door | Master of the Sword (261) | 72, 13,000 | `charge`, `never_staggers`; `frenzy` below 30 % | Temper's Gauntlet |
| Winston Historian, Grandmaster-at-arms | Free Haven Academy | Champion of the Sword (260) | 66, 8,000 | Flurries: `frenzy` on a timer | The Historian's Pommel |
| Forrest Suthers, Master of plate | The square | Dragonslayer (45) | 62, 9,000 | The shield wall: `anchored`, and a ward dome that stops projectiles, so he must be met with claws | Suthers' Plate |
| Zodahn Delphi, speaker of the guilds | The guild quarter | Archmage (294) | 60, 6,000 | `blink`, `kites_party`, lightning that paralyses (`spell_conditions`) | Delphi's Storm Glass |
| Chadwick Blackpoole | Rockham's Pride (274) | Veteran (537) | 62, 7,000 | `charge`, then `reposition` | Blackpoole's Spur |

- Temper: "Free Haven has no wall. It never needed one while we stood here."
- Historian: "I have written down every way a man can lose a fight. Show me a new one."
- Suthers: "Shields. Nobody steps back."
- Delphi: "Seven guilds, one answer. No."
- Blackpoole: "I was told to wait here for worthy company. You will do."

**Waves.** Historian's death removes the knights, Suthers' the royal guard, Delphi's the mages; Blackpoole's
doubles `every`.

**Named elites (6).** Jason Traveler (Master of Bodybuilding), Michael Ogilvy (Sword), Lawrence Aleman
(Armsmaster), Jack Van Imp (Fire), Hitomi Mirumoto (Water) and Li Tizare (Earth): level 55, 2,500 hit points.

**Raid objectives.** Acts 2 and 3: a stable, reached from the sewer (Special places). Act 4: the fall.

**The fall.** A nest, the Foreign Exchange vault, and the council's house: the way to the Oracle (Special places).

## Silver Cove (`outd1`)

Very hard. Raided in Act 2, falls in Act 3.

**What is there.** Abdul's three discount shops and his stable (475), guilds of Earth, Light and the Self (150,
173, 190), Town Hall (211), two taverns, The First Bank of Enroth (299), Silver Cove Temple (331), a training
centre (1585) and Castle Fleise (throne room 226), inside the zone. Placed: 7 Magicians (632, group 55) and 28
peasants. The doors to the Silver Helm Stronghold, the Monolith and the Warlord's Fortress are here.

| Boss | Post | Look | Level, hit points | Signature | Trophy |
|---|---|---|---|---|---|
| Lady Loretta Fleise, commander | Castle Fleise door | Grand Druid (519) | 52, 7,500 | The grove wakes: at 66 % and 33 % she calls Earth Elementals (528) | Fleise's Oaken Circlet |
| Jasper Rice, Master of the staff | The docks | Captain (555) | 46, 4,500 | `charge`; `frenzy` below half | Rice's Staff Cap |
| Thane Roper, Master of Mind | Guild of the Self | Warlock (633) | 46, 3,800 | Spells that leave a character afraid (`spell_conditions`) | Roper's Circlet |
| Revee Botania, Master of Earth | Guild of Earth | Magician (632) | 46, 4,200 | `anchored`; rocks that burst; calls Rock Beasts (526) | Botania's Heartstone |

- Fleise: "This town paid for peace all its life. Today it pays in another coin."
- Rice: "Off the docks. The cove is closed to you."
- Roper: "I can hear what you are afraid of. It is her."
- Botania: "The ground does not want you either."

**Waves.** Rice's death removes the Magician guard, Roper's the mage squads, Botania's the elementals.

**Named elite (1).** Gilbert Hammer, Master of Body, heals the generals until killed. Will Ottoman (Merchant) and
John Tuck (Learning) do not fight.

**The fall.** The nest nearest the three dungeons above. Its vault is the best gold prize before Act 4.

## White Cap, Frozen Highlands (`outc1`)

Hard. Falls in Act 3. The town is in the north-west: four shops, two guilds (180, 1230), a tavern, the Secure Trust
bank (301), White Cap Temple (329), Riverside Academy (1592) and White Cap Transport Co. (476). Castle Stone and
its hamlet are 26,000 units to the south-east; Castle Stromgard is in the north-east. Placed: 40 peasants. Twelve
spawn points of group 39 roll Fire Archers, the castle guards.

**Commander.** Lord Anthony Stone, who raised the realm's priests. Look: Priest of the Sun (219). Level 44, 3,800
hit points. He comes out at the door of Castle Stone (event 33). Signature: sanctuary, a ward dome inside which he
heals his men. Trophy: Stone's Sunburst.

- "There are children in the temple cellar. That is all you need to know about why I am standing here."

**Named elites (3).** The Masters Jules Miles (Dagger, `blink`), Arlen Sailor (Leather) and Jacques Kohl (Alchemy,
flasks that burst).

## Blackshire (`outb2`)

Hard. Falls in Act 3. A weapon shop, an armourer, Ty's Trinkets, Adept guilds of Light and Dark (174, 181), two
taverns, The Depository bank (302), Blackshire Temple (327), Wolf's Den training (1588), Blackshire Coach and Buggy
(478). Placed: 6 Master Swordsmen (588, group 55), 2 Master Archers (476, group 39) and 20 peasants. If the curse
still stands (DUNGEONS_MID.md), a raid at night has a `wave` of 5: the wolves keep some men indoors.

**Commander.** Guy Hampton, Master of the sword. Look: Master Swordsman (588). Level 46, 4,000 hit points. Post:
the square. Signature: `never_staggers`; `frenzy` at each quarter of health lost. Trophy: Hampton's Edge.

- "No speeches. Draw."

**Named elites (2).** Errol Ostermann (Master of the mace, `charge`) and Bronwyn Meck (Master of the shield, a ward
dome).

## Kriegspire (`outb1`) and Paradise Valley (`outa2`)

Small posts with nobody placed today. Each has a bell and one boss.

- **Kriegspire.** Low. Act 3. Three shops, The Broken Promise (279), Lone Tree Training (1591), the King's Highway
  stable (477). Commander: Desmond Weller, Master of the bow. Look: Fire Archer (477). Level 42, 2,500 hit points.
  Signature: `true_aim` and `skirmisher`. Trophy: Weller's Eye. "Four hundred paces. You should have flown higher."
  The door to Castle Kriegspire (`cd3`) is on this map.
- **Paradise Valley.** Medium. Act 4. Three shops, The Last Chance (280), The Sparring Ground (1586). Commander: Su
  Lang Manchu, Master of Dark. Look: Warlock (633). Level 58, 5,000 hit points. Signature: `blink`, and spells
  that curse and weaken (`spell_conditions`). Trophy: Manchu's Black Pearl. "I know the dark better than you. You
  only live in it." Elite: Rexella, Master of the blaster.

## The price of horses (Fleise's counter, Acts 2 and 3)

**The original.** Lady Fleise's topic "Money" (global event 1392 in `assets_dev/engine/events/Global.lua`) sets
quest bit 1140: each of the nine shipping companies must agree to charge "at least 48 gold per pound per mile".
Every stable then offers a price-fixing action (`HouseActionId::LorettaPriceFixing` in
`game/gameplay/HouseInteraction.cpp`) that sets the stable's own bit, 1515 to 1523. With all nine set, bit 1141 is
set and event 1393 pays 25,000 gold and 25,000 experience. The Four are doing this, one stable at a time.

| Stable (house) | Stablemaster | Map | Door (x, y) | Original bit | Town's act |
|---|---|---|---|---|---|
| New Sorpigal Coach Company (470) | Aaron | `oute3` | -10496, -9472 | 1523 | 1 |
| Darkmoor Travel (474) | Scott | `outc3` | -18248, 8448 | 1520 | 2 |
| King's Highway (477) | Ken | `outb1` | 5632, -18560 | 1515 | 3 |
| Blackshire Coach and Buggy (478) | Anthony | `outb2` | -14536, 14480 | 1516 | 3 |
| White Cap Transport Co. (476) | Peter | `outc1` | -4480, 14848 | 1517 | 3 |
| Abdul's Discount Travel (475) | Todd | `outd1` | 7312, -6656 | 1521 | 3 |
| Free Haven Travel East (472) | Mark | `outc2` | -1408, 3502 | 1518 | 4 |
| Free Haven Travel West (473) | Walter | `outc2` | 4992, 13288 | 1519 | 4 |
| Royal Lines (471) | Sean | `outd3` | 14388, 2699 | 1522 | 4 |

Nine stables in eight towns. All nine doors lie inside their towns' bell zones.

**The counter.** A stable that has burned signs nothing.

- **Given** by the Queen at the start of Act 2 (HUB.md owns her topics). The Voice, at the first stable seen: "The
  druid lady wants one price on every road, and the Four ride from stable to stable to get it for her. Nine
  stables. Leave her fewer than five."
- **How many.** Five of the nine. Her price holds only while most of the roads charge it.
- **By when.** The count is taken when Act 3 ends: the defence of the fourth crystal is over. There is no calendar
  date. With five broken, Fleise is denied to the Four. With fewer, the Four have won her: her company marches at
  the siege even if she dies later, and the party loses only the reward. If Silver Cove falls before the count,
  she is denied anyway: a dead lord cannot be won (STORY.md).
- **A fallen town's stable counts as broken.** New Sorpigal's usually counts before the quest is given. Darkmoor's
  is the Act 2 one; Kriegspire's is the cheapest of Act 3.
- **Pay.** Each stable is a raid objective: Medium experience and gold of its town's act, once. The fifth adds
  Medium gold of Act 3 (8,000).
- **Bits.** One campaign quest bit for each stable (IMPLEMENTATION.md assigns the ids). The original bits are not
  used.

**Breaking a stable.**

1. In a raid the party clicks the stable door. It breaks. If the party was shrouded, the bell rings now.
2. The stablemaster runs (peasant look, Wimp). Two coach guards from the town's squads step out.
3. The yard must be held. A meter fills while a party member stands within 600 units of the door: 30 seconds in
   all, six ticks of BATTLES.md's helper. Leaving the yard stops the count and does not reset it. Waves keep coming.
4. The stable burns. The door face takes a charred texture (`evt.SetOutdoorModelFacetTexture`, as
   `MM6.ApplyDragonTowerState` in `mm6_common.lua` changes a tower's face), smoke stays over the roof
   (`evt.SpawnWorldEffect`) and the door answers "Burnt out" from then on.
5. The Voice counts: "One less." At the fifth: "Five. Her roads are ash. The Four rode a long way for nothing."

If the count comes up short: "She has her price, and the Four have her voice. It was only horses."

Shroud is the way to a deep stable. Royal Lines stands 6,000 units inside Castle Ironfist's zone; a shrouded party
reaches its door with the reserve untouched.

## Special places

### The circus, Prince Nicolai and the second meeting with the Four (Act 2)

**The data.** The circus is house 1595, with three game tents and three wagons (1596 to 1601). Its door opens only
by date, on three maps in turn (`outb2.lua` event 30, `outc3.lua` and `outd2.lua` event 14). Nicolai (NPC 798)
reaches it only through the original kidnap flow in `assets_dev/worlds/mm6/events/common/mm6_common.lua`.

**In the campaign** the circus stands on Bootleg Bay (`outd2`) through Act 2 with no date test. The boy is in the
main tent only once the Queen has given "The heir": two of the three Act 2 counters are settled (STORY.md). Before
that the tent is there, shut, and the boy is not.

**The place.** The camp is on the mainland's grass, 20,000 units east of the town and outside its zone: no bell
and no garrison.

| Marker | Where (x, y) | What |
|---|---|---|
| `tent` | 9744, -18176 | The main tent's door (event 14). The boy is inside |
| The camp | 8464 to 10944, -16432 to -14368 | Three game tents and three wagons (events 18 to 23), north of the main tent |
| `road` | 7650, -19480 | The junction with three signposts (events 24 to 26): "Ironfist Castle", "Freehaven", "Circus". The Four arrive here |
| `south` | 9744, -22528 | The map's south edge, 4,350 units from the tent. On foot it leads to `outd3` |

The field is open grass from the road (x about 7,000) to the sea (x about 18,000) and down to the south edge. The
road south runs through the junction, so the Four stand on the party's road home, and the field east of it is the
way round. Positions are from door faces and tile data; nobody has walked them.

**The flow.**

1. The Queen gives "The heir". At the camp the Voice: "The king's cub hides among jugglers. The Four are a day
   behind you. Take him alive."
2. The show people run. Tents and wagons break like houses.
3. The main tent's door breaks. Sir William Tarquin (NPC 1178, keeper of the Might game) steps out with two
   Mercenaries (194). He is a named elite: level 20, 400 hit points. "He is a boy. Come through a grown man first."
4. When they are dead Nicolai joins as a follower (`evt.AddFollowerNpc`, as `MM6.StartNicolaiQuest` does). At that
   moment meeting 2 of BATTLES.md starts: the Four appear at `road`, 2,500 units away, and come for the party.
5. The ways out: on foot across the field to `south`; by Soar, over them; by the Hive Gate spell, once the party
   has broken away; or by breaking them, since Falagar recalls all four when two are down to a quarter of their
   hit points. From `south` the party arrives on the north edge of `outd3`, outside Castle Ironfist's zone, and
   walks to the nest at `6t1`.
6. BATTLES.md owns the fight, the meter "the Four reach the boy" and the 20,000 experience.

| Result | What follows |
|---|---|
| The party gets away with the boy | He is held in the Hive's locked cell (HUB.md). The Queen gives an Elder graft of the party's choice of kind. The Regent pays tribute until Castle Ironfist falls (BALANCE.md has both numbers) |
| The party loses him, or dies | The Four return him to the Regent. Every garrison grows (see "The raid") and a Royal guard company joins the siege. No second try |

Either way Act 3 begins, and every circus door answers "Empty" from then on.

### The Free Haven Sewer's house exits

The sewer (`sewer`, DUNGEONS_MID.md) is entered from the Supreme Temple of Baa. Six houses of Free Haven lead down
to it (`house_data.txt`, "Enter" exits to map 183), and the sewer's map events 20 to 25 come up at their doors.

| House (door event) | Comes up at (x, y) | Nearest |
|---|---|---|
| 1532 (96) | 5322, 16780 | Free Haven Travel West, 3,500 units south |
| 1266 (59) | 10592, 16625 | The Smugglers' Guild, next door |
| 1560 (116) | 12226, 11741 | The Foreign Exchange, 2,800 units west |
| 1548 (104) | 12322, 8748 | The High Council, 3,400 units south |
| 1321 (63) | 9465, 8037 | The east streets |
| 1516 (89) | 3856, 7552 | The Adept Guild of Earth; Travel East is 6,600 units south-west |

In the data two sewer exits (events 23 and 25) come up at house 1548 and none at house 1516. The campaign's copy
sends event 25 up at house 1516's door, so each house has one exit and the west of the town has one too.

**A raid from inside the walls.**

- The party comes up in the street at the house's door, inside the zone. The bell rings at once, unless Shroud was
  cast below: the engine refuses the cast once enemies are alerted (SPELLS.md).
- The party starts beside its objective and not 10,000 units of street away. The garrison is posted on the roads
  in, so the first fight is the first wave, from the nearest muster point.
- From the street each of the six doors reads "Barred" until it is broken, and is then a way down. Going down
  leaves the map and ends the raid.
- In Acts 2 and 3 the garrison is already Act 4's. The raid is a dash: come up shrouded at house 1532, burn Travel
  West, go down before the second wave.
- In Act 4 the exits by the council's house and the bank start a raid at the generals' backs.

### The King's Library (house 1244): Castle Ironfist (`outd3`)

- **Original:** the Oracle sends the heroes to free Archibald (autonote 472). Nicolai trades Tanir's Bell (item
  2081) for the Third Eye (item 2066; global events 1339 and 1340). With the bell the library door (event 42,
  replaced in `outd3_mmmerge.lua`) plays the movie `archie` and opens house 1244. Archibald (NPC 797, global
  event 1343) gives the Ritual of the Void (item 2164), sets QBit 1201 "Freed Archibald" and fades away.
- **Kind:** story (Act 4, step 6). The Queen gives it when the act begins; it can be done at any time in the act.
- **Given, the Queen:** "A king's brother stands in stone in their library. He wrote the one spell that lets the
  Four break our heart and walk away. The mage at the door carries the bell that wakes him. Be there first."
- **Quest, *The Stone Brother*.** Objective: the statue is shattered, or Archibald is freed and gone. Dynamics: a
  raid with one target, then a choice with no fight. Magister Thorne's library key is Tanir's Bell; the door opens
  for its bearer. Inside, Archibald may talk with choices (README.md).
  - *Shatter:* claws on stone; the scroll on his shelf burns. `Trophy: Archibald's Shard`. The Voice: "Stone
    again, and smaller."
  - *Free:* ring the bell. "You want my Ritual so that nobody has it. I want to be anywhere but my brother's
    house. That is a short negotiation." He gives the only copy, for the Queen, and `Archibald's Signet`, a ring
    "of The Gods" (+10 to all seven statistics, `special_item_enchants.txt`), then fades away.
  - Neither choice is a trap: either way the Four never carry the Ritual. Corlagon's promise (DUNGEONS_MID.md)
    changes only Archibald's first line.
- **Reward:** Medium experience and gold of Act 4, and the trophy or the ring.
- **If the party never goes:** at "Let them come" the Four have freed him and carry the Ritual at the siege.
- **Script needs:** existing functions: the door event, a topic with two choices for NPC 797, `evt.ShowMovie`.
  One new ring row.

### The High Council and the Oracle (Act 4)

The council is house 209 on `outc2` (event 49); six residents each speak for one lord. Its door does not break in
a raid. It breaks when Free Haven has fallen: the seats are empty and the way to the Oracle is behind them.

There is no separate Oracle door in the data. `house_data.txt` gives house 209 an "Enter" exit to map 185
(`oracle`), open when quest bit 1191 is set. Event 153 in `outc2.lua` also moves to `oracle.blv`, but no face
triggers it. In the campaign the broken council door makes the move itself. The Control Center is reached through
the Oracle (DUNGEONS_LATE.md).

The proof against Silvertongue is not here. It is the second letter in the Superior Temple of Baa (`6t7`,
DUNGEONS_LATE.md).

## Castles and small places

- **Castle Newton** (`oute2`), **Castle Temper** (`outc2`), **Castle Stone** (`outc1`) and **Castle Fleise**
  (`outd1`) are the doors where those towns' lords come out. They have no inside.
- **Castle Stromgard** (`outc1`, event 34, throne room 227). Lord Erik Von Stromgard, who trained the realm's
  warrior mages, holds it apart from White Cap, with a circle of its own. Look: Fire Archer (477). Level 44, 3,600
  hit points. `true_aim`, `kites_party`, arrows that burst. Trophy: Stromgard's Quiver Ring. Optional; his death
  removes the Fire Archers from White Cap's waves. "Winter kills more of us than you ever will. We are still here."
- **Eel Infested Waters** (`oute1`). Three island shops, a temple and two ships; nobody placed. No bell. Ki Lo Nee,
  Master of Light, defends one house with Light Elementals. Level 42, 2,500 hit points. Trophy: Ki Lo Nee's
  Lantern. "You may not put this light out." The door to Castle Alamos (`cd1`) is here.
- **Dragonsand** (`outb3`). Six houses and five traders' tents, Abdul's among them. No garrison, no bell. The
  traders are gone when the party arrives; the tents break for loot.
- **Silver Helm Outpost** (`6d07`), **Silver Helm Stronghold** (`6d12`), **Icewind Keep** (`6d15`) and the
  **Warlord's Fortress** (`6d16`) are human garrisons indoors. The dungeon chapters own them.

## Summary table

| Town | Map | Tier | Falls in | Commander | Generals | Named elites | Nest trains to |
|---|---|---|---|---|---|---|---|
| New Sorpigal | `oute3` | Easy | Act 1 | Captain Bram Holloway | | 2 | 15 |
| Mist | `oute2` | Medium | Act 2 | Lord Albert Newton | | 5 | 30 |
| Bootleg Bay | `outd2` | Low | Act 2 | Captain Blake | | 1 | 30 |
| Darkmoor | `outc3` | Medium | Act 2 | Burton Rutherford | | 3 | 30 |
| Silver Cove | `outd1` | Very hard | Act 3 | Lady Loretta Fleise | Rice, Roper, Botania | 1 | 60 |
| White Cap | `outc1` | Hard | Act 3 | Lord Anthony Stone | (Stromgard, optional) | 3 | 45 |
| Blackshire | `outb2` | Hard | Act 3 | Guy Hampton | | 2 | 45 |
| Kriegspire | `outb1` | Low | Act 3 | Desmond Weller | | 0 | 45 |
| Paradise Valley | `outa2` | Medium | Act 4 | Su Lang Manchu | | 1 | BALANCE.md |
| Free Haven | `outc2` | Very hard | Act 4, always | Lord Osric Temper | Historian, Suthers, Delphi, Blackpoole | 6 | 60 |
| Castle Ironfist | `outd3` | Very hard | Act 4, optional | Regent Wilbur Humphrey | The Earl of Grey, Teal, Thorne, Iquisitorio | 5 | 60 |

## Trophies for GRAFTS.md

Commanders, generals and the bosses in GRAFTS.md's trophy table drop a trophy. Every other named human, a Master
teacher included, drops a ring or an amulet (README.md). GRAFTS.md gives each trophy its graft and its effect.

| Where | Boss: trophy |
|---|---|
| New Sorpigal | Bram Holloway: Holloway's Horn |
| Mist | Albert Newton: Newton's Prism |
| Bootleg Bay | Captain Blake: Blake's Compass |
| Darkmoor | Burton Rutherford: Rutherford's Spearhead |
| Silver Cove | Loretta Fleise: Fleise's Oaken Circlet. Jasper Rice: Rice's Staff Cap. Thane Roper: Roper's Circlet. Revee Botania: Botania's Heartstone |
| White Cap | Anthony Stone: Stone's Sunburst. Erik Von Stromgard: Stromgard's Quiver Ring |
| Blackshire | Guy Hampton: Hampton's Edge |
| Kriegspire | Desmond Weller: Weller's Eye |
| Eel Infested Waters | Ki Lo Nee: Ki Lo Nee's Lantern |
| Paradise Valley | Su Lang Manchu: Manchu's Black Pearl |
| Free Haven | Osric Temper: Temper's Gauntlet. Winston Historian: The Historian's Pommel. Forrest Suthers: Suthers' Plate. Zodahn Delphi: Delphi's Storm Glass. Chadwick Blackpoole: Blackpoole's Spur |
| Castle Ironfist | Wilbur Humphrey: The Regent's Seal. The Earl of Grey: Grey's Medal. Helen Teal: Teal's Bowstring. Ansel Thorne: Thorne's Focus. Bishop Iquisitorio: The Bishop's Censer. Archibald, if shattered: Archibald's Shard |

## New engine work

Everything not listed is Lua and data with what exists: `evt.SummonMonstersById` (`name`, `boss`, `hpScale`,
`levelBonus`, `item`, `hostile`), `evt.SetActorBehavior`, `evt.SetOutdoorModelFacetTexture`, group bits and the
kill and map hooks in `assets_dev/engine/scripts/common/event_support.lua`.

| Item | Size | Where | Why |
|---|---|---|---|
| About 50 boss and elite monster rows, names in `english/place_mon.txt`, `modifiers.yml` entries, one behaviour script per boss | **New work (M)**, data | Campaign package | Modifiers are keyed by monster id (`devdocs/MONSTER_MODIFIERS.md`) |
| Town script library: barred doors, loot once, garrison posts, dead-for-good bosses, stables, fallen state | **New work (M)**, Lua | Campaign scripts | Eleven maps, about 250 doors |
| Spawn points on a fallen map roll Baa's people | **New work (S)** | Map spawn code, or a script call | Otherwise archers respawn in a town with no free humans |
| Check that a family summoned but never placed on a map gets its model; if not, a preload list | **New work (S)** | Actor model loading | MM7 and MM8 defenders are on no MM6 map |
| A ward that heals allies inside it, if `castNext` with a healing spell does not reach them | **New work (S)** | `game/gameplay/ActorBehaviorRuntime.cpp` | Stone's and Humphrey's signatures |
| The bell, the reserve, meters and the `experience` field | See BATTLES.md | | |

## Open questions

None. Archibald's Signet is in BALANCE.md, "Final numbers", as sized here.
