# MM8 (Jadame) survey: Arcane guild in Ravenshore, Arcane teachers, MM9 elemental teachers

Surveyed 2026-12-07 for [the spellbook expansion study, section 9](../../../../../devdocs/plans/SPELLBOOK_EXPANSION_STUDY.md).
Read-only on game assets. Data: [sites.yml](sites.yml). Pictures: [pictures/](pictures/). Scripts that produced the
numbers are in `work/` (`sites.py` site search and plan, `guild_faces.py`, `teachers.py`, `houses.py`, `doors.py`,
`tour.yml`/`tour2.yml` captures); they read `oymap export` JSON of the maps (`work/<map>.json`, regenerate with
`openyamm-studio/build/oymap export assets_dev/worlds/mm8/maps/<map>.odm --out work/<map>.json`).

Yaw: MM units (0 = +X east, 512 = +Y north, 1024 = west, 1536 = south); a "door facing north" means its outward normal
is +Y.

## Style

Ravenshore's two magic guilds are not buildings of their own: each is one piece of a joined service block, with the
same kit as the shops around it (catalogue: [mm8_ravenshore](../../../../catalogues/mm8_ravenshore/README.md),
[north-west block](../../../../catalogues/mm8_ravenshore/images/assembly_northwest_shops.png),
[south-east block](../../../../catalogues/mm8_ravenshore/images/assembly_armor_bank_guild.png)).

| | Vexation's Hexes (house 184, Elemental Guild) | Self Guild (house 186, Self Guild) |
|---|---|---|
| BModel | 51 `02nw_corner_` (north-west shops block, BModels 50-54) | 78 `02se_corner_` (shared with The Polished Shield and Steele's Vault; block 78-80) |
| Door | event 179, face 16, `t14c03`, centre (13637, -5980, 405), faces south, **upper storey** reached by outside stairs | event 201, face 42, `t14d03`, centre (18816, -11341, 141), faces east, ground floor |
| Whole BModel | 448 x 832 x 576, 64 faces, 87 vertices | 1888 x 896 x 384, 63 faces, 91 vertices |
| Guild part (faces carrying its hint event) | event 180: 33 faces, 448 x 544 x 576, a two-storey stone tower with a gabled roof, a parapet terrace and stairs | event 202: 31 faces, 576 x 896 x 384, one storey with a hipped roof, the east end of the block |
| Walls | `t14c07`, `t14c06` (stone family, 128 x 256), `t14c04a`/`t14c12a`/`t14c12c` (window panels), `t14d01` | `t14d01` (cornice wall), `t14d06`, `t14d07` (shop-family walls) |
| Roof | `t14b05` (shingles, 128 x 128), `t14a05`/`t14a05b` (thatch band, flat cap) | `t14b05` x13 |
| Trim | `Trim9_32`, `Trim9_32a`, `TRIM1_16`, `trimD` (parapet and stair wood), `t14d04a` | `t14abcd10` (32 x 128 posts and beams) |
| Door | `t14c03` (stone-family carved door) | `t14d03` (shop door panel, same carved door) |
| Sign | `sgSPELL` (64 x 64 hat-and-wand sign beside the door) | `sgSPELL` x2 |

Ravenshore's general kit (`02*` BModels, 3307 faces): the `t14` family throughout. Most used: `t14b05` shingle roof
(373 faces), `t14a05b`/`t14a05` thatch eaves band and flat roof (489), `t14abcd10`/`t14abcd11` timber posts and beams
(309), walls `t14d01`, `t14c06`, `t14c07`, `t14a01`, `t14c01` (rubble stone under a thatch band), corner posts
`t14a06`/`t14a07`, turret stone `t14c01b`, window panels `t14a04*`/`t14c04*`/`t14c12*`, carved arched doors
`t14a03`/`t14c03`/`t14d03`, trims `Trim9_32*`, `TRIM1_16*`; the ogre houses use the `t06` set. Roles are illustrated in
the catalogue's [texture roles](../../../../catalogues/mm8_ravenshore/images/texture_roles.png). In game (x4
textures) the town reads as rounded grey-brown rubble stone, dark timber frames, brown shingle roofs, carved arched
doors and small framed windows. Guilds are marked only by the `sgSPELL` sign; Alvar, by contrast, has standalone
guild towers (`03delf_spellshopN/E`, 1024 x 1024 x 1152).

Comparable standalone Ravenshore buildings: Luodrin House (`02delf_rich1E`, 640 x 896 x 768), Iver's Estate
(`02hcleric_rich1S`, 1216 x 1088 x 768), the Hostels (`02delf_med1W` 768 x 896 x 480, `02delf_rich2W_1` 1280 x 1664 x
512). A new guild of about 1024 x 768 x 700 (two storeys, a tower or gable, the `sgSPELL`-style sign) matches them.

Captures (HUD off, noon):

- [Vexation's Hexes, stairs and upper door](pictures/guild_vexation_hexes_stairs.png)
- [Vexation's Hexes block from the street](pictures/guild_vexation_hexes_from_street.png)
- [Self Guild door](pictures/guild_self_guild_door.png)
- [Self Guild block with Escaton's crystal behind](pictures/guild_self_guild_block.png)

## Guild sites

Method (`work/sites.py`): a 32-unit grid over the town (x 4000-24000, y -18500-6000) marks every BModel face (projected,
including invisible ones), every decoration at its table radius (at least 64), every spawn point (at least 128), every
ground item (96) and water tiles. A 1024 x 768 building with a free 256 margin and a free 384 apron before its door is
tried every 64 units, four door directions: the building must not cover road tiles, the terrain range over building,
margin and apron must be at most 128, and a road tile must lie within 768 units straight out of the door. Ambient
actors (peasants) do not block. The market core is full: only three areas qualify (a smaller 896 x 640 building finds
the same three plus outlying lots). [Plan](pictures/plan_sites.png).

| Rank | Site | Centre (x, y) | Ground z | Door | Terrain range | Nearby | Why |
|---|---|---|---|---|---|---|---|
| **1** | North-west shop street lot | (11664, -6036) | 64 at the street, falling to 0 at the back | (11664, -5652), faces north (yaw 512) onto the main east-west street, 32 from the road | footprint 59, with margin 92 | Caori's Curios round tower (BModel 54) behind, its door faces away; Deerhunter's House (house 867) across the street; Vexation's Hexes door 2.0 km east; plants and a rock 840-1060 away | Only free lot near the core on a main street; completes the magic-shop cluster (Vexation's Hexes, Caori's Curios, Needful Things, Keen Edge). Floor at street height 64 on a stone plinth at the back |
| 2 | North-east pocket under the cliff | (19152, -4244) | 0 | (19152, -4628), faces south (yaw 1536), 512 to the road; or a 640 x 896 at (19280, -4628) with a west door 32 from the north road | 0 / 5 | rock cliff right behind (north and east, 544-1500 high); fenced pen (BModels 103-105) 800 east; Hillsman Cottage (60) 870 | Dead flat and empty, at the north road junction; but a corner against the cliff at the town edge, 7 km from the crystal square |
| 3 | North quarter waterfront | (17040, 1836) | 64 | (17424, 1836), faces east (yaw 0) onto the north road | 0 / 0 | Bluesawn Home (45) 880, Quicktongue Estate (15), Laraselle Estate (40); harbour water west | Flat, empty, on a road among rich houses; 12 km from the core across the harbour inlet |

Street captures:

- Site 1: [from the street north](pictures/site1_from_street_north.png) (the lot is the grass before the round
  tower), [from the street east](pictures/site1_from_street_east.png) (the lot is the raised grass on the left)
- Site 2: [from the west road](pictures/site2_from_west_road.png), [from the south road](pictures/site2_from_south_road.png)
  (the empty dirt before the cliff, right of the fenced pen)
- Site 3: [from the north road](pictures/site3_from_road_east.png) (the dirt flat between the road and the water)

Site 1 is recommended. Its one cost is the 64-unit fall to the back: give the guild a stone plinth (or a lower back
storey) rather than editing terrain, so the append stays a pure BModel append like the
[ship replacements](../../../mm6_ship_replacements/README.md).

## Teacher houses

Proposal (2 Expert, 1 Master, 1 Grandmaster, 2 spares); door = the face carrying the house's enter event.

| Role | Map | House | Door event | Door (BModel, face, centre, facing) | Current occupants | Why |
|---|---|---|---|---|---|---|
| Expert | Ravenshore `out02` | **900 Hostel** | 77 | 19 `02delf_med1W`, face 6 `t14c03`, (9792, -7352, 256), west | **none** (empty all game) | The only empty Jadame town house with a door outside the elemental planes; 2.3 km from site 1. Locked like every Ravenshore door while QBit 57 (pirate invasion) is set |
| Expert | Dagger Wound `out01` | 879 Aislen's House | 45 | 10 `01hut_2N`, face 35 `T03A03A`, (8184, 11816, 1088), north | Aislen (NPC 65, starts the Jungle Fever quest) | The start island, where the Air, Earth and Body Experts live; it has no empty house with a door (house 873 "House" has no door face) |
| Master | Shadowspire `out06` | 594 House of Benefice | 47 | 32 `06n_med2E_1`, face 41 `t19b03b`, (-160, -14808, 224), east | Benefice (NPC 94, Puzzle Box quest) | Mid-game magic town (Necromancers' Guild); the Dark Master lives 1.9 km away; Shadowspire holds Masters, as Arcane needs |
| Grandmaster | Alvar `out03` | 533 Greydawn Residence | 59 | 63 `03delf_med3N`, face 14 `t05a03`, (2632, 13616, 478), north | Myles Greydawn (NPC 245, hint NPC) | The Dark Elf scholars' city with the Arcane Items shop and the Self Study guild; Alvar already hosts GM Bow and GM Dark Elf, and MM8 puts some GMs early |
| spare Expert | Ravenshore `out02` | 867 Deerhunter's House | 39 | 34 `02hcleric_med1S`, face 0 `t14c03`, (10680, -4976, 192), south | Poundlin Deerhunter (NPC 229, hint NPC) | Faces guild site 1 across the street |
| spare GM | Regna `out13` | 652 Jawblower Manor | 25 | 34 `13rp_med1E_1`, face 27 `T08a03`, (-12688, 1752, 128), east | Erik Jarblower (NPC 316, hint NPC) | Late game; Regna is where the Light and Dark Grandmasters live (11-16 km from them) |

If the Grandmaster should come after the Master in play order, swap: Master in Alvar (Greydawn), Grandmaster in
Shadowspire (Benefice) or Regna (Jawblower).

## How teachers are housed

Jadame's 27 magic teachers (nine schools, Expert/Master/Grandmaster; `teacher_topics.txt` topics **336-362**, the MM8
range, in the NPC's first event slot) each live in an ordinary **House**-type house named after them ("Temper Hall",
"House of Reshie", "Steele Estate"), never in a guild. 25 live alone; two share with a story NPC (Snowtree Residence
with Stephen, Dantillion's Residence with Dantillion). Across all Jadame House-type houses: 205 have one resident, 23
two, 2 three, 46 none (placeholders, Balthazar Lair shops, the planes' "Empty House"s).

- Experts: Dagger Wound (Air, Earth, Body), Ravenshore (Fire, Water, Spirit, Light), Alvar (Mind, Dark).
- Masters: Alvar (Fire, Earth), Ironsand (Water), Garrote Gorge (Body, Spirit), Shadowspire (Dark), Murmurwoods
  (Light), Balthazar Lair (Mind, Air).
- Grandmasters: the elemental planes (Fire, Air, Water, Earth), Murmurwoods (Spirit, Mind, Body), Regna (Light, Dark).

Empty houses with doors on Jadame: Ravenshore's Hostel 900, and the "Empty House"s on the Planes of Air (668-671),
Earth (678), Fire (688) and Water (693). Hostel 899 is not empty (Xanthor moves in, `Global.lua` `MoveNPC(19, 899)`),
nor is Overdune's House 752 (quest). Houses 743, 763, 778, 786, 600, 601 and 873 have no door face.

The topics 1537-1554 and the NPCs Isao Magistrus, Jezebel and Tina Sheltan named in the brief are **not Jadame's**: they
are MMMerge's Enroth (MM6) teachers, in houses 1227, 1228, 1473 on maps 146-151 (`oute*`).

## MM9 elemental teachers

MM9 has one "Elemental" skill; OpenYAMM splits it, so its trainers teach Fire, Air, Water and Earth each as its own
lesson ([MM9 RUDE/SCR integration, Skills And Mastery](../../../../../devdocs/mm9/MM9_RUDE_SCR_INTEGRATION.md)).

| NPC | RUDE id | Map | Position | Masteries | Rows (`skill_trainers.txt`) | Actor |
|---|---|---|---|---|---|---|
| Peterk Olin | 170 (raw 2036) | Guberland, `guberlandcity.blv` | (983, -4833, 1) | Expert, Master | `mm9:trainer/170/1`, `/170/3` | static, `guberlandcity.scene.yml` actor 26 |
| Bryan Hrutssen | 273 (raw 2037) | Thronheim, `thronheimcity.blv` | (-1311, 6144, 3093) | Expert, Master | `mm9:trainer/273/1`, `/273/3` | static, `thronheimcity.scene.yml` |
| Gudlaug Eitrissen | 404 (raw 2038) | Lindisfarne, `lindisfarne.blv` | (-19203, 141, 419) | Grandmaster | `mm9:trainer/404/2` | scheduled (`MM_LINDISFARNE.scr`), `lindisfarne.scene.yml` |

Wiring: no houses. The NPCs are placed actors in walk-in town BLVs; their talk is RUDE dialogue
(`worlds/mm9/dialogue/rude/NPC<id>.rude`), whose `-4` rows are the services in
`worlds/mm9/data_tables/skill_trainers.txt`, written by `tools/mm9_import_discovery/generate_mm9_skill_trainers.py`
(`SKILL_GROUPS` "Elemental" = `FireMagic|AirMagic|WaterMagic|EarthMagic`; `ADDED_SKILLS` gives MM9 trainers MM6-MM8
skills MM9 lacks, such as Mind and Body to the Spirit trainers) and loaded by `GameDataLoader`
(`readMm9SkillTrainerTable`, which rejects unknown skill names). No generated map Lua and no converter is involved.

Adding Arcane to them touches:

1. `generate_mm9_skill_trainers.py`: `ADDED_SKILLS["Elemental"] = "ArcaneMagic"` (the existing mechanism for MM6-MM8
   skills MM9 lacks), `TRAINABLE_SKILLS` and the coverage audit `worlds/mm9/import/skill_trainer_audit.yml`; rerun it
   to rewrite the five rows' `SharedSkills`. The engine must know `ArcaneMagic` first (the loader rejects unknown names).
2. Optionally Normal: `generate_mm9_vendors.py` `SCHOOL_SKILLS` (the Elemental and All magic shops' `learn_skills`).
3. Spellbooks, if MM9 sells Arcane books: `generate_mm9_vendors.py` (`SCHOOL_COUNT_BY_MAGIC_SCHOOL` "All" 9 -> 10,
   `SPELLBOOK_STOCKED_SCHOOLS` for Rober's Magic and Hallvard's Tomes) and `mm9_spellbooks.py`; MM9's "Elemental" skill
   book (`import_mm9_items.py` `SKILL_BOOK_TARGETS`) if it should teach Arcane at Normal.

Where MM9 sells spellbooks: the 16 vendors of profile `Spellbook` in `worlds/mm9/data_tables/vendors.txt`, by
`magic_school`: **All** - Sea of Magic (Thjorgard), Magical Touches (Sturmford), The Mage's Hand (Drangheim), Rober's
Magic (Lindisfarne), Hallvard's Tomes (Yorwick, OpenYAMM-added, Master and Grandmaster books); **Elemental** - Fre's
Rain (Guberland), Hanndl's Anger (Arslegard); Spirit, Light and Dark shops in Guberland, Frosgard, Thronheim and
Arslegard. The four "All" shops plus the two Elemental ones are the natural Arcane sellers.

## Open points

- Site 1 slopes 64 units to the back: plinth or lower back storey (no terrain edit). It also hides Caori's round tower
  from the street; its door and the lane east of the lot stay clear.
- The guild's door event and house row: Ravenshore's map Lua is generated (`-- generated from legacy EVT/STR`), so a new
  door event (EnterHouse of the new Arcane Guild house) needs an exporter override or event overlay, unlike the ships,
  which reused existing events.
- House 900 is named "Hostel" in `house_data.txt` and in its generated door hint (event 77 "Hostel"); renaming it for
  the teacher needs the house row plus an override of the hint.
- Grandmaster before Master in travel order (Alvar before Shadowspire) is MM8-like but may be unwanted; the swap above
  fixes it.
- Dagger Wound's hut BModel 5 (`01hut_2W`, around (12512, 11184)) carries only a hint for "House of Reshie" while house
  873 "House" (event 41) has no door face: binding 41 to that hut's door would give the start island an empty house,
  at the cost of an `out01` face change.
- MM9: whether the "Elemental" spellbook shops and skill book also cover Arcane.
- Teacher NPC rows need new MM8-range Arcane topics (Jadame uses 336-362, not the 1537+ Enroth range).
