# MM6 (Enroth) Arcane guild survey

This survey is for the Arcane magic guilds in New Sorpigal (`oute3.odm`, map 151) and Free Haven (`outc2.odm`, map 144),
and for the houses of the Arcane teachers. Decisions: [study section 9](../../../../../devdocs/plans/SPELLBOOK_EXPANSION_STUDY.md).
The machine-readable results are in [sites.yml](sites.yml). The pictures are in `pictures/`. The scripts that produced
everything are in `tools/`, and their raw output is in `data/`. Nothing outside this folder was changed.

Coordinates are world units. Yaw 0 points along +X (east) and 90 along +Y (north). A door's yaw is the direction its
outward normal points. `tools/run_tours.sh` takes the captures (isolated game, screenshot tour, `render hud off`).

## Style

### How the guild buildings are made

Each guild is **one BModel**, with the door event on a single door-textured face. A small **sign BModel** stands next to
it and carries the hint event (a `nil` handler with the house name). The Self guild is the exception, with two BModels.
Bounds below are measured from vertices, because the ODM header bounds are not world boxes.
Data: `data/guild_style.json`.

| Town | Guild (house) | Event | BModel | Footprint x × y | Height (z) | Faces | Door (texture, centre, faces) |
|---|---|---|---|---|---|---|---|
| New Sorpigal | Initiate Guild of the Elements (1214, Elemental Guild) | 21 (+22 on sign BModel 16 `SgnElmAllS`) | 48 `MagicGS` | 768 × 768 | 640 (672..1312) | 58 | `THLgDr`, (-5384, -1176, 800), south |
| New Sorpigal | Initiate Guild of the Self (189, Self Guild) | 25 | 83 `SmKeepFrnt` + 82 `SmKeepBck` | 1600 × 800 + 1536 × 512 = 1600 × 1312 | 512 / 768 (576..1344) | 54 + 52 | `RHDR2`, (-13952, -584, 702), south, at the back of an arcade |
| Free Haven | Adept Guild of Fire (133) | 30 | 3 `guild_fireW` | 896 × 896 | 480 (160..640) | 61 | `STRDR2`, (792, 4592, 320), west |
| Free Haven | Adept Guild of Air (139) | 32 | 14 `guild_airE` | 768 × 1024 | 416 (224..640) | 63 | `GBDOR`, (-944, 5232, 384), east |
| Free Haven | Adept Guild of Water (145) | 34 (+35 on 111 `shopsignS`) | 4 `guildwaterW` | 1152 × 1280 | 448 (0..448) | 62 | `GBDOR`, (3280, 1792, 128), west |
| Free Haven | Adept Guild of Earth (151) | 36 | 23 `Guild_earthS` | 960 × 768 | 480 (256..736) | 53 | `TAVLGDR`, (2896, 7904, 416), east |
| Free Haven | Adept Guild of Spirit (157) | 38 | 20 `clericcomboN` | 1280 × 1024 | 512 (320..832) | 49 | `STRDR2`, (-1784, 11448, 448), north |
| Free Haven | Adept Guild of Mind (163) | 40 | 73 `Element` | 768 × 768 | 448 (256..704) | 57 | `GBSMDR`, (3648, 16504, 416), west |
| Free Haven | Adept Guild of Body (169) | 42 (+43 on 65 `sign A`) | 43 `Guild_bodyN` | 1280 × 1280 | 400 (256..656) | 62 | `GBDOR`, (2872, 6264, 400), north |

Face textures by role. These are face counts from a normal-based split: wall means vertical, roof means facing up above
the base, floor/step means facing up at the base.

- **Elements (NS):** walls `THle` 11, `Thre` 11, `mystryA` 4, `THctr` 3, `THUniq2` 2, `THctrW2` 2 (window), `Pxshings`
  2; roof `Pxshings` 14, `mystryA` 4; door `THLgDr`. It is red brick and half-timber with carved figure friezes, a
  stained-glass fanlight and a shingle roof ([capture](pictures/oute3_guild_elements_ns.jpg)).
- **Self (NS):** walls `RHCTR` 23, `RHCTRW` 8 (window), `Cedsqrdk` 8, `RHLE` 4, `RHDR1` 1; roof `Cedsqrdk` 3,
  `BemHwal1` 1; door `RHDR2`. It is a red half-timber keep with an arcade and a shingle roof
  ([capture](pictures/oute3_guild_self_ns.jpg)).
- **Free Haven:** these buildings share a "magic" kit. It has grey or dark brick walls (`GBCNT`, `GBRT`, `GBLFT`,
  `GBEND`, `GBLFTW`/`GBRTW` with window), `BemStarA` star-pattern bands, school emblem panels (`ELEMFIRE`, `ELEMAIR`,
  `ELEMERTH`), `TRIM`, the stucco set `STRLE`/`STRRE`/`STRCTR`/`STRWIN1`, plank porches (`BemBlLg`, `BCSRF`) and
  `Roof`/`ROOF1` roofs. Doors are `GBDOR`, `STRDR2`, `TAVLGDR` and `GBSMDR`. Captures: [Fire](pictures/outc2_guild_fire_fh.jpg),
  [Body](pictures/outc2_guild_body_fh.jpg), [Spirit](pictures/outc2_guild_spirit_fh.jpg),
  [guild quarter from above](pictures/outc2_guild_quarter_fh_above.jpg).

### Town building kit

Data: `data/kit.json`. "Shared" counts the buildings with a door event inside the town area that use each texture.

- **New Sorpigal** (26 buildings): white plaster and timber `PXSTRLE`/`PXSTRRE`/`PXSTRST`/`PxstrwB`/`PXSTRDR` on 12
  buildings, `PbTrM` trim on 9, `Pxshings` shingle roofs on 8, `BemHwal`/`BemHwal1`, the `TH*` brick and timber set
  (`THle`, `Thre`, `THctr`, `THctrW2`, `THLgDr`), `CedVWal1`, `T1wl5LEa`/`REa`, `plruf01`, `cbMxbrck`, the `RH*` red
  half-timber set and the `TAV*` tavern set. Only the guilds use `Cedsqrdk`, `RHDR1` and `mystryA` (the carved frieze).
- **Free Haven** (68 buildings): the brown stone `Pbr*` set (`Pbrle`, `Pbrre`, `Pbrst`, `Pbrwn`, `PbrleW`/`PbrreW`,
  `Pbrdr`/`Pbrdr1`) on 34 buildings, `pbRoof` on 24, the `GB*` grey brick set on about 20, `STRROOF1`, `cbMxbrck`,
  `STR*` stucco, `Roof`/`ROOF1`, `BemV`. Only the guilds use `ELEMFIRE`, `ELEMAIR`, `ELEMERTH`, `BemOb1`, `BemVwal1`,
  `BdkSH32b`, `BdkSV16a`, `BemBlLg`, `CedHWal`, `Cedsqrdk`, `gset05`, `gset07`, `STRCTCLM`, `STRLEW`, `STRREW`,
  `TAVLGDR` and `6wtrtyl`.

## Guild sites

Method (`tools/site_finder.py`): rasterise every BModel face, decoration, spawn point (+384) and water or shore tile at
32 units. A candidate square must be clear of them over the footprint plus a margin. No road tile may lie under the
footprint, the terrain vertex range over footprint and margin must stay within a limit, and one side must face a road
within about 768. Candidates are ranked by distance to the town core and spaced 1200 apart, and then reviewed by hand
on the plan and in the game (`tools/probe.py` lists what is near a site).

### New Sorpigal

New Sorpigal's guilds are small: Elements is 768 × 768. Trees cover all of the grass, the dirt plaza north of the town
rises from 160 to 640, and the streets are dirt trails (tiles 1-89, the pink tint on the plan). With these limits a
**768 × 768** building and a 128 margin fit only on the grass at the foot of the plaza. A 1024 square fits only on the
trails and in the town square itself, where it would block the route north.

Plan: [pictures/oute3_plan.png](pictures/oute3_plan.png). The magenta squares are the proposals; the line shows the door
direction.

| Rank | Site | Centre (x, y) | Ground z | Footprint | Terrain z (with margin) | Door yaw | Nearby | Why |
|---|---|---|---|---|---|---|---|---|
| 1 | NS-A | (-6516, -4588) | 161 | 768 × 768 | 160..192 (160..256) | 90, north onto the plaza | backs of houses 1303/1316 164 S; tree 276 N; Blades' End 1140 S; Elements guild ~3500 NE up the trail | the magic buildings stand around the plaza (Temple, both guilds); grass, off every trail |
| 2 | NS-B | (-12532, -4588) | 161 | 768 × 768 | 160..192 (160..256) | 90, north onto the plaza's west arm | backs of houses 1228 (Isao, Fire Expert) and 1243 (Taro, Earth Expert); trees 252 E and 418 W; fountain 739 E; Self guild ~4000 NW | mirror of NS-A on the side of the Self guild trail, behind the row where the magic Experts live |
| 3 | NS-C | (-4724, -8556) | 160 | 768 × 768 | 160 (160) | 180, west to the ring road ~650 | house 1430 244 N, 1339 676 W; palisade 912 S; a peasant actor starts inside | perfectly flat, but outside the ring road and away from the guild plateau |

Captures: [NS-A from the plaza](pictures/oute3_site_ns_a_street.jpg), [NS-A from above](pictures/oute3_site_ns_a_above.jpg),
[NS-B from the plaza](pictures/oute3_site_ns_b_street.jpg), [NS-B from above](pictures/oute3_site_ns_b_above.jpg),
[NS-C from the street](pictures/oute3_site_ns_c_street.jpg).

### Free Haven

The Free Haven guilds have a median footprint of about 960 × 1024 and are 400-512 high. Ground in the town is dirt
(tiles 1-89), the roads are cobble tiles 198-233, and the hills west of the guild quarter are too steep. Search
settings: **1024 × 1024** footprint, 192 margin, rise of 128 or less.

Plan: [pictures/outc2_plan.png](pictures/outc2_plan.png).

| Rank | Site | Centre (x, y) | Ground z | Footprint | Terrain z (with margin) | Door yaw | Nearby | Why |
|---|---|---|---|---|---|---|---|---|
| 1 | FH-A | (-256, 11616) | 256 | 1024 × 1024 | 256..320 (256..320) | 90, north to the Adventurer's Inn street (~700) | Spirit guild 376 W; house 1481 208 E; Adventurer's Inn 1168 N; pond ~1000 S; peasant actor 56 starts at the centre | in the western guild quarter beside the Spirit guild; flat open dirt that no street crosses |
| 2 | FH-B | (7232, 7232) | 256 | 1024 × 1024 | 160..256 (160..256) | 0, east to the north-south street (~1000) | houses 1309 352 NE, 1390 480 N, 1296 565 NE; tree 410 NW; Earth/Body guilds ~4300 W | the largest free area in the centre (the commons east of the guild quarter); room for a bigger building |
| 3 | FH-C | (8940, 5028) | 136 | 1024 × 1024 | 96..224 (96..224) | 0, to the street bend (~320) | nothing built within 1500; tree 444 W; lake shore S | free grass by a street, but on the edge of town and with the most slope |

Captures: [FH-A from the inn street](pictures/outc2_site_fh_a_street.jpg), [FH-A from above](pictures/outc2_site_fh_a_above.jpg),
[FH-B from the east street](pictures/outc2_site_fh_b_street.jpg), [FH-B from above](pictures/outc2_site_fh_b_above.jpg),
[FH-C](pictures/outc2_site_fh_c_street.jpg).

## Teacher houses

### How emptiness was determined (`tools/empty_houses.py`, `data/empty_houses.json`)

For every door on the 15 MM6 outdoor maps, I took the map scripts (`<stem>.lua`, `<stem>_1.lua`, `<stem>_mmmerge.lua`,
with later `ReplaceMapEvent`s taking precedence) and kept the events whose handler calls `evt.EnterHouse(<house>)` for a
`House`-type row of `house_data.txt`. Each event was located on the scene's interactive faces and entities. A house
counts as occupied when any of these names it:

- an `npc.txt` row's *2D Location* column;
- the NPC list in `house_animations.txt`, which the game also reads as residents (`HouseTable::loadAnimationRows`);
- an `evt.MoveNPC(npc, house)` in any MM6, engine or ruleset script;
- MAW's `npc_extra_houses.yml`.

**Result: MMerge filled almost every MM6 house.** New Sorpigal (22 house doors), Free Haven (64), Castle Ironfist, Silver
Cove and Misty Islands have **no** empty `House` record. Only 9 house records have nobody living in them, and 7 of them
have a working door:

| Map | House | Event | Door | Faces | BModel | Picture |
|---|---|---|---|---|---|---|
| Blackshire `outb2` | 1264 | 50 | (-15952, 9584, 224) | east | `HouseM1E_1` | 444 (rich room) |
| Blackshire `outb2` | 1387 | 60 | (-13376, 11984, 224) | north | `houseP1N` | 438 |
| Paradise Valley `outa2` | 1261 | 53 | (-5280, 2376, 352) | north | `mid2 houseN_5` | 438 |
| Paradise Valley `outa2` | 1386 | 63 | (-8876, 784, 352) | north | `rich 1 houseN` | 438 |
| Mire of the Damned `outc3` | 1222 | 50 | (-19144, 8064, 384) | north | `StoreE` | 435 |
| Eel Infested Waters `oute1` | 1241 | 51 | (9568, 10288, 224) | north | `tavernE` | 436 |
| Eel Infested Waters `oute1` | 1326 | 57 | (13944, 10952, 432) | west | `poor 3W` | 440 |

(Castle Ironfist's 1215 is Archibald's library, a story room. Bootleg Bay's 1347 and the second `EnterHouse(1387)` in
`outd3` event 83 have handlers, but no face carries them.)

The user's "doors with nobody living there" are mostly **dead doors**: faces with a door texture and no event at all
(`tools/dead_doors.py`, `data/dead_doors.json`, after leaving out shops' side doors, stables and dungeon entrances). In
towns:

- Free Haven: BModel 22 `magic richW_1`, face 56 `GBDOR`, (544, 3520, 296), faces west into a recessed porch. It is in
  the guild quarter, 600 south of the Fire guild, and no face of the building has an event
  ([capture](pictures/outc2_house_magic_richw_fh.jpg)). BModel 125 `Mid 3 HouseN_2`, face 9 `Pbrdr1`, (6408, 9048,
  384), faces north onto the main street ([capture](pictures/outc2_house_mid3_housen2_fh.jpg)).
- Silver Cove `outd1`: four houses without any event. These are BModel 15 `mid 1W_1` (9536, -8936), 44 `Poor 2E_4`
  (11152, -11184), 63 `1 rich houseW` (9600, -8120) and 64 `1 rich houseS_1` (10476, -10920).
- New Sorpigal: none. The only BModels without events are walls, piers, bridges, the ship and the tavern's back part.

A dead door needs a new `House` row, a map event and a face binding (event plus clickable flag). The face events are part
of the map layout identity, so this resets that map's saved state. Free Haven's map changes for the guild anyway.

### Proposal

| Role | House | Door | Current state | Why |
|---|---|---|---|---|
| **Expert 1** (Free Haven) | new house on `outc2` BModel 22 `magic richW_1`, face 56 | (544, 3520, 296), yaw 180 | dead door, no event, no record | MM6 houses one Expert of each elemental and self school in Free Haven; this is a magic-styled empty house in the guild quarter, and the map is rebuilt for the guild anyway |
| **Expert 2** (New Sorpigal side) | Eel Infested Waters `oute1` house 1241, event 51 | (9568, 10288, 224), yaw 90 | empty `House` record, working door | New Sorpigal has no empty or dead door; this is the nearest empty house on the eastern side (a ship port); data only. See open point 1 |
| **Master + Grandmaster** | Paradise Valley `outa2` house 1386, event 63 | (-8876, 784, 352), yaw 90 | empty `House` record, working door | at the end of the western road (Free Haven > Blackshire > Paradise Valley), a late village that already houses the Dark Grandmaster (Su Lang Manchu, 1291) and the Master of Blaster; the building is a "rich house", but the picture is a poor room (438), so use 444 |
| Spare | Blackshire `outb2` house 1264, event 50 | (-15952, 9584, 224), yaw 0 | empty, rich room picture 444 | alternative for Master + Grandmaster, one map west of Free Haven; Blackshire has the shield, sword and mace Masters |
| Spare | Blackshire `outb2` house 1387, event 60 | (-13376, 11984, 224), yaw 90 | empty | alternative for Expert 1 that needs no map edit |

## How the MM6 magic teachers are housed

Run `tools/magic_teachers.py` (output in `data/magic_teachers.json`). Every MM6 school (Fire to Dark, Light and Dark
included) follows the same layout:

- **Two Experts, one in New Sorpigal and one in Free Haven.** For example, Fire has Isao Magistrus (866) in NS house
  1228 and Jack Van Imp (993) in FH house 1426; Air has Cheryl Duncan in 1456 and Zodahn Delphi in 1538. Light and
  Dark Experts live elsewhere (Silver Cove, Kriegspire, Frozen Highlands, Blackshire).
- **One Master who also teaches Grandmaster**, in another town: Jezebel (Fire, Misty Islands 1227), Caao Salem (Air,
  Misty Islands 1272), Harper Collins (Water, Misty Islands 1287), Revee Botania (Earth, Silver Cove 1507), Bishop
  Iquisitorio (Spirit, Castle Ironfist 1255), Thane Roper (Mind, Silver Cove 1523), Gilbert Hammer (Body, Silver Cove
  1525), Ki Lo Nee (Light, Eel Infested Waters 1226), Su Lang Manchu (Dark, Paradise Valley 1291). MM6 already has
  the user's "one teacher for Master and Grandmaster" arrangement.
- The **house** is a `House`-type row of `house_data.txt`. Its Map column holds the map id, its Picture a room picture
  (435-446), and it has no proprietor. It has a matching `house_animations.txt` row with the room video (`roompor*`,
  `roommid*`, `roomrch*`) and the teacher's NPC id in its NPC list. The map script has a plain handler:
  `RegisterEvent(n, "House", function() evt.EnterHouse(<house>) end, "House")`.
- The **NPC row** in `npc.txt` has the house in *2D Location*. Profession 13 (Teacher) is for Experts and 14
  (Instructor) for Masters. In the topic slots:
  - Experts have slot A = the Expert topic (1537 Fire ... 1553 Dark; `teacher_topics.txt` maps topic to skill, mastery
    and text), and slot B = "Location of <school> Master Teacher" (1585-1593, an `npc_topic.txt` hint topic).
  - Masters have slot A = the Master topic (1538 ... 1554), and for some schools slot C = a guild membership topic
    (1702 Air, 1704 Fire, 1705 Water, 1708 Spirit).
- The **Grandmaster topic** is not in `npc.txt`. `Global_mm6_mmmerge.lua` (`enrothGrandmasterTeacherTopics`) writes it at
  map load and on NPC enter: `{npc = 890, slot = 4, topic = 338}` (Fire). The topic is in slot 3 or 4, uses the shared
  GM topic ids 338-362, and can have an optional `qbit` gate.
- **Journal:** `tools/trainer_places.py` writes one `trainer_places.txt` row per teacher house with its door position,
  so rerun it after adding the teachers. `teacher_autonotes.txt` has rows only for MM7 and MM8 NPCs; no MM6 teacher has
  an autonote. The Ledger of Teachers (`teacher_ledger.yml`) works per continent.

For Arcane, that means: two Expert NPCs (profession 13, slot A = a new MM6-style Expert Arcane topic, slot B = a new
"Location of Arcane Master Teacher" hint), one Master NPC (profession 14, slot A = a new Master Arcane topic, optionally
slot C = an Arcane guild membership topic), one `enrothGrandmasterTeacherTopics` entry with the GM Arcane topic, house
and `house_animations` rows, and a `trainer_places.py` rerun.

## Open points

1. **New Sorpigal Expert.** In MM6, every school's second Expert lives in New Sorpigal, but New Sorpigal has no empty
   house and no dead door. There are three options:
   - (a) Eel Infested Waters 1241, as proposed (data only, but not in NS);
   - (b) a second, residence door on the new NS Arcane guild BModel. This is the precedent of house 1469: Donald
     Retzer, the Learning Expert, lives "upstairs" in the Self guild keep, event 64;
   - (c) a small extra house BModel next to the guild.
2. **Expert 1 needs a map edit.** It needs a new house id (`House` row and `house_animations` row) and an event on
   `outc2` BModel 22, face 56. Map scripts are exporter output, so the event goes in an overlay script such as
   `outc2_mmmerge.lua` or a new Arcane overlay. To avoid the edit, Blackshire 1387 works as is.
3. **Footprint in New Sorpigal.** Only 768 × 768 fits off the trails (NS-A and NS-B). A building the size of the Self
   guild (1600 × 1312) would need trees removed or would stand on the plaza trail. Both NS sites rise 96 to the north
   over the margin, so the building needs a plinth on its south side.
4. **Actors.** Peasant actors start inside FH-A (actor 56) and NS-C, and one starts 176 from FH-B. The map build should
   move them (for example with the scene overlay's `actor_position_overrides`).
5. **Trees in front of doors.** NS-A has a tree 276 in front of a north door, 212 east of the door line. Shifting the
   site 128-256 west keeps it clear.
6. **Side findings, not in scope:**
   - Sweet Water (`outa1`): the two house door faces carry events 50 and 51, which have no handler. The handlers 204
     and 205 (houses 1216 and 1231, where Slovang Arcanos and Brian Telemere live) are on no face, so both doors do
     nothing.
   - `outd3` event 83 (to Blackshire's 1387) and `outd2` event 59 (to 1347) are handlers that no face carries.
7. **Captures:** these were taken with the HUD off on the current build, in isolated runs with tour shots at party-foot
   positions. `pictures/raw/` was deleted after the 1600-wide JPEGs were made, and `tools/run_tours.sh` recreates it.
