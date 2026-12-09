# MM7 Arcane guild survey: Harmondale and the Bracada Desert

Survey of 2026-12-07 for the Arcane guild buildings in Harmondale (`7out02.odm`, map 63) and the Bracada Desert
(`7out06.odm`, map 67), and for the houses of the four Arcane teachers (2 Expert, 1 Master, 1 Grandmaster). Nothing in
the game was changed. Machine-readable data: [sites.yml](sites.yml). Pictures: [pictures/](pictures/). The scripts that
measured everything are in [work/](work/) (see "Reproduce" at the end).

Coordinates are world units. Yaw is in radians, 0 = east (+x), pi/2 = north (+y). A site's `door_yaw` is the way the
door faces; the party looks the other way when it stands at the door.

## Style

### Harmondale (the party's own castle town): seven guilds in a guild quarter

All seven Harmondale guilds stand together on a stepped hill north of the main road (y 14 900 to 19 900), each on its
own flattened terrace (z 288 to 640) above the town core at z 0. Each guild is **one BModel** (Mind: three) plus a
separate hanging-sign BModel (27 faces: `TRIM2_32a`/`TRIM2_32` frame, `sg<SCHOOL>` board, for example `sgFIRE`).

| Guild (house) | Door BModel | Footprint x × y | Height | Faces | Door event, door yaw |
|---|---|---|---|---|---|
| Adept Guild of Fire (129) | bm9 `FireGuild_W` | 672 × 928 | 640 (z 384 to 1024) | 64 | 17, faces west |
| Adept Guild of Air (135) | bm6 `AirGuild_S` | 912 × 656 | 520 (z 640 to 1160) | 64 | 19, faces south |
| Adept Guild of Spirit (153) | bm10 `SpiritGuild_S` | 704 × 752 | 640 (z 384 to 1024) | 61 | 21, faces south |
| Adept Guild of Body (165) | bm11 `BodyGuild_S` | 928 × 592 | 288 (z 288 to 576) | 61 | 23, faces south |
| Initiate Guild of Water (140) | bm7 `Water GuildE` | 1152 × 1280 | 448 (z 480 to 928) | 63 | 25, faces east |
| Initiate Guild of Mind (158) | bm14 + bm15 + bm16 `Mind Guild*` | 1024 × 768 | 544 (z 288 to 832) | 157 | 29, faces west |
| Initiate Guild of Earth (146) | bm8 `Earth GuildS` | 320 × 336 | 256 (z 0 to 256) | 18 | 27, faces south-west |

Typical size: **about 800 × 800, 450 to 650 high, 60 faces**. The Earth guild is the odd one: a small turf mound
(`DIRT` all over, door `7solid01`).

Face textures by role (`^` roof/flat-up, `/` pitched, `v` underside in the tallies of `work/guilds.py`):

| Guild | Walls | Roof | Trim | Door | Windows / ends |
|---|---|---|---|---|---|
| Fire | `Hhm3b`, `Hhm3bw2`, `Hhm3ch` (13) | `Hhm1rf` (20) | `TRIM2_16a` (12) | `Hhp1d` | `Hhm3el2`, `Hhm3el2a` |
| Air | `Hhm2bs`, `Hhm2b1`, `Hhm2bw` | `Hhm2rf` (16) | `7t1beds` (24, beams) | `Hhm2d` | `Hhm2el/er`, `Hhm2elw/erw` |
| Spirit | `Hhm1b1`, `Hhm1b3`, `Hhm1bw` | `Hhm2rf`, `Hhp2rf`, `7t1beds` | `TRIM2_32a`, `7t1beds1` | `Hhm1d` | `Hhm1b2le` |
| Body | `Hhp1b`, `Hhp2b2` | `Tws1d` (24, thatch) | `7t1beds1`, `7trimda` | `Hhp1d` | `Hhp1el/er`, `Hhp1elw/erw` |
| Water | `DCHB1` (20), `CHB1`, `CHB1S`, `Ch1b1` (castle stone) | `7hhr1rf`, `7wtrtyl` (pool) | `CHB1SEL/SER` | `CHB1DL` + `CHB1DR` | (none) |
| Mind | `7t1books1` (bookshelf), `Hhp1b`, `CHB1S` | `Her1rf` | `TRIM2_32` (56), `7t1butts` | `CHB1DL` + `CHB1DR` | `CHB1SEL/SER` |
| Earth | `DIRT` | `DIRT` | (none) | `7solid01` | (none) |

**Harmondale kit:** the human set `Hh*` (`Hhm` middle-class timber-and-plaster, `Hhp` poor, `Hhr` rich), castle stone
`CHB1`/`Ch1b1` (the most used textures of the map, from Castle Harmondale and the Water guild), shared trim
`TRIM2_32*`, `Trim11_32`, wood beams `7t1beds*`/`7t1butts`, thatch `Tws1d`. 137 textures over 114 BModels. Each guild
mixes one wall family with a roof of another; the hanging sign is the guild's mark.

![Spirit and Fire guilds](pictures/style_harmondale_spirit_fire_guilds.jpg)
![Mind and Water guilds](pictures/style_harmondale_mind_water_guilds.jpg)
![Body and Air guilds](pictures/style_harmondale_body_air_guilds.jpg)

### The Bracada Desert (the wizards' land): towers on ridges

Bracada has only two guilds, both **towers** on the z 800 ridges, and no single town: the land is a valley floor at
z 0 crossed by steep mound ridges at z 800 (towers and houses stand on them), with mesas at 1376 (the School of
Sorcery) and 1600 (the Temple of Light). Teleport pads (`Platformb*`, 45 faces each) link the ridges to the Main Square
pad grid in the valley (x -8200 to -3700, y 13 200 to 16 900).

| Guild (house) | Door BModels | Footprint x × y | Height | Faces | Door event, door yaw |
|---|---|---|---|---|---|
| Master Guild of Water (142) | bm24 + bm25 `tower3E` | 768 × 768 | 2528 (z 800 to 3328) | 92 | 111, faces east |
| Guild of Illumination, Light (171) | bm11–bm14 `tower15E` (four thin towers, 254 × 256 each) | 512 × 512 | 2560 (z 800 to 3360) | 232 | 113, faces north |

| Guild | Walls | Roof | Trim | Door | Windows |
|---|---|---|---|---|---|
| Water | `HWR1B`, `Hwr1bw` (striped stone and sandstone bands) | `HEM1RFA` (pointed) | `7t1butts` | `HWR1Dl` + `Hwr1dr` | `Hwr1bs2` |
| Light | `Hwm2WALL` (rubble stone) | `HWM2RF` (cone caps) | (none) | `Hwm2d` | (none) |

**Bracada kit:** the wizard set `Hw*` (`Hwm2WALL` 588 faces, `HWP1Rf`, `HWM2RF`, `Hwp2WALL`, `Hwp1b*`, `HWR1*`), timber
`7t1butt*`/`7t1beds*`, `TRIM1_32a`, thatch `Tws1d` on the poorer houses. Tall, narrow, round or polygonal towers
(2000 to 3400 high) are the signature; the School of Sorcery is the one low stone hall (`Sorc_N`, U-shaped, open north).
A Bracada Arcane guild should be a tower of about **768 × 768 and 2500 high**.

![Guild of Illumination](pictures/style_bracada_light_guild.jpg)
![Master Guild of Water](pictures/style_bracada_water_guild.jpg)
![School of Sorcery](pictures/context_bracada_school_of_sorcery.jpg)

## Guild sites

Method: candidate centres every 128 units, kept where the footprint plus a margin is free of BModels, decorations
(trees, bushes, flowers, rocks), spawn points and water or lava tiles, the footprint has no road tile, and the terrain
varies less than 40 over the footprint plus margin (`work/plan.py`); then each candidate was checked by hand
(`work/site_check.py`) and from the street in game. Free flat land is the cyan dots on the plans; candidates are
cyan boxes with a line in the door direction. No terrain change is assumed (as in the ship replacements, the terrain
stays as shipped).

### Harmondale (footprint 800 × 800, like the Adept guilds)

| Rank | Site | Centre x, y | Ground z | Door | Terrain z (footprint / +256) | Nearby | Why |
|---|---|---|---|---|---|---|---|
| 1 | **H1** guild terrace | -9700, 15950 | 384 | south (yaw -1.571) onto the forecourt | 384–384 / 371–419 | Spirit guild 388 W, Fire guild 388 E, Fire door 564, Water guild 722 | The only flat free spot inside the guild quarter, on the same flattened z 384 pad as Spirit and Fire; door on their shared forecourt |
| 2 | **H2** south terrace | -12300, 8600 | 640 | east (yaw 0) to the Hillsmen/Stillwater doors | 640–640 / 630–654 | tree 7tree18 355 SW, cathedral 888 N (below), Hillsmen block 1006 E | Big flat terrace; the yard is shared with two magic teachers' houses (Body E, Spirit E) |
| 3 | **H3** south terrace west | -16000, 9100 | 640 | north (yaw 1.571) to the top of the west ramp | 640–640 / 640–640 | Mark Manor 517 E | Flat, free, near Party Start and the castle road; edge of town |

H1 caveat: it stands on the footpath that runs from the forecourt north to the Water guild; walkers go round it through
388-wide gaps (438 with a 700 × 700 footprint). Rejected: the slope south of the Spirit guild (-11150, 14800; terrain
192–345) and the forecourt itself (-9900, 14950; on the climbing path); the strip between the main road and the Town
Hall (on the road verge); the flower gardens south of the road.

![Harmondale plan](pictures/plan_harmondale.png)
![H1 from the forecourt](pictures/site_H1_guild_terrace.jpg)
![H2 from the Hillsmen yard](pictures/site_H2_south_terrace.jpg)

Overview: [plan_harmondale_full.png](pictures/plan_harmondale_full.png),
[context_harmondale_overview.jpg](pictures/context_harmondale_overview.jpg).

### The Bracada Desert (footprint 768 × 768, like the Water guild tower)

| Rank | Site | Centre x, y | Ground z | Door | Terrain z (footprint / +256) | Nearby | Why |
|---|---|---|---|---|---|---|---|
| 1 | **B1** Main Square south | -5500, 13150 | 0 | north (yaw 1.571) into the pad grid | 0–0 / 0–0 | bush10 284, pads bm46 733 and bm77 844, Golem spawns 718 and 1071 S | The settled core: every teleport pad ends in this square; a tower here is seen from all of them |
| 2 | **B2** School of Sorcery forecourt | -400, -16900 | 1376 | north (yaw 1.571) onto the mesa in front of the school | 1376–1376 / 1371–1376 | School of Sorcery 496 E, school door 1616 | Lore anchor next to the dungeon entrance (house 398); flat and empty |
| 3 | **B3** valley below the Light guild | -16200, 15000 | 0 | east (yaw 0) along the valley | 0–37 / 0–437 | Guild of Illumination door 1491 (on the ridge) | Pairs the two magic towers of the west |

B2 is not in the settled part: the School mesa is reached by pad bm48 ("To Main Square", event 469) and four monster
spawns sit around that pad; the mesa itself has no houses. B1 has Golem spawns (type 3, index 1) about 700 south: today
the golems walk over the site. The east settlement (stables, Temple of Light, Gayle's and Brigham's towers) was checked
too: its only flat free ground is the road strip at y 18 400 (the north–east road), the dunes north of it vary 160–320.

![Bracada Main Square plan](pictures/plan_bracada_square.png)
![Bracada School of Sorcery plan](pictures/plan_bracada_sorcery.png)
![B1 from the square](pictures/site_B1_main_square.jpg)
![B2 from the school forecourt](pictures/site_B2_sorcery_forecourt.jpg)

Overview: [plan_bracada_full.png](pictures/plan_bracada_full.png),
[context_bracada_main_square_overview.jpg](pictures/context_bracada_main_square_overview.jpg).

## Teacher houses

MM7 has **no empty house with a usable door**. The 74 Antagarich house rows without residents: 46 "House NNN" rows on
Emerald Island (39), Erathia (4) and the Tularean Forest (3) that the exported Lua registers but no face calls (checked
with `oymap things`), Harmondale's "House 473" (1109, no door) and two spare Arbiter rows, 9 out12 hostels (no door),
14 hostels in Celeste and the Pit (Light or Dark path only), the Castle Harmondale throne room and Alice Hargreaves'
quest room. So every Arcane teacher shares a residence, which is the MM7 norm (below), or gets a new door.

| Teacher | Map | House | Door event | Door (stand) | Now living there |
|---|---|---|---|---|---|
| Expert (Harmondale) | 7out02 (63) | 1105 Bowes Residence | 255 | -5640, 16408, 128 (stand -5640, 16152, 0) | Matric Bowes (Fire Guild membership), Carla Tarent (Air Guild membership) |
| Expert (Bracada) | 7out06 (67) | 1119 Benson Residence | 160 | -1280, 9504, 928 (stand -1280, 9760, 750) | Samuel Benson (Master Identify Item) |
| Master | 7out03 (64) Erathia | 932 Eversmyle Residence | 77 | -16600, 10808, 416 (stand -16344, 10808, 288) | Wilbur Eversmyle (Spirit Guild membership) |
| Grandmaster | 7d14 (88) School of Sorcery | new house row, new door in sector 13/14 | new | model: Thomas Grey's door, face 2021 at 912, -64, -32 (stand 736, -64, -160) | nobody |
| Spare: Expert Harmondale | 7out02 (63) | 1109 "House 473" | none yet | needs a door (an annex of the new guild) | nobody |
| Spare: Expert Bracada | 7out06 (67) | 1112 Applebee Manor | 153 | -2576, -8896, 928 (stand -2576, -9152, 800) | Issac Applebee (Expert Learning) |
| Spare: Grandmaster outdoors | 7out06 (67) | 1116 Brigham's Home | 157 | 10393, 15872, 1952 (stand 10137, 15872, 639) | Brigham the Frugal (Grand Master Merchant) |

Why these:

- **Harmondale Expert, Bowes Residence**: the house of the Fire and Air guild-membership sellers, at the east edge of
  the guild quarter (about 4100 from H1). A third resident has a precedent in Farswell Residence (Water and Earth
  membership sellers plus a trader). Every Harmondale house already has two residents; the only empty row,
  "House 473" (1109), has no door, so it is the spare that costs one door face on the new building.
- **Bracada Expert, Benson Residence**: the nearest one-resident house to B1 (about 5600). With site B2 the nearer
  house is Applebee Manor (Expert Learning, a fitting partner), the spare.
- **Master, Eversmyle Residence in Erathia**: Steadwick is the mid-game hub and has the Spirit, Mind and Body guilds;
  Wilbur Eversmyle sells Spirit Guild membership and lives alone (Cardron Residence, 937, the Mind membership seller,
  is equivalent). Avlee (out14, Air and Mind Masters) is the later alternative.
- **Grandmaster in the School of Sorcery**: yes, a teacher can be in a dungeon. MM7 already has Helena Morningstar
  (Light M) in Celeste, Seth Darkenmore (Dark M) in the Pit and Jasper Welman (Earth E) in Stone City, all in house
  rows on BLV maps behind door faces, and the Light and Dark Grandmasters (Gavin Magnus, Archibald) in throne rooms.
  `tools/trainer_places.py` handles such houses (kind `entrance`, with the chain of map moves from the outdoor map).
  The School has one NPC door today, Thomas Grey's (event 416, `SpeakNPC(387)`, the Good Sorcerer promoter) in the
  reading room (sector 14, x 251–917), and a friendly receptionist actor, Eric Swarrel (NPC 620, topics 925/926), in
  the entrance hall. Both rooms come before event 452, which turns the Archmage group (56) hostile further in. There
  is no spare door face (the only door faces are 416, the trapped door 455, and the exit 501), so the GM needs either
  a new door face in sector 13/14 (a 7d14 geometry edit, plus a house row on map 88) or a teacher actor like Eric
  Swarrel (no house row; `trainer_places.py` and the Ledger of Teachers only know houses). Outdoor fallback: Brigham's
  Home in the east tower complex shared with Gayle's (Gayle, Air GM).

## How teachers are housed in MM7

From `npc.txt` (column "2D Location" = house), `teacher_topics.txt` and `house_data.txt`, 34 MM7 magic teachers:

- **All live in residences (type House)**, never in guilds, shops or temples; 3 are in house rows on dungeon maps
  (Celeste, the Pit, Stone City) and the Light and Dark Grandmasters in `Throne` rows (7d30, d03).
- **15 share their house with one other NPC, 19 live alone.** Experts and Masters usually share; the partner is often
  another teacher or a guild-membership seller (Mist Manor: Expert Dodging + Expert Unarmed; Withersmythe's: Expert
  Staff + Expert Leather). Grandmasters mostly live alone in a house named after them: Blayze's, Gayle's, Avalanche's,
  Tempus' House, Brother Bombah's (exception: Torrent's, shared with Brahein Kadarr).
- The house is usually named after the teacher (Temper Residence: Ashen Temper, Fire M; Stillwater Residence:
  Bertram Stillwater, Spirit E; Lightsworn Residence: Ethan Lightsworn, Light E). A new teacher in an existing house
  keeps the house's name, as second residents do today (Tabitha Mistspring in Whitecap Residence).
- Harmondale already houses five magic teachers (Ashen Temper Fire M, Torrent Water GM, Johanson Kern Earth E,
  Bertram Stillwater Spirit E, Straton Hillsman Body E); Bracada two (Gayle Air GM, Ethan Lightsworn Light E).
- Nearly every Antagarich resident is a teacher, a membership seller, a promoter or a quest NPC; no house is "just a
  home".
- **The Antagarich Light teachers are Ethan Lightsworn (E, Bracada), Helena Morningstar (M, Celeste) and Gavin Magnus
  (GM).** NPC rows 166–168 (Archibald Dawnsglow, Lunius Dawnbringer, Aldrin Cleareye) live in houses 853, 613 and 648
  on maps 2, 7 and 13: they are Enroth's (MM6) Light teachers. Section 9 of the spellbook study names them as
  Antagarich's.

## Open points

1. **H1 or a smaller H1.** At 800 × 800 the gaps to the Spirit and Fire guilds are 388; 700 × 700 gives 438 and still
   matches the Adept guilds. The footpath to the Water guild goes round it.
2. **B1 and the golems.** Golem spawns (type 3, index 1) sit 700–1100 south of B1 and golems roam the square. Decide
   whether that is fine (they are the square's guards) or move B1 north-east between the pads.
3. **Grandmaster placement.** School of Sorcery with a new door face (7d14 geometry edit, house row on map 88, scene
   layout change of 7d14) or with an actor (no geometry, but trainer places and the ledger need an actor kind), or the
   outdoor fallback, Brigham's Home.
4. **Harmondale Expert.** A third resident in Bowes Residence, or a door for "House 473" (1109) on an annex of the new
   guild (one extra face and event in the same new Lua overlay the guild door needs anyway).
5. **Guild membership.** MM7 sells guild membership through NPC topics (Bowes, Tarent, Eversmyle, Cardron, Farswell,
   Sablewood); an Arcane guild probably needs a membership topic on one of these NPCs or a new one.
6. **Lua.** The new guild doors need `EnterHouse(<new house>)` events; `7out02.lua` and `7out06.lua` are generated, so
   the events go into an overlay script (as `7out02_mmmerge.lua` is for the Harmondale pedestal).
7. **Saves.** Appending BModels resets saved state of Harmondale and the Bracada Desert (layout identity), as section
   9 of the study says.
8. Grass and meadow plants drawn by the terrain-material system (not ODM decorations) are not checked; they are
   drawn over the terrain and may need a clear patch under the new footprint.

## Reproduce

Scripts in [work/](work/), all run with `python3 -I`:

- `work/export.sh` writes the map exports the other scripts read (`oymap export` and `oymap things` for 7out01–7out06,
  `oymap export` for 7d14) into `work/`.
- `guilds.py` (guild BModels, sizes, textures), `doors.py <stem> [all]` (doors and exits), `site_check.py <stem>
  <margin> x,y,w,d,label ...` (terrain, tiles, nearby BModels, decorations, spawns, doors), `charmap.py` / `hgrid.py` /
  `tilemap.py` (terrain levels and tile classes as text), `plan.py` (plan pictures and the free-site search;
  `plans.sh` makes all of them), `teachers.py [houses]` (teachers, houses, residents).
- `make_tours.py` writes the screenshot tours (`shots_7out02.yml`, `shots_7out06.yml`, plus `shots_light.yml`),
  `run_tours.sh` runs them through `tools/heavy.sh 6 tools/run_game.sh --isolated`, `publish_pics.py` copies the chosen
  captures to `pictures/`.
