# The Hive as home

## Summary

Home is the front third of the Hive: the entry rooms, the Great Chamber and the south-east cave. The Great Chamber
is a concourse with the Hive Gate in the middle and every daily service one door away. The Queen stays in her own
chamber at the far north end; the Queen's Way carries the party to her and back, and the halls between (the Deep)
stay sealed until Act 5. Services use what the engine has: house doors for training, healing, food and trade;
people to walk up to for the Queen and the teachers. The map is `kg_hive`, the Map Studio copy of the Hive with
these edits; the inside of the siege is fought on it. Sweet Water is the yard and the Supreme Temple of Baa (`6t6`)
the second home. The Hive Gate has 19 destinations: 15 nests and 4 landings. New engine work: four small items.
Map work: about three weeks.

## The Hive today

Source: the Map Studio copy of `hive.blv` in `devdocs/map_studio/briefs/mm6_hive/L4/` (97.7 % match) and
`assets_dev/worlds/mm6/events/maps/hive.lua`. Sizes are in map units; the last number is the floor height.
Stems in this chapter are MM6's; the campaign plays its own copies, `kg_` plus the stem (IMPLEMENTATION.md).
Prices are from BALANCE.md, "Final numbers".

| # | Room (project id) | Size, floor | Today |
|---|---|---|---|
| 1 | Entry (`s76_entry`) | 576×576, 0 | Party start. The south wall is the exit to Sweet Water |
| 2 | Flush lock (`s1_lock`) | 896×1408, 0 | Skull pile, a scroll, the plates of the flush trap |
| 3 | Gallery (`s3_gallery`) | 512×1029, 0 | Ends on a ledge 768 above the Great chamber. East door to a stair |
| 4 | Great chamber (`s4_hall`) | 4094×4062, -768 | Domed. Four pits, a hatch over a deep shaft |
| 5 | South-east cave (`s28_cave`) | 3120×2368, -1569 | Foot of the Gallery stair. Locked cell and East cell beside it |
| 6 | Lower tunnels | about -1500 | Under the pits: Store, two cells, Keg room, eight small cells, a cave |
| 7 | North corridor (`s39_corridor`) | 256×2977, -768 | Level with the Great chamber. Ends at a crossing of three doors |
| 8 | West, Great north and East hall | 1756×1873, 4032×2378, 1740×2205; -1536 | A row of three halls, down steps from the crossing |
| 9 | Guard room (`s65_*`) | small, to -2080 | Behind the East hall's key door (item 2190) |
| 10 | Reactor chamber and ring (`s79_*`) | 5376×5760, -2256 | The Reactor on a dais inside a ring wall |
| 11 | Queen's chamber (`s77_queen`) | 1792×890, -2256 | The Queen, and an alcove with the final exit |

```
Sweet Water
    |
  Entry - Flush lock - Gallery --ledge, drop 768--> GREAT CHAMBER - North corridor - crossing
                          |                         4 pits, hatch                    | west: cave
                       stair down                        |                           | east: 8 cells
                          |                         lower tunnels                    | north: steps down
                    South-east cave                                                  v
                    Locked cell, East cell              West hall - Great north hall - East hall
                                                                                         | key door
                                                                         Guard room - Reactor and ring
                                                                                         | gate
                                                                                  Queen's chamber
```

100 rooms, 28 doors, 5 chests, 44 spawn points, two placed monsters (Reactor 647, Queen 646). From the Entry to the
Queen is about 23,000 units in a straight line. The ledge and the pits are one-way drops; the ways back up are the
Gallery stair and the flush, which throws the party to the Entry.

## How a service opens

- **House door.** A wall face runs `evt.EnterHouse(id)` (`luaEnterHouse`, `game/events/EventRuntime.cpp`). The house
  row's type picks the screen: shop, temple, training, tavern (`resolveHouseServiceType`,
  `game/gameplay/HouseInteraction.cpp`). Used for what only houses have: levelling, healing, food, trade.
- **Walk-up person.** A placed actor with `npc_id` (`game/maps/IndoorSceneYml.cpp`) opens talk on a click
  (`openNpcDialogue`, `game/indoor/IndoorGameView.cpp`), with six topic slots per `npc.txt` row. Used for quests,
  Molts and teaching. One teacher holds every rank through the "teach the next rank" topic (README.md).

Hive houses open over the live room, not a picture (`dialogueScenePolicy` in `game/tables/HouseTable.h`, as MM9's
rows in `assets_dev/worlds/mm9/data_tables/vendors.txt`), with the keeper standing at the door as a placed actor.

## The Hive as home

Rule: what the party uses on every visit is in the Great Chamber or one door from it. Nothing is placed beyond the
north door.

| Today | Becomes | Who is there |
|---|---|---|
| Entry | The Mouth | Nobody. Arrival from Sweet Water |
| Flush lock | The Rendering Floor | Renderer |
| Gallery | The Gallery, with a new stair down | Nobody |
| Great chamber | The Great Chamber: Hive Gate on the hatch, Brood Pool in the north-west pit, Ember Pit in the north-east pit | Voidseer, Broodwarden, Flamekeeper |
| New room, west wall | The Fleshforge | Fleshwright |
| New room, east wall | The Chamber of Whispers | Keeper of Whispers |
| South-east cave | The Training Pit | Pit Warden, Talonmaster |
| Locked cell, East cell | The cells | Prince Nicolai from Act 2 |
| North corridor | The Queen's Way | Nobody |
| Queen's chamber | The Queen's chamber | The Queen |
| North halls, guard room, reactor | The Deep, sealed | Nobody until Act 5 |

### The cast

| Title | Name | Room | Look and model | Greeting |
|---|---|---|---|---|
| The Queen | none | Queen's chamber | As she is. `mm6_qfi.glb` | "You are awake, little ones. We spent heat to make you. Repay it." |
| Pit Warden | Garrak | Training Pit | Huge, scarred, one horn broken. `hh_pitlord` | "Into the pit. You leave stronger or you leave in pieces. Both feed the Hive." |
| Talonmaster | Vessk | Training Pit | Lean, long-armed, never still. `hh_kreegan_trooper` | "Steel is a crutch for soft hands. Show me your claws." |
| Flamekeeper | Azhul | Ember Pit | Ash-grey, glowing seams. `hh_conductor` | "The fire remembers the ship. Sit close. Closer." |
| Broodwarden | Ysh | Brood Pool | Broad, slow, wet to the elbows. `hh_brood` | "Hurt again? Into the pool, small one. The pool keeps what you lose." |
| Voidseer | Thael | Hive Gate | Tall, eyeless, hooded. `hh_hierarch` | "The gate opens where we have a nest. Elsewhere there is only the dark." |
| Fleshwright | Morgh | Fleshforge | Squat, tools on a harness. `hh_forgemaster` | "Hold still. It only hurts until it is yours." |
| Keeper of Whispers | Ilsh | Chamber of Whispers | Thin, pale, speaks under its breath. `hh_noble` | "Quietly. The books listen. Which will you carry?" |
| Renderer | Gorm | Rendering Floor | Fat, stained, always chewing. `hh_drudge` | "Steel, cloth, gold cups. All of it melts. Tip it out." |
| Lorekeeper | Ranek | Sweet Water | Old, grey, wings folded. `mm6_wdm.glb` | "Sit. The stars we fell from are still up there. Think before you bite." |

The `hh_` models were made for Hesper. They are installed for this world from their sources, so the campaign never
needs the Hesper package mounted (IMPLEMENTATION.md owns how). A few drudges and devils walk the Great Chamber as
scenery.

Who teaches what (CLASSES.md): Vessk the body skills, Azhul Hellfire, Ysh Brood, Thael Void, Ranek the mind skills.
Morgh teaches nothing: Grafting has no ranks.

### The Queen's chamber

- Room `s77_queen`, unchanged. The Queen is the placed actor she already is, made talkable and immobile.
- The Queen's Way: a plate just inside the North corridor moves the party to the alcove beside her. The alcove's
  back wall, the old final exit, moves them back. The flush already moves the party inside the map (`hive.lua`,
  event 16).
- Six topic slots: the Mandate (the story quest), Directives (reports the next finished side quest), What is owed,
  Molt as a fighter, Molt as a caster, and one story topic at a time (STORY.md, "What starts each act"):
  - "The heir": given when two of the three Act 2 counters are settled.
  - "The fourth crystal": offered from the start of Act 3. Taking it starts the defence on the next entry into
    `6t6`.
  - "Let them come": offered once the Oracle is silenced. Taking it starts the siege.
- What is owed: one script pays every finished, unpaid quest (gold, grafts, items) and marks it paid, with a pair
  of QBits per quest. No chest to manage.
- Molts: the two topics show only when a Molt quest is done and act on the selected character
  (`evt.SetPlayerClass`). CLASSES.md owns the rules.
- Her lines: "It is done. What you are owed is beside us. Take it." / "Nothing new. The Hive is fed. Go and grow."
- At a Molt her words are CLASSES.md's. First Molt: "That shell is too small for you. Choose what you become. We
  do not ask again." After it: "You are not little ones now." Warlord: "A soft one wore this name. It is ours
  now. Carry it to their walls." Hierarch: "A dead mind was in the stone. It is quiet now. Speak for us."

### The Training Pit

A Training house in the south-east cave, opened from the sand floor beside Garrak. Price: level × 20 × training
tier (`trainingPrice`, `game/items/PriceCalculator.cpp`). No level limit: a Training row with 65535 in Notes(2)
(`game/tables/HouseTable.cpp`). The pit sells no skills: the teacher of a skill sells the skill and every rank of
it, 500 gold for the Basic lesson (README.md, CLASSES.md). Vessk teaches beside it.

### The Fleshforge

A new room off the west wall, about 1024×768. A fixed-stock shop: Soft grafts in Act 1, Hardened from Act 2, Elder
from Act 3, Royal from Act 4. "Make a graft of this" is a talk topic of Morgh that takes an artifact or a trophy
and a fee. GRAFTS.md owns stock and conversion.

### The Chamber of Whispers

A new room off the east wall, about 768×768. One spell book shop for all three schools: Basic books from the
start, Expert from Act 2, Master and Grandmaster from Act 3. SPELLS.md owns the stock.

### The Renderer

The first room inside the door, so loot is tipped out before anything else.

- Buys everything at 25 % of its value (house value 2); Merchant improves it. An artifact pays 5,000, a relic 7,500.
  A shop that buys at all already buys every item with a value (`canSellItemToHouse`,
  `game/gameplay/HouseServiceRuntime.cpp`).
- Sells a few plain potions.
- Sells food through a second house beside him, the Trough (a Tavern row, house value 10): a sleep 10, filling the
  packs with food 10.
- Sells no reagents or bottles: those are human goods and come from the quartermaster in `6t6`.

### The Brood Pool

A Temple house opened from the pool's surface, with Ysh beside it. Donations are off. Prices follow
`templeHealPrice` in `game/items/PriceCalculator.cpp`:

| Service | Hive (value 5) | Baa nest (10) | Town nest (15) |
|---|---|---|---|
| Heal wounds and common conditions | 5 | 10 | 15 |
| Raise the dead, undo stone | 25 | 50 | 75 |
| Restore the eradicated | 50 | 100 | 150 |

The engine raises these the longer the condition has lasted. A party that dies wakes beside the pool and keeps its
gold: `partyDeath` in the world's `world.yml` (IMPLEMENTATION.md).

### The Hive Gate

A ring on the sealed hatch in the middle of the Great Chamber, tended by Thael. Clicking it opens the same list as
the Void spell Hive Gate: the Town Portal screen with a private Kreegan group in `town_portal_switch.txt`, one QBit
per destination, all on one page (SPELLS.md; IMPLEMENTATION.md, E13). One list, two ways in.

- A **nest** has services. A **landing** is a ring and nothing else.
- Every nest and landing has a ring that only sends the party home (`evt.MoveToMap`). The party arrives on the
  Hive's ring.
- The gate is free and takes no time. No nest can be lost.
- A Baa temple becomes a nest, and its ring opens, when its quest ends; the first visit is on foot (README.md).
  The Supreme Temple is the one exception.
- In Act 5 the Hive's ring is shut; anything that brings the party home lands at the Hive door.

The 19 destinations: 15 nests and 4 landings (the Abandoned Temple starts as a fifth landing). "Act 2 begins" and "Act 3 begins" are the events in STORY.md, "What
starts each act": the first Molt, and the end of the second meeting with the Four.

| Destination | Kind | Map | Opened by | Act |
|---|---|---|---|---|
| Abandoned Temple | Landing until "First nest" ends, then a nest | At the temple's door on `oute3` while a landing; in the entry hall of `6d02` as a nest | Open from the start: the Queen's first gate | 1 |
| New Sorpigal | Nest | `oute3` | The town falls | 1 |
| Temple of Baa | Nest | `6t1` | "The house on the road" ends | 1 |
| Supreme Temple of Baa | Nest | `6t6`, inside the temple | Act 2 begins | 2 |
| Misty Islands, south shore | Landing | `oute2` | Act 2 begins | 2 |
| The Arena | Landing | `zarena` | The Prince of Thieves has submitted. Works on the seventh day only, before and after "The Proving" (DUNGEONS_MID.md) | 2 |
| Mist; Bootleg Bay; Darkmoor | Nest | `oute2`; `outd2`; `outc3` | Each when it falls | 2 |
| Devil Outpost | Landing | `zdwj02`, inside the cave | Act 3 begins | 3 |
| Eel Infested Waters, eastern island | Landing | `oute1` | Act 3 begins | 3 |
| Superior Temple of Baa | Nest | `6t7` | "The Traitor's Proof" ends | 3 |
| Silver Cove; White Cap; Blackshire; Kriegspire | Nest | `outd1`; `outc1`; `outb2`; `outb1` | Each when it falls | 3 |
| Paradise Valley; Free Haven; Castle Ironfist | Nest | `outa2`; `outc2`; `outd3` | Each when it falls | 4 |

The Misty Islands and the Eel Infested Waters cannot be walked to, the Arena has no door on any map, and the Devil
Outpost is the Hive's own post (README.md). A town's ring stands at its nest (TOWNS.md).

Requests left out, because the party can walk there and a vassal lair is not a nest:

- Hall of the Fire Lord (`6d04`), Silver Helm Stronghold (`6d12`), Lair of the Wolf (`6d17`), Corlagon's Estate
  (`6d11`), Gharik's Forge (`6d18`), Castle Kriegspire (`cd3`), Castle Darkmoor (`cd2`).
- Free Haven Sewer: reached by the cult's tunnel from `6t6`.

### The cells

- The Locked cell (1120×1136) is the Prince's cell. From Act 2 Prince Nicolai stands in it, a walk-up person with
  two or three lines ("I am not afraid of you. My uncle will come."). He is hidden until then.
- The East cell (1792×905) is the Reliquary: a plinth for each memory crystal and each fallen town's trophy, shown
  when its QBit is set (`evt.SetSprite`; the crystal decoration `mcryst01` exists in `6t6`).

### The reactor rooms

Closed until Act 5. The three doors of the crossing, the East hall's key door and the door between the ring and the
Queen's chamber stay shut, and no key exists. BATTLES.md opens them.

## Removed, switched off, kept

| Original | In `kg_hive` |
|---|---|
| 44 spawn points of hostile devils | No spawning. The points stay as anchors for BATTLES.md |
| Flush trap (events 16, 17, 19, 22, 29, 56, 58; timers 51, 54, 57) | Removed |
| Switches 31, 33, 34, 36, 50 | Removed in the home part, kept in the Deep |
| Five chests, the key, the scroll, the keg | Removed |
| Final exit (event 60) and its award | Replaced by the way back from the Queen |
| `hive_mmmerge.lua`: reactor damage, Queen killed, ending films | Does not reach `kg_hive`. BATTLES.md reuses its bad ending for "defeat by fire" |
| Monster columns of the `map_stats.txt` row, refill every 7 days | No monsters, no refill |

Must stay for Act 5: every room of the Deep, the doors of the reactor ring, the Reactor and the Queen as placed
actors, and the road from the Mouth to the Great Chamber, which the Four take. All people are placed from the start
and hidden by script: adding actors later changes the layout identity and resets the saved map
(`devdocs/SAVED_MAP_STATE_IDENTITY.md`).

## Map changes

The map is `kg_hive.blv`, shown as "The Hive", with its own `map_stats.txt` row and no base map. MM6's `hive.blv`
is untouched. Work in a copy of the Map Studio project (its `NOTES.md`: the project files are the source, edited by
hand; do not rerun `gen/`), built with `oymap build`. Until that rebuild exists, the first milestones use a plain
copy of MM6's `hive.blv` as `kg_hive`, with the cast placed by script.

| # | Edit | Size |
|---|---|---|
| 1 | Copy the project under the new id; map row; arrival from `outa1` | S |
| 2 | Stair from the Gallery ledge to the Great Chamber floor | S |
| 3 | Cap two pits and the hatch; gate ring and arrival point on the hatch | S |
| 4 | North-west pit into the Brood Pool, north-east pit into the Ember Pit | S |
| 5 | Fleshforge: new room and door, west wall | M |
| 6 | Chamber of Whispers: new room and door, east wall | M |
| 7 | Queen's Way plate and the way back; seal the Deep | S |
| 8 | Rendering Floor: remove the trap, keep the skulls, add the Trough door | S |
| 9 | Training Pit, Prince's cell, Reliquary: dressing and plinths | S |
| 10 | Remove spawns, chests and items; place ten people and the scenery devils | S |
| 11 | Lights for the home rooms and a new lighting bake | M |
| 12 | New playtest script (the old one walks the dungeon) | M |

Optional (M): a second stair from the Great Chamber's south-east corner straight down into the Training Pit, which
lies beside and below it.

## Markers for BATTLES.md

| Marker | Map | Where |
|---|---|---|
| `gate_hall` | `hive` | The Great Chamber, at the foot of the Gallery stair. The party itself is put on the gate ring, 1,500 units north of it |
| `reactor` | `hive` | The Reactor's dais in the reactor chamber. The Reactor stands at (4416, 22464, -2128) |
| `queen` | `hive` | The Queen's chamber. The Queen is at (3328, 26880, -2256) |
| `tunnel` | `6t6` | The tunnel room (768×768) west of the entry hall, at the cylinder, about (-3072, 3072, 2048). The Four come up here |
| `door` | `6t6` | The entry hall, at the mouth of the passage from the tunnel room, about (-2464, 2560, 2048) |
| `side` | `6t6` | The door of the south-west rooms (event 4), on the upper level of the nave, across from the long corridor |
| `nave` | `6t6` | The floor of the great hall under the long corridor (4992×2112): the eight priests' post |
| `cell` | `6t6` | The first cell of the east wing (512×544): through the nave's east door (event 8), then the cell's own door (event 9) |
| `crystal` | `6t6` | The raised north end of the bottom chamber, at the crystal, (0, 2016, 96) |
| `road` | `outa1` | On the south slope below the plateau, about (-14400, 10500), 4,500 units south of the Hive door |
| `ridge` | `outa1` | The lip of the plateau above that slope, about (-14400, 14000), 1,000 units from the door |
| `gate` | `outa1` | The Hive door, where the party steps out, (-14355, 15010, 3841) |

## Sweet Water

`outa1` is already Kreegan ground: all 20 of its spawn points are Demon or DemonFly (`map_stats.txt` row 137). The
Hive stands on a plateau (height about 3,840) in the north-west corner. By the height map of `outa1.odm` the
plateau ends in a cliff to the east and a canyon to the north; the one walkable way up is the south slope. The
south edge of the map leads to Paradise Valley and the east edge to Kriegspire (`outdoor_travels.txt`).

| Thing | Where | In the campaign |
|---|---|---|
| The yard | The plateau in front of the Hive door | Safe. Scenery devils |
| Lorekeeper | By the fountain on the plateau, about 2,400 west of the door | Teaches the mind skills. Inside the Hive in Act 5 |
| Gate arrival | None outdoors | The ring is inside. Only in Act 5 does a return home land at the door |
| Well and two fountains | Village, plateau, south-west | Today 200 poison damage (`outa1.lua`, events 100, 101). Harmless to Kreegans |
| The +50 fountain, obelisk, pedestal, chest | Elsewhere | Unchanged |
| Burnt village, burnt tavern | East of centre, south-west | Ruins. The two standing houses (1216, 1231) and the three humans who live here are removed |
| Reserved for Act 5 | The plateau and the south slope down to about Y 9000 | Nothing new is placed there. BATTLES.md designs the battle |

## The Supreme Temple of Baa as second home

The Gate reaches `6t6` from the first Molt and arrives inside, so the party never crosses Hermit's Isle (`outa3`).
The temple is entered at the top. Its entry hall (832×2176) has a store-room wing to the east and the tunnel room to
the west; a long corridor (3840×736) runs from the hall to the nave, the upper level of the temple's one tall
chamber. The crystal (`mcryst01`, event 32) and Slicker Silvertongue (the map's one placed actor, hidden until
Act 3) stand at the north end of that chamber's floor, reached from the nave by the west stair.

| Who | Name | Where | Does | Greeting |
|---|---|---|---|---|
| High priest | Corwin Ashgrove | The long corridor, where it looks into the nave | News of the Four and of the human world. No quests | "Great ones! The temple is yours, as it always was. Ask, and I will tell all I have heard." |
| Baa quartermaster | Tobias Marrow | East anteroom (1376×768) | Sells reagents, bottles and rings, restocked weekly; no ring "of the Fist" above +3. Buys at the factor's rate | "Masters! Fresh goods from Free Haven, bought with clean hands. Not mine. Please, look." |
| Baa tutor | Elspeth Crane | East back room (1408×512) | Merchant, Identify Item | "Oh! No, no, an honour. I will teach whatever you wish." |
| Baa tutor | Hobb Latchkey | East back room | Disarm Trap, Alchemy | "Wires, needles, a drop in the cup. The humans love their traps. I know every one." |
| Acolytes | unnamed | Entry hall, by the gate ring | Nest services, with training to level 60 | "At once, masters." |

**The cult's tunnel.** Its mouth is the tunnel room: 768×768, at the end of a short passage from the west wall of
the entry hall, about 1,100 units from the gate ring. The party sees a stone cylinder standing in the middle of the
room; the cursor names it "Cylinder". Using it (`6t6.lua`, event 31) puts the party in the Free Haven Sewer at
(-9110, -5381, 17) and sets QBit 1200, which switches on the sewer's own cylinder for the way back. Marrow's
porters trade through it. In the defence of the fourth crystal the Four come up it (marker `tunnel`).

Models: `mm6_cle.glb`, `mm6_mep.glb`. The temple's 99 spawn points (clerics, devils, fire elementals) are friendly
staff.

## Lesser nests

The lesser Baa nests are `6d02`, `6t1` and `6t7`, and no others.

| | Baa temple nest | Fallen-town nest |
|---|---|---|
| Heal | Temple house, value 10 | Temple house, value 15, behind the town's old temple door |
| Sell | A Baa factor buys at 20 % of value (house value 3) and sells nothing | The same, behind one old shop door |
| Food and sleep | Tavern row, value 15: a sleep 23, filling the packs 34 | The same, sold by the Renderer's agent at the nest's trade door. No fourth door |
| Gate | A ring, to the Hive only | A ring, to the Hive only |
| Training | Level × 30 × training tier, to level 15 in `6d02`, 30 in `6t1`, 60 in `6t7` and `6t6` | The same price, to 15 in New Sorpigal, 30 in Act 2 towns, 45 in Act 3 towns, 60 in Silver Cove, Free Haven and Castle Ironfist |
| Teachers, books, grafts, Molts, rewards | Never | Never |

A fallen town needs no new building: its script points the old doors at the nest's house rows (TOWNS.md).

- **Abandoned Temple (`6d02`, New Sorpigal).** An entry hall (1152×1824), a stair down to a crossing with a door
  each side and a room of 1024×1792 behind each; beyond, a cave slope into caverns of bats, cobras and spiders and
  the cages. It is the Queen's first gate, open from the start. While the spiders hold the temple it is a
  landing: the party arrives outside, at the temple's door on `oute3`, where a ring leads home
  (DUNGEONS_EARLY.md). When "First nest" ends it is a nest and the ring stands in the entry hall: pool and food
  in the west room, the factor and Andover Potbello in the east room.
- **Temple of Baa (`6t1`, Castle Ironfist).** An entry room (1408×896), a short neck, then a nave of four bays of
  about 4000×3500 around a central dais, and an upper temple where a hundred skeletons rise. Nest: all in the entry
  room and the neck, so the nave stays as DUNGEONS_EARLY.md wants it.
- **Superior Temple of Baa (`6t7`, Kriegspire).** An entry room, then a rotunda (2304×2080) with eight doors and
  four rooms of about 1024×1024 right behind them. A ready hub: ring in the rotunda, pool, pit, factor and food in
  the four rooms.

**Temple Baa houses.** The house "Temple Baa" stands on six town maps: `outd3`, `outd2`, `outc2`, `outc3`, `outb2`
and `outa2` (TOWNS.md). While the town stands, that door still opens: its cleric heals for 10 (a Temple row,
value 10) and says one line. It has no ring, factor, training or food. When the town falls it is the town nest's
temple door.

## Rows needed

| Kind | Rows | Notes |
|---|---|---|
| Map | `kg_hive` | No monsters, no base map |
| Houses, Hive | Training Pit, Brood Pool, Fleshforge, Chamber of Whispers, Rendering Floor, Trough | Training (value 20, no limit), Temple (5), two fixed-stock shops, shop (2), Tavern (10) |
| Houses, each nest | Pool, pit, factor, food | Temple (10; 15 in a town), Training (30, with its limit), shop (3), Tavern (15) |
| Houses, `6t6` | The four nest rows and the quartermaster's store | |
| House, standing towns | One Temple Baa row for the six doors | Temple, value 10 |
| Gate list | The 19 destinations, and the Hive itself for the spell | The private Kreegan group of `town_portal_switch.txt` (SPELLS.md; IMPLEMENTATION.md, E13) |
| NPCs, Hive | The Queen, Garrak, Vessk, Azhul, Ysh, Thael, Morgh, Ilsh, Gorm, Prince Nicolai | Ten rows |
| NPCs, elsewhere | Ranek; Ashgrove, Marrow, Crane, Latchkey | Five rows. Silvertongue (1089) and Potbello (786) exist |
| Actors | Ten in `hive`, one in `outa1`, four in `6t6`, scenery | In the scene files |

Ids come from the ranges in IMPLEMENTATION.md.

## New engine work

| Item | Size | Where | Why |
|---|---|---|---|
| The "teach the next rank" topic (IMPLEMENTATION.md, E16) | **New work (S)** | `game/gameplay/MasteryTeacherDialog.cpp` (CLASSES.md has the detail) | One teacher holds every rank of up to five skills in six slots |
| The Hive Gate's private group, opened by the spell and by a map event (IMPLEMENTATION.md, E13) | **New work (S)** | `game/ui/GameplayUiRuntime.cpp`, `game/events/EventRuntime.cpp` | The ring and the spell share one list of 19. Only the spell opens the Town Portal screen today |
| Map Studio: a prop as an event source; talkable friendly actors in a project | **New work (S)** | `openyamm-studio/` | Pool, gate ring, keepers. The Hive project's `NOTES.md`: a decoration with an event cannot be written today |
| Talk portraits | **New work (S)**, art | Picture column of `npc.txt` | Ten Kreegans, the Prince, four cultists |

Already there: a shop that buys every item, training with no limit, waking at the pool with the gold kept, and the
campaign's own copies of shared maps (IMPLEMENTATION.md).

## Open questions

1. Act 5 inside: from `gate_hall` to `reactor` is about 20,000 units of walking through eight doors, steps and the
   guard room's ramps. Whether a `run` order crosses that was not checked. The old hatch and deep tunnel under the
   gate ring are a shorter road to the north halls, if BATTLES.md wants the Four to break through there.
2. `6t6`: whether attackers can drop from the nave straight to the crystal's floor, or must take the west stair,
   was not checked in the geometry.
