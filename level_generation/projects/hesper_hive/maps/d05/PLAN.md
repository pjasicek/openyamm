# D05 Hall of Sins grown to an L (`hh_d05.blv`, map 9215): plan

Lane K3, 2026-11-25. Build source for the L's `maps/d05/gen.py`: `plan.py` (rooms 1-28 are read from slice 1's
`gen.py` so they stay exact; rooms 29-69 are the wings). Run it after any change: it checks every opening the way the
Studio builds one, redraws `plan.svg`/`plan.png` and rewrites the tables below. Decisions: H-35 (one L the size of
MM6's Supreme Temple of Baa: Ward I at its altar, the Sin-Harvester at its end, the Archive of the Eaten behind him),
H-46 (slice 1's nave and altar stay as the core, with K5's look revision; wings round them), H-38/H-41/H-51 (Implants
learned in the Archive).

![plan](plan.png)

## Purpose and size

- **Size class L**, map 1's big dungeon and its last fight. Target 75-120 minutes.
- <!-- stats -->
69 rooms (3 secret), 93 links; footprint 13,504 × 11,659 units; floor area 69.5 million square units; floor heights -1152, -768, 0, 192, 384, 768.
<!-- /stats -->
- **Three levels:** the catacombs (-768, the Bone Pit to -1152), the ground (0, the altar and reliquary at 192),
  the galleries (384, the core's upper galleries and the South Loft at 768).

### Against the Supreme Temple of Baa

Measured from `assets_dev/worlds/mm6/maps/6t6.blv` (`tools/mm_export/map_export.py`'s `parse_blv_file`; floor area from the
floor faces of each sector):

| | Baa (6t6) | Hall of Sins L (plan) | of which the wings (29-69) |
| --- | --- | --- | --- |
| Rooms and passages (sectors) | 66 (+1 sky cap) | 69 | 41 |
| Footprint | 14,688 × 11,136 | 13,504 × 11,659 | |
| Floor heights | -1024 (one pit), 0, 512, 768, 1024, 1536-2048: the temple climbs 2,000 | -1152 … 768 | |
| Total floor area | 48.4 M | 69.5 M | 48.5 M |
| Median room | 460 k (680²) | 704 k | 1.05 M |
| Rooms under 400 k / 400 k-1 M / 1-3 M / over 3 M | 27 / 25 / 12 / 2 | 17 / 28 / 20 / 4 | 8 / 12 / 18 / 3 |

The footprint and room count match Baa. The floor area is 1.4 times Baa's because slice 1's core is roomy (its nave
alone is 4.1 M and its twelve side bays 0.7 M each), and the wings keep its scale so the joins do not jump. Baa
climbs a hillside of floors; the Hall goes down instead (catacombs under the west wing), with the gallery ring as its
upper level. If a reviewer wants Baa's tighter grain, the cheapest cut is the Brood Cloister walks (512 → 384 wide)
and the catacomb galleries (448 → 384).

## The wings

| Wing | Rooms | Level | What it is |
| --- | --- | --- | --- |
| Core (slice 1) | 1-28 + 29 | 0 / 192 / 384 / 768 | The nave, galleries and altar of Ward I. New: the **Pyre Gate** at the nave's north end (it closes the Twelve Steps until the four pyres burn), the **Pyre Bridge** across the altar at 384 (closes the gallery ring at the north), the **South Loft** (29) at 768 over the procession (closes the upper galleries at the south, a balcony into the nave), and the reliquary's north door |
| Gallery Ring | 29, 36, 37, 43 + the core's galleries | 384 / 768 | Two levels of galleries round the nave: at 384 the core's choir passages and landings, the Pyre Bridge and the two Outer Galleries; at 768 the upper choirs and the South Loft. Pyre-Gog firing lines on the Loft and the Bridge |
| Penitents' Ward (south-west) | 30-35, 69 | 0 | Ambulatory, the Hall of Penitents with its cells, the **Chapel of Wrath** (pyre 1), the Scorched Stair up to the ring |
| Trophy wing (south-east) | 38-43 | 0 → 384 | Ambulatory, the Bell Stair, the Trophy Hall, the **Chapel of Pride** (pyre 2), the Gallery of Pride back to the ring |
| Catacombs of the Eaten (north-west) | 44-53 | -768 | Down the Charnel Stair: a ring of four niche galleries round the **Chapel of Hunger** (pyre 3), the Pool Crossing with the **Black Ichor Pool**, the Bone Pit (tar, Gloamers), two crypts |
| Brood Cloister (north-east) | 54-61 | 0 | Down the Cloister Stair: four arcaded walks round the **Brood Court**, open to the red sky, the Nursery, the **Chapel of Greed** (pyre 4) |
| Sanctum and Archive (north) | 62-68 | 0 | Behind the reliquary (after Ward I): the Way of the Eaten, the Harvest Antechamber, **the Sanctum** (the Sin-Harvester), **the Archive of the Eaten** (Implants); two bolted side doors become shortcuts to the catacombs and the cloister once he dies |

### The flow (MM style)

1. In through the Ziggurat Gate and the narthex to the nave. The Pyre-Gogs on the galleries and the South Loft shoot;
   the Twelve Steps are barred by the Pyre Gate. Text: "Four pyres stand cold in the chapels of the Hall. Light them
   and the altar stair will open."
2. **H-112 (lane DT, the user): two pyres, Wrath and Pride, open the gate; Hunger and Greed are optional chapels
   whose pyres burn from the start (their keepers, guards and coffers stay).** The four pyre chapels, each behind its
   own wing: **Wrath** (south-west, ground), **Pride** (south-east,
   galleries), **Hunger** (catacombs), **Greed** (cloister). Each keeper (a named elite and two guards) must die
   before its pyre takes fire. Every wing loops back into the Gallery Ring, so no wing is walked twice.
3. Both pyres lit (H-112): the Pyre Gate sinks (shake, text). Up the Twelve Steps to Ward I: slice 1's fight unchanged (break
   the Heart through the cage, then kill the High Pyre); the apse door opens to the reliquary.
4. The reliquary's north door: the Way of the Eaten down to the Harvest Antechamber and the Sanctum. The final fight.
5. The Archive opens; the party learns Implants at the lectern. The Sanctum's side doors unbolt: the Harvesters' Walk
   to the cloister and the Bone Stair to the catacombs make the way out short.

Loops: the gallery ring at 384 (both choir passages, the landings and the Pyre Bridge); each wing back to the ring
(Wrath → Scorched Stair; Pride ↔ Trophy Hall ↔ Bell Stair ↔ narthex; the catacomb ring; the cloister walks);
after the boss, the north ring Sanctum → Harvesters' Walk → cloister → ring, and Sanctum → Bone Stair → catacombs.
Secrets (3): the Flagellants' Store, the Trophy Vault and the Crypt of the First Eaten (slice 1's core has none).

## Themes

Slice 1's four themes stay on rooms 1-28 (`nave`, `stone`, `flesh`, `bone`), with K5's round 3-4 revision. The wings
use K2's paintings (`concept/kreegfall_art/hall_a`, `hall_b`): polished triangle-tiled chitin floors, chitin
pilasters framing flesh panels, bone ribs over every vault, horn braziers. `hh_fleshcm` is K5's calm flesh (installed); `hh_ossniche` the bone-niche wall tile planned for D07 (T).

| Theme | Wall | Bands and ends | Floor | Ceiling | Door/reveal |
| --- | --- | --- | --- | --- | --- |
| `penance` | `hh_basblk` | band 128 `hh_basraw`; ends 64 `hh_chitpan` | `hh_obsflr` | `hh_chitpan` | `hh_iris` / `hh_chitgir` |
| `chapel` | `hh_fleshcm` | band 96 `hh_basblk`; ends 128 `hh_chitpan` (the pilasters of h02) | `hh_chitfl` | `hh_chitpan` between bone rib beams | `hh_jawdoor` / `hh_chitgir` |
| `trophy` | `hh_chitpan` | band 96 `hh_basblk`; ends 64 `hh_horn` | `hh_chitfl` | `hh_skin` | `hh_iris` / `hh_chitgir` |
| `catacomb` | `hh_ossniche` | band 64 `hh_basblk`; ends 64 `hh_chitpan` | `hh_chitfl` | `hh_fleshcm` between bone rib beams | `hh_iris` / `hh_bone` |
| `cloister` | `hh_chitpan` | band 64 `hh_basblk` | `hh_chitfl` | `hh_fleshcm` | (arcades: arched openings, reveal `hh_bone`) |
| `court` | `hh_chitpan` | band 128 `hh_basblk` | `hh_chitfl`; the pod beds `hh_fleshfl` | sky (`sky: true`) | - |
| `nest` | `hh_skin` | band 160 `hh_fleshwl` | `hh_fleshfl` | `hh_fleshcm` | `hh_iris` / `hh_chitgir` |
| `sanctum` | `hh_fleshcm` | band 96 `hh_basblk`; ends 128 `hh_chitpan` | `hh_chitfl` | `hh_fleshwl` between bone rib beams | `hh_iris` / `hh_chitgir` |
| `archive` | `hh_chitpan` | band 96 `hh_basblk` | `hh_chitfl` | `hh_fleshcm` between bone rib beams | `hh_iris` / `hh_chitgir` |

The Brood Court needs `open_sky` in the map's `atmosphere.yml` (the Studio's `sky: true` surface draws the sky there,
README "sky"); K2's h04 asks K3/K5 to decide: open sky it is.

## Rooms

<!-- rooms -->
| # | Id | Name | Outline (units) | Floor | Ceiling | Theme | In it |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `room:entry` | Ziggurat Gate | 666 × 666 | 0 | 448 | stone (slice 1) | Arrival; exit south. Unchanged. |
| 2 | `room:narthex` | Narthex of Horns | 2048 × 512 | 0 | 484 | stone (slice 1) | Unchanged, plus two new doorways: west to the West Ambulatory, east to the East Ambulatory (256 × 288 each, at the narthex's ends). Kreegan door guards (slot 2). |
| 3 | `room:procession` | Processional Door | 864 × 896 | 0 | 610 | nave (slice 1) | Unchanged. |
| 4 | `room:nave` | Nave of the First Ward | 1152 × 3552 | 0 | 1328 | nave (slice 1) | Unchanged, plus: the Pyre Gate (mover, horn spikes, rect(-384, 3504, 384, 3552), height 1088, sinks 1104 into the floor when the four pyres are lit) closes the Twelve Steps; a balcony opening in the south wall at 768 (width 512, sill 768 above the nave floor) to the South Loft. Text on first entry: "Four pyres stand cold in the chapels of the Hall. Light them and the altar stair will open." |
| 5 | `room:altar_steps` | The Twelve Steps | 760 × 256 | 0 → 192 (n) | 1168 | stair (slice 1) | Unchanged; the Pyre Gate stands at its foot in the nave. |
| 6 | `room:altar` | Altar of the High Pyre **(boss)** | 1152 × 960 | 192 | 1328 | nave (slice 1) | Unchanged (the High Pyre, Ward I), plus the Pyre Bridge: a floating platform rect(-576, 4576, 576, 4800), base 352, rise 32, at the gallery level 384, from the west landing to the east landing through two new doorways (256 × 288) in the altar's side walls. Parapets 160 high on both edges (the party must not drop to the altar before the gate sinks). 1 Pyre-Gog pack (slot 1) on it. |
| 7 | `room:apse` | Apse of the Burned | 1152 × 488 | 192 | 704 | bone (slice 1) | Unchanged. |
| 8 | `room:reliquary` | Pyre Reliquary | 640 × 592 | 192 | 576 | stone (slice 1) | Unchanged, plus a doorway in its north wall (224 × 288) to the Way of the Eaten. |
| 9 | `room:west_first_stair` | West Processional Stair | 400 × 896 | 0 → 384 (n) | 704 | stair (slice 1) | Slice 1, unchanged. |
| 10 | `room:west_second_stair` | West High Stair | 400 × 896 | 384 → 768 (s) | 1088 | stair (slice 1) | Slice 1, unchanged. |
| 11 | `room:west_passage` | West Choir Passage | 368 × 2688 | 384 | 704 | flesh (slice 1) | Slice 1, unchanged. |
| 12 | `room:west_landing` | West Choir Landing | 800 × 352 | 384 | 768 | stone (slice 1) | Slice 1, unchanged. |
| 13 | `room:west_south_0` | Chapel of Embers | 400 × 1760 | 0 | 336 | flesh (slice 1) | Slice 1, unchanged. |
| 14 | `room:west_north_0` | Chapel of Ash | 400 × 1760 | 0 | 336 | flesh (slice 1) | Slice 1, unchanged. |
| 15 | `room:west_south_1` | Lower Choir | 400 × 1760 | 384 | 720 | stone (slice 1) | Slice 1, unchanged. |
| 16 | `room:west_north_1` | Fire Gallery | 400 × 1760 | 384 | 720 | stone (slice 1) | Slice 1, unchanged. |
| 17 | `room:west_south_2` | Upper Choir | 400 × 1760 | 768 | 1104 | stone (slice 1) | Slice 1, unchanged. |
| 18 | `room:west_north_2` | Pyre Gallery | 400 × 1760 | 768 | 1104 | stone (slice 1) | Slice 1, unchanged. |
| 19 | `room:east_first_stair` | East Processional Stair | 400 × 896 | 0 → 384 (n) | 704 | stair (slice 1) | Slice 1, unchanged. |
| 20 | `room:east_second_stair` | East High Stair | 400 × 896 | 384 → 768 (s) | 1088 | stair (slice 1) | Slice 1, unchanged. |
| 21 | `room:east_passage` | East Choir Passage | 368 × 2688 | 384 | 704 | flesh (slice 1) | Slice 1, unchanged. |
| 22 | `room:east_landing` | East Choir Landing | 800 × 352 | 384 | 768 | stone (slice 1) | Slice 1, unchanged. |
| 23 | `room:east_south_0` | Ossuary | 400 × 1760 | 0 | 336 | flesh (slice 1) | Slice 1, unchanged. |
| 24 | `room:east_north_0` | Pyre Cells | 400 × 1760 | 0 | 336 | flesh (slice 1) | Slice 1, unchanged. |
| 25 | `room:east_south_1` | Watch Gallery | 400 × 1760 | 384 | 720 | stone (slice 1) | Slice 1, unchanged. |
| 26 | `room:east_north_1` | Offering Gallery | 400 × 1760 | 384 | 720 | stone (slice 1) | Slice 1, unchanged. |
| 27 | `room:east_south_2` | Upper Watch | 400 × 1760 | 768 | 1104 | stone (slice 1) | Slice 1, unchanged. |
| 28 | `room:east_north_2` | High Gallery | 400 × 1760 | 768 | 1104 | stone (slice 1) | Slice 1, unchanged. |
| 29 | `room:south_loft` | South Loft | 2016 × 448 | 768 | 1104 | stone | Gallery Ring, upper: joins the two upper choirs over the procession; balcony into the nave (parapet 52 along the opening). Pyre-Gog firing line: 2 Pyre-Gog packs (slot 1). 2 fire bowls (500) at its ends. |
| 30 | `room:amb_w` | West Ambulatory | 1952 × 320 | 0 | 448 | stone | Corridor from the narthex. 1 Kreegan pack (slot 2). 2 fire bowls (500). |
| 31 | `room:penitents` | Hall of Penitents | 1440 × 2240 | 0 | 640 | penance | Ceiling level 896 over rect(-4192, -1664, -3328, -64). Chained husks of the eaten on the walls (dressing). 2 Kreegan packs, 1 Pyre-Gog pack. 4 fire bowls along the middle (600), alternate bays dark. |
| 32 | `room:cell` | Penitent Cell | 384 × 384 | 0 | 288 | penance | Ichor cask (Might, blood red). Hoard Gizzard (treasure 5). |
| 33 | `room:flagellants` | Flagellants' Store *(secret)* | 384 × 448 | 0 | 288 | penance | Secret. Ichor cask (Speed, violet). Hoard Gizzard (treasure 6, 3 items, 3,000 gold). |
| 34 | `room:wrath` | Chapel of Wrath | 1152 × 1280 | 0 | 768 | chapel | Pyre Chapel 1, painting h02: a long chapel under bone ribs (beams E-W every 320), chitin pilasters framing flesh panels. At its north end a stepped dais (platforms rect(-4176, 1184, -3536, 1536) rise 32 and rect(-4112, 1248, -3600, 1536) base 32 rise 32) with the cold pyre (a horn brazier, K6 `hh_pyre_cold` / lit `hh_horn_fire_bowl` scaled ×2) at (-3856, 1392); two guardian pedestals (platforms 160 square, rise 96) at (-4176, 1040) and (-3536, 1040); a membrane panel framed by horns on the north wall behind the pyre. Keeper: a Pyre Zealot (HH Pyre-Gog C, "Keeper of Wrath", group 51) and 2 Pyre-Magogs (group 51) on the pedestals. War Coffer (treasure 6). Light: the pyre once lit (1000, [255, 120, 40]); before that 2 fire bowls at the door (450). |
| 35 | `room:scorched` | Scorched Stair | 1392 × 384 | 0 → 384 (e) | 768 | stone | 12 steps of 32 up to the east, to the West Outer Gallery. |
| 36 | `room:outer_w` | West Outer Gallery | 384 × 4032 | 384 | 768 | stone | Gallery Ring, outer west arm at 384: joins the Scorched Stair, the West Choir Passage and the Charnel Stair. 2 Pyre-Gog packs. 3 fire bowls (500). |
| 37 | `room:outer_e` | East Outer Gallery | 384 × 4032 | 384 | 768 | stone | Gallery Ring, outer east arm at 384: joins the Gallery of Pride, the East Choir Passage and the Cloister Stair. 2 Pyre-Gog packs. 3 fire bowls (500). |
| 38 | `room:amb_e` | East Ambulatory | 1952 × 320 | 0 | 448 | stone | Corridor from the narthex. 1 Kreegan pack. 2 fire bowls (500). |
| 39 | `room:bell` | Bell Stair | 1024 × 448 | 0 → 384 (e) | 768 | stone | 12 steps of 32 up to the east. A bone bell hangs over it (dressing). |
| 40 | `room:trophy` | Trophy Hall | 1280 × 1792 | 384 | 1024 | trophy | Ceiling level 1280 over the middle. Trophies of eaten worlds on the walls and hung from beams. 2 Kreegan packs (Overseers), 1 Pyre-Gog pack. War Coffer (treasure 6). 4 fire bowls (600). |
| 41 | `room:trophy_vault` | Trophy Vault *(secret)* | 640 × 512 | 384 | 704 | trophy | Secret. Ichor cask (Accuracy, cold blue). Hoard Gizzard (treasure 6, 3 items, 4,000 gold). |
| 42 | `room:pride` | Chapel of Pride | 1152 × 1280 | 384 | 1152 | chapel | Pyre Chapel 2, as Wrath (painting h02): dais at its north end (rect(4416, 928, 5056, 1280) rise 32, rect(4480, 992, 4992, 1280) base 32 rise 32), the pyre at (4736, 1136), pedestals at (4416, 784) and (5056, 784). Keeper: an Overseer (HH Kreegan C, "Keeper of Pride", group 52) and 2 Troopers. Ichor cask (Personality, sulphur yellow). War Coffer (treasure 6). Pyre light as in Wrath. |
| 43 | `room:pride_gallery` | Gallery of Pride | 2272 × 320 | 384 | 704 | stone | Corridor from the East Outer Gallery to the Chapel of Pride. 1 Pyre-Gog pack. 2 fire bowls (500). |
| 44 | `room:charnel` | Charnel Stair | 384 × 1664 | 384 → -768 (n) | 768 | catacomb | 32 steps of 36 down to the north (384 → -768); ceiling slopes to -384. Unlit but for the gallery below. |
| 45 | `room:cat_n` | North Catacomb | 4576 × 448 | -768 | -256 | catacomb | Long niche gallery: bone niches both walls (the skull-niche texture). 2 Brood packs (slot 3), 2 Gloamers placed. Fire bowls every 1024 on alternate sides (450). |
| 46 | `room:cat_w` | West Catacomb | 448 × 3552 | -768 | -256 | catacomb | Niche gallery. 1 Brood pack. Fire bowls every 1024 (450). |
| 47 | `room:cat_s` | South Catacomb | 3520 × 448 | -768 | -256 | catacomb | Niche gallery. 1 Brood pack, 1 Gloamer pack placed. Fire bowls (450). |
| 48 | `room:cat_e` | East Catacomb | 448 × 3072 | -768 | -256 | catacomb | Niche gallery. 1 Brood pack. Fire bowls (450). |
| 49 | `room:hunger` | Chapel of Hunger | 640 × 3072 | -768 | 0 | chapel | Pyre Chapel 3: a long crypt chapel through the middle of the catacombs (ceiling level 256 over its middle third). The cold pyre at (-4000, 4640) on a dais (8-gon r 192, rise 64). Keeper: a Gloamer brood-host (HH Gloamer C, "Keeper of Hunger", group 53) and 4 Gloamers. War Coffer (treasure 6). Pyre light once lit. |
| 50 | `room:black_pool` | Pool Crossing | 1184 × 896 | -768 | 0 | catacomb | Painting h03: a square-vaulted crossing between the West Catacomb and the Chapel of Hunger, burial niches in three tiers on its walls. The Black Ichor Pool at its centre: sunken level 12-gon r 288 at (-4944, 4640), floor -832, black ichor, the rim prop (K6) with four horn tusks. Light: its glow (height -800, 700, [120, 200, 60], pulse 0.15), two fire bowls in the niches (300). |
| 51 | `room:bone_pit` | Bone Pit | 672 × 1408 | -1152 | -320 | catacomb | A tar pit full of bones. Entry ledge: level rect(-2752, 3936, -2496, 5344) at -768; flight down from (-2752, 4100) to (-2950, 4100). Tar floor (tartyl, 12 Body every 2 s) with a bone mound (platform rect(-3040, 4900, -2848, 5216), rise 96): ichor cask (Endurance, sickly green) and Hoard Gizzard (treasure 6). 3 Gloamers rise from the tar when the party steps down. Light: one fire bowl on the ledge (500). |
| 52 | `room:first_eaten` | Crypt of the First Eaten *(secret)* | 640 × 576 | -768 | -384 | catacomb | Secret. Ichor cask (Intellect, ember orange). Hoard Gizzard (treasure 6, 3 items). |
| 53 | `room:ash_crypt` | Crypt of Ash | 640 × 608 | -768 | -384 | catacomb | Burnt remains. 1 Brood pack. Hoard Gizzard (treasure 5). 1 fire bowl (450). |
| 54 | `room:cloister_stair` | Cloister Stair | 1152 × 384 | 0 → 384 (w) | 768 | stone | 12 steps of 32 down to the east (384 → 0). |
| 55 | `room:walk_w` | West Walk | 512 × 3136 | 0 | 512 | cloister | Arcade on the court: three openings (along 0.25, 0.5, 0.75; 384 × 384, arched). 1 Brood pack. |
| 56 | `room:walk_s` | South Walk | 2048 × 512 | 0 | 512 | cloister | Arcade: three openings to the court, one to the Nursery. 1 Brood pack. |
| 57 | `room:walk_e` | East Walk | 512 × 3136 | 0 | 512 | cloister | Arcade: three openings to the court, the Chapel of Greed's door. 1 Brood pack. |
| 58 | `room:walk_n` | North Walk | 2048 × 512 | 0 | 512 | cloister | Arcade: three openings to the court; the Harvesters' Walk at its west end. 1 Brood pack. |
| 59 | `room:court` | Brood Court | 2048 × 2048 | 0 | 1024 | court | Open to the red sky (ceiling surface `sky: true`; atmosphere.yml `open_sky`). Egg-pod garden: four flesh beds (levels rise 32, 512 × 512, one per quarter) with 6 egg clusters (HH Egg Cluster, hatch 2 Brood each when the party enters the court, as D04), 2 Brood packs, 1 Brood Mother (HH Brood D). Ichor cask (Luck, pale white) by the central fount. Light: the sky; 4 fire bowls at the bed corners (600). |
| 60 | `room:nursery` | Brood Nursery | 1024 × 800 | 0 | 448 | nest | Egg sacs on the walls (dressing), 2 egg clusters, 1 Brood pack. Hoard Gizzard (treasure 5). Green glow (500). |
| 61 | `room:greed` | Chapel of Greed | 1280 × 1152 | 0 | 768 | chapel | Pyre Chapel 4, as Wrath (painting h02) turned east: dais at its east end (rect(7104, 4896, 7456, 5536) rise 32, rect(7168, 4960, 7456, 5472) base 32 rise 32), the pyre at (7312, 5216), pedestals at (6960, 4896) and (6960, 5536). Keeper: a Brood Mother (HH Brood D, "Keeper of Greed", group 54) and 2 Brood Stalkers. Hoard heaped round the pyre (dressing). War Coffer (treasure 6). Pyre light once lit. |
| 62 | `room:way` | Way of the Eaten | 512 × 256 | 192 → 0 (n) | 576 | bone | 6 steps of 32 down to the north (192 → 0). |
| 63 | `room:antechamber` | Harvest Antechamber | 1536 × 512 | 0 | 640 | sanctum | Racks of empty implant cradles (dressing). 2 Kreegan packs (Overseers). 2 fire bowls (600). |
| 64 | `room:sanctum` | The Sanctum **(boss)** | 1978 × 1978 | 0 | 896 | sanctum | Painting h05. Rib dome (ceiling level 1408, top_scale 0.3; bone beams from the walls to the crown). The harvest dais: platform 8-gon r 320 at (0, 8400), rise 64, ringed by a glowing channel (a ring of `hh_lavacrt` floor faces 96 wide round the dais: `floor_surfaces` at its points, or two C-shaped sunken levels at -16), horn fire bowls round the walls. The Sin-Harvester (boss, group 80) on the dais. Four Ancient implant cradles (destructibles on K6 props, hp 600, metal) at (±453, 7376) and (±453, 8282), each with a captive husk and a cold blue light (500, [110, 170, 255]). Doors: S open, W and E bolted until he dies, N sealed (the Archive). Lights: 4 cradles, 2 fire bowls at the dais (700). |
| 65 | `room:archive` | Archive of the Eaten | 2560 × 640 | 0 | 704 | archive | Painting h06. Sealed until the Sin-Harvester dies; entered at its west end from the Sanctum, the long axis runs east. Rib vault (bone beams N-S every 320). Ancient implant cradles in chitin rack frames along both long walls (K6 props, 7 a side, every 320) over ichor channels (sunken levels rect(-352, 8850, 2208, 8946) and rect(-352, 9394, 2208, 9490) at -64, hh_ichor). The lit cradle on a plinth (platform 256 × 192, rise 64) at the east end: the Implant Lectern at (2048, 9170), `Hesper.archiveTerminal()` teaches Implants (K4/K10). Ichor cask (Accuracy, cold blue). Two War Coffers (treasure 6). Lights: the cradles' cold blue (4, radius 500, [110, 170, 255]), the channels (pulse). |
| 66 | `room:west_door` | Harvesters' West Door | 963 × 384 | 0 | 448 | sanctum | Bolted from the Sanctum until the Sin-Harvester dies (the shortcut back to the catacombs). 1 fire bowl. |
| 67 | `room:bone_stair` | Bone Stair | 512 × 896 | 0 → -768 (s) | 384 | catacomb | 24 steps of 32 down to the south (0 → -768), to the North Catacomb. |
| 68 | `room:harvest_walk` | Harvesters' Walk | 3075 × 1120 | 0 | 448 | sanctum | L-shaped corridor from the Cloister's North Walk to the Sanctum's east door (bolted until he dies). 1 Kreegan pack. 3 fire bowls (450). |
| 69 | `room:cell2` | Penitent Cell | 384 × 384 | 0 | 288 | penance | A husk in chains (dressing); 1 Brood pack waits inside. |
<!-- /rooms -->

### Outlines

<!-- outlines -->
| # | Outline points (x, y), counter-clockwise, or the build call |
| ---: | --- |
| 1 | `[[-138, -1503], [-333, -1698], [-333, -1974], [-138, -2169], [138, -2169], [333, -1974], [333, -1698], [138, -1503]]` |
| 2 | `[[-1024, -1472], [1024, -1472], [1024, -960], [-1024, -960]]` |
| 3 | `[[-432, -928], [432, -928], [432, -32], [-432, -32]]` |
| 4 | `[[-576, 0], [576, 0], [576, 3552], [-576, 3552]]` |
| 5 | `[[-380, 3584], [380, 3584], [380, 3840], [-380, 3840]]` |
| 6 | `[[-576, 3872], [576, 3872], [576, 4832], [-576, 4832]]` |
| 7 | `[[-576, 4864], [576, 4864], [576, 5352], [-576, 5352]]` |
| 8 | `[[-320, 5384], [320, 5384], [320, 5976], [-320, 5976]]` |
| 9 | `[[-1008, -928], [-608, -928], [-608, -32], [-1008, -32]]` |
| 10 | `[[-1008, 3584], [-608, 3584], [-608, 4480], [-1008, 4480]]` |
| 11 | `[[-1408, 1792], [-1040, 1792], [-1040, 4480], [-1408, 4480]]` |
| 12 | `[[-1408, 4512], [-608, 4512], [-608, 4864], [-1408, 4864]]` |
| 13 | `[[-1008, 0], [-608, 0], [-608, 1760], [-1008, 1760]]` |
| 14 | `[[-1008, 1792], [-608, 1792], [-608, 3552], [-1008, 3552]]` |
| 15 | `[[-1008, 0], [-608, 0], [-608, 1760], [-1008, 1760]]` |
| 16 | `[[-1008, 1792], [-608, 1792], [-608, 3552], [-1008, 3552]]` |
| 17 | `[[-1008, 0], [-608, 0], [-608, 1760], [-1008, 1760]]` |
| 18 | `[[-1008, 1792], [-608, 1792], [-608, 3552], [-1008, 3552]]` |
| 19 | `[[608, -928], [1008, -928], [1008, -32], [608, -32]]` |
| 20 | `[[608, 3584], [1008, 3584], [1008, 4480], [608, 4480]]` |
| 21 | `[[1040, 1792], [1408, 1792], [1408, 4480], [1040, 4480]]` |
| 22 | `[[608, 4512], [1408, 4512], [1408, 4864], [608, 4864]]` |
| 23 | `[[608, 0], [1008, 0], [1008, 1760], [608, 1760]]` |
| 24 | `[[608, 1792], [1008, 1792], [1008, 3552], [608, 3552]]` |
| 25 | `[[608, 0], [1008, 0], [1008, 1760], [608, 1760]]` |
| 26 | `[[608, 1792], [1008, 1792], [1008, 3552], [608, 3552]]` |
| 27 | `[[608, 0], [1008, 0], [1008, 1760], [608, 1760]]` |
| 28 | `[[608, 1792], [1008, 1792], [1008, 3552], [608, 3552]]` |
| 29 | `[[-1008, -480], [1008, -480], [1008, -32], [-1008, -32]]` |
| 30 | `[[-3008, -1376], [-1056, -1376], [-1056, -1056], [-3008, -1056]]` |
| 31 | `[[-4480, -1984], [-3040, -1984], [-3040, 256], [-4480, 256]]` |
| 32 | `[[-4896, -1408], [-4512, -1408], [-4512, -1024], [-4896, -1024]]` |
| 33 | `[[-4896, -512], [-4512, -512], [-4512, -64], [-4896, -64]]` |
| 34 | `[[-4432, 288], [-3280, 288], [-3280, 1568], [-4432, 1568]]` |
| 35 | `[[-3248, 746], [-1856, 746], [-1856, 1130], [-3248, 1130]]` |
| 36 | `[[-1824, 448], [-1440, 448], [-1440, 4480], [-1824, 4480]]` |
| 37 | `[[1440, 448], [1824, 448], [1824, 4480], [1440, 4480]]` |
| 38 | `[[1056, -1376], [3008, -1376], [3008, -1056], [1056, -1056]]` |
| 39 | `[[3040, -1440], [4064, -1440], [4064, -992], [3040, -992]]` |
| 40 | `[[4096, -1792], [5376, -1792], [5376, 0], [4096, 0]]` |
| 41 | `[[5408, -1344], [6048, -1344], [6048, -832], [5408, -832]]` |
| 42 | `[[4160, 32], [5312, 32], [5312, 1312], [4160, 1312]]` |
| 43 | `[[1856, 522], [4128, 522], [4128, 842], [1856, 842]]` |
| 44 | `[[-1824, 4512], [-1440, 4512], [-1440, 6176], [-1824, 6176]]` |
| 45 | `[[-6016, 6208], [-1440, 6208], [-1440, 6656], [-6016, 6656]]` |
| 46 | `[[-6016, 2624], [-5568, 2624], [-5568, 6176], [-6016, 6176]]` |
| 47 | `[[-5536, 2624], [-2016, 2624], [-2016, 3072], [-5536, 3072]]` |
| 48 | `[[-2464, 3104], [-2016, 3104], [-2016, 6176], [-2464, 6176]]` |
| 49 | `[[-4320, 3104], [-3680, 3104], [-3680, 6176], [-4320, 6176]]` |
| 50 | `[[-5536, 4192], [-4352, 4192], [-4352, 5088], [-5536, 5088]]` |
| 51 | `[[-3168, 3936], [-2496, 3936], [-2496, 5344], [-3168, 5344]]` |
| 52 | `[[-3072, 6688], [-2432, 6688], [-2432, 7264], [-3072, 7264]]` |
| 53 | `[[-5120, 1984], [-4480, 1984], [-4480, 2592], [-5120, 2592]]` |
| 54 | `[[1856, 3968], [3008, 3968], [3008, 4352], [1856, 4352]]` |
| 55 | `[[3040, 3712], [3552, 3712], [3552, 6848], [3040, 6848]]` |
| 56 | `[[3584, 3712], [5632, 3712], [5632, 4224], [3584, 4224]]` |
| 57 | `[[5664, 3712], [6176, 3712], [6176, 6848], [5664, 6848]]` |
| 58 | `[[3584, 6336], [5632, 6336], [5632, 6848], [3584, 6848]]` |
| 59 | `[[3584, 4256], [5632, 4256], [5632, 6304], [3584, 6304]]` |
| 60 | `[[4096, 2880], [5120, 2880], [5120, 3680], [4096, 3680]]` |
| 61 | `[[6208, 4640], [7488, 4640], [7488, 5792], [6208, 5792]]` |
| 62 | `[[-256, 6008], [256, 6008], [256, 6264], [-256, 6264]]` |
| 63 | `[[-768, 6296], [768, 6296], [768, 6808], [-768, 6808]]` |
| 64 | `ngon((0, 7829), 1024, 12)` |
| 65 | `[[-352, 8850], [2208, 8850], [2208, 9490], [-352, 9490]]` |
| 66 | `[[-1984, 7616], [-1021, 7616], [-1021, 8000], [-1984, 8000]]` |
| 67 | `[[-1984, 6688], [-1472, 6688], [-1472, 7584], [-1984, 7584]]` |
| 68 | `[[1021, 7616], [3584, 7616], [3584, 6880], [4096, 6880], [4096, 8000], [1021, 8000]]` |
| 69 | `[[-4896, -1920], [-4512, -1920], [-4512, -1536], [-4896, -1536]]` |
<!-- /outlines -->

## Connections

<!-- links -->
| From | To | Kind | Width | Where (x, y) | Note |
| --- | --- | --- | ---: | --- | --- |
| 1 Ziggurat Gate | 2 Narthex of Horns | opening **critical** | 208 | 0, -1488 | Slice 1. |
| 2 Narthex of Horns | 3 Processional Door | opening **critical** | 384 | 0, -944 | Slice 1. |
| 3 Processional Door | 4 Nave of the First Ward | opening **critical** | 512 | 0, -16 | Slice 1. |
| 4 Nave of the First Ward | 5 The Twelve Steps | gate (lever or event) **critical** | full | 0, 3568 | The Pyre Gate (in the nave): sinks when all four pyres burn. |
| 5 The Twelve Steps | 6 Altar of the High Pyre | opening **critical** | full | 0, 3856 | Slice 1. |
| 6 Altar of the High Pyre | 7 Apse of the Burned | opening **critical** | 256 | 0, 4848 | Slice 1. |
| 7 Apse of the Burned | 8 Pyre Reliquary | sealed until the boss dies **critical** | 224 | 0, 5368 | Slice 1: opens when the High Pyre dies. |
| 2 Narthex of Horns | 9 West Processional Stair | opening | 256 | -808, -944 | Slice 1. |
| 11 West Choir Passage | 12 West Choir Landing | opening | 256 | -1224, 4496 | Slice 1. |
| 12 West Choir Landing | 10 West High Stair | opening | 256 | -808, 4496 | Slice 1. |
| 4 Nave of the First Ward | 13 Chapel of Embers | opening | 288 | -592, 880 | Slice 1. |
| 4 Nave of the First Ward | 14 Chapel of Ash | opening | 288 | -592, 2672 | Slice 1. |
| 13 Chapel of Embers | 14 Chapel of Ash | opening | 208 | -808, 1776 | Slice 1. |
| 4 Nave of the First Ward | 15 Lower Choir | opening | full | -592, 880 | Slice 1. |
| 4 Nave of the First Ward | 16 Fire Gallery | opening | full | -592, 2672 | Slice 1. |
| 15 Lower Choir | 16 Fire Gallery | opening | 208 | -808, 1776 | Slice 1. |
| 9 West Processional Stair | 15 Lower Choir | opening | 256 | -808, -16 | Slice 1. |
| 16 Fire Gallery | 11 West Choir Passage | opening | 208 | -1024, 2672 | Slice 1. |
| 4 Nave of the First Ward | 17 Upper Choir | opening | full | -592, 880 | Slice 1. |
| 4 Nave of the First Ward | 18 Pyre Gallery | opening | full | -592, 2672 | Slice 1. |
| 17 Upper Choir | 18 Pyre Gallery | opening | 208 | -808, 1776 | Slice 1. |
| 10 West High Stair | 18 Pyre Gallery | opening | 256 | -808, 3568 | Slice 1. |
| 2 Narthex of Horns | 19 East Processional Stair | opening | 256 | 808, -944 | Slice 1. |
| 21 East Choir Passage | 22 East Choir Landing | opening | 256 | 1224, 4496 | Slice 1. |
| 22 East Choir Landing | 20 East High Stair | opening | 256 | 808, 4496 | Slice 1. |
| 4 Nave of the First Ward | 23 Ossuary | opening | 288 | 592, 880 | Slice 1. |
| 4 Nave of the First Ward | 24 Pyre Cells | opening | 288 | 592, 2672 | Slice 1. |
| 23 Ossuary | 24 Pyre Cells | opening | 208 | 808, 1776 | Slice 1. |
| 4 Nave of the First Ward | 25 Watch Gallery | opening | full | 592, 880 | Slice 1. |
| 4 Nave of the First Ward | 26 Offering Gallery | opening | full | 592, 2672 | Slice 1. |
| 25 Watch Gallery | 26 Offering Gallery | opening | 208 | 808, 1776 | Slice 1. |
| 19 East Processional Stair | 25 Watch Gallery | opening | 256 | 808, -16 | Slice 1. |
| 26 Offering Gallery | 21 East Choir Passage | opening | 208 | 1024, 2672 | Slice 1. |
| 4 Nave of the First Ward | 27 Upper Watch | opening | full | 592, 880 | Slice 1. |
| 4 Nave of the First Ward | 28 High Gallery | opening | full | 592, 2672 | Slice 1. |
| 27 Upper Watch | 28 High Gallery | opening | 208 | 808, 1776 | Slice 1. |
| 20 East High Stair | 28 High Gallery | opening | 256 | 808, 3568 | Slice 1. |
| 29 South Loft | 17 Upper Choir | opening | 208 | -808, -16 |  |
| 29 South Loft | 27 Upper Watch | opening | 208 | 808, -16 |  |
| 29 South Loft | 4 Nave of the First Ward | opening | 512 | 0, -16 | Balcony, sill 768 over the nave floor. |
| 12 West Choir Landing | 6 Altar of the High Pyre | opening | 256 | -592, 4672 | Pyre Bridge doorway, sill 384 (on the bridge). |
| 6 Altar of the High Pyre | 22 East Choir Landing | opening | 256 | 592, 4672 | Pyre Bridge doorway, sill 384. |
| 2 Narthex of Horns | 30 West Ambulatory | opening **critical** | 256 | -1040, -1216 |  |
| 30 West Ambulatory | 31 Hall of Penitents | opening **critical** | 256 | -3024, -1216 |  |
| 31 Hall of Penitents | 32 Penitent Cell | door | 192 | -4496, -1216 |  |
| 31 Hall of Penitents | 69 Penitent Cell | door | 192 | -4496, -1728 |  |
| 31 Hall of Penitents | 33 Flagellants' Store | secret door | 192 | -4496, -288 | Stone leaf in the wall texture; perception 15. |
| 31 Hall of Penitents | 34 Chapel of Wrath | opening **critical** | 320 | -3856, 272 |  |
| 34 Chapel of Wrath | 35 Scorched Stair | opening **critical** | 256 | -3264, 938 |  |
| 35 Scorched Stair | 36 West Outer Gallery | opening **critical** | 256 | -1840, 938 |  |
| 36 West Outer Gallery | 11 West Choir Passage | opening **critical** | 256 | -1424, 3136 |  |
| 37 East Outer Gallery | 21 East Choir Passage | opening **critical** | 256 | 1424, 3136 |  |
| 2 Narthex of Horns | 38 East Ambulatory | opening | 256 | 1040, -1216 |  |
| 38 East Ambulatory | 39 Bell Stair | opening | 256 | 3024, -1216 |  |
| 39 Bell Stair | 40 Trophy Hall | opening | 256 | 4080, -1216 |  |
| 40 Trophy Hall | 41 Trophy Vault | secret door | 192 | 5392, -1088 | Behind a hanging trophy; perception 15. |
| 40 Trophy Hall | 42 Chapel of Pride | opening | 320 | 4736, 16 |  |
| 37 East Outer Gallery | 43 Gallery of Pride | opening **critical** | 256 | 1840, 682 |  |
| 43 Gallery of Pride | 42 Chapel of Pride | opening **critical** | 256 | 4144, 682 |  |
| 36 West Outer Gallery | 44 Charnel Stair | opening **critical** | 320 | -1632, 4496 |  |
| 44 Charnel Stair | 45 North Catacomb | opening **critical** | 320 | -1632, 6192 |  |
| 46 West Catacomb | 45 North Catacomb | opening | 320 | -5792, 6192 |  |
| 46 West Catacomb | 47 South Catacomb | opening | 320 | -5552, 2848 |  |
| 47 South Catacomb | 48 East Catacomb | opening | 320 | -2240, 3088 |  |
| 48 East Catacomb | 45 North Catacomb | opening | 320 | -2240, 6192 |  |
| 45 North Catacomb | 49 Chapel of Hunger | opening **critical** | 320 | -4000, 6192 |  |
| 47 South Catacomb | 49 Chapel of Hunger | opening | 320 | -4000, 3088 |  |
| 46 West Catacomb | 50 Pool Crossing | opening | 320 | -5552, 4640 |  |
| 50 Pool Crossing | 49 Chapel of Hunger | opening | 320 | -4336, 4640 |  |
| 48 East Catacomb | 51 Bone Pit | opening | 256 | -2480, 4640 | Onto the ledge (-768). |
| 45 North Catacomb | 52 Crypt of the First Eaten | secret door | 192 | -2752, 6672 | Niche wall leaf; perception 15. |
| 47 South Catacomb | 53 Crypt of Ash | opening | 224 | -4800, 2608 |  |
| 37 East Outer Gallery | 54 Cloister Stair | opening **critical** | 256 | 1840, 4160 |  |
| 54 Cloister Stair | 55 West Walk | opening **critical** | 256 | 3024, 4160 |  |
| 55 West Walk | 59 Brood Court | opening **critical** | 384 | 3568, 5280 | Arcade, three openings (along 0.25, 0.5, 0.75). |
| 56 South Walk | 59 Brood Court | opening | 384 | 4608, 4240 | Arcade, three openings. |
| 57 East Walk | 59 Brood Court | opening **critical** | 384 | 5648, 5280 | Arcade, three openings. |
| 58 North Walk | 59 Brood Court | opening | 384 | 4608, 6320 | Arcade, three openings. |
| 55 West Walk | 56 South Walk | opening | 448 | 3568, 3968 |  |
| 57 East Walk | 56 South Walk | opening | 448 | 5648, 3968 |  |
| 55 West Walk | 58 North Walk | opening | 448 | 3568, 6592 |  |
| 57 East Walk | 58 North Walk | opening | 448 | 5648, 6592 |  |
| 56 South Walk | 60 Brood Nursery | opening | 256 | 4608, 3696 |  |
| 57 East Walk | 61 Chapel of Greed | opening **critical** | 320 | 6192, 5216 |  |
| 8 Pyre Reliquary | 62 Way of the Eaten | opening **critical** | 224 | 0, 5992 |  |
| 62 Way of the Eaten | 63 Harvest Antechamber | opening **critical** | 384 | 0, 6280 |  |
| 63 Harvest Antechamber | 64 The Sanctum | opening **critical** | 384 | 0, 6824 |  |
| 64 The Sanctum | 65 Archive of the Eaten | sealed until the boss dies **critical** | 320 | 0, 8834 | Iris; opens when the Sin-Harvester (group 80) dies. |
| 64 The Sanctum | 66 Harvesters' West Door | sealed until the boss dies | 256 | -1005, 7808 | Bolted until he dies: shortcut to the catacombs. |
| 66 Harvesters' West Door | 67 Bone Stair | opening | 320 | -1728, 7600 |  |
| 67 Bone Stair | 45 North Catacomb | opening | 320 | -1728, 6672 |  |
| 64 The Sanctum | 68 Harvesters' Walk | sealed until the boss dies | 256 | 1005, 7808 | Bolted until he dies: shortcut to the cloister. |
| 68 Harvesters' Walk | 58 North Walk | opening | 384 | 3840, 6864 |  |
<!-- /links -->

Graph of the wings (critical path in bold; the four chapels in any order):

```
**1 Gate → 2 Narthex → 3 Procession → 4 Nave → [Pyre Gate] 5 Twelve Steps → 6 Altar (Ward I) → (sealed) 7 Apse → 8 Reliquary → 62 Way → 63 Antechamber → 64 Sanctum → (sealed) 65 Archive**
2 ↔ 30 West Ambulatory ↔ 31 Penitents ↔ 32, 69 cells, (secret) 33;  31 ↔ **34 Wrath** ↔ 35 Scorched Stair ↔ 36 West Outer Gallery ↔ 11 West Choir Passage
36 ↔ 44 Charnel Stair ↔ 45 North Catacomb ↔ 46 West ↔ 47 South ↔ 48 East ↔ 45 (ring);  45 ↔ **49 Hunger** ↔ 47;  46 ↔ 50 Pool Crossing ↔ 49
48 ↔ 51 Bone Pit;  45 ↔ (secret) 52 First Eaten;  47 ↔ 53 Crypt of Ash
2 ↔ 38 East Ambulatory ↔ 39 Bell Stair ↔ 40 Trophy Hall ↔ (secret) 41;  40 ↔ **42 Pride** ↔ 43 Gallery of Pride ↔ 37 East Outer Gallery ↔ 21 East Choir Passage
37 ↔ 54 Cloister Stair ↔ 55 West Walk ↔ 59 Court ↔ 56/57/58 walks;  56 ↔ 60 Nursery;  57 ↔ **61 Greed**
12 West Landing ↔ 6 (Pyre Bridge, 384) ↔ 22 East Landing;  29 South Loft ↔ 17, 27 upper choirs, balcony over 4
64 ↔ (bolted) 66 West Door ↔ 67 Bone Stair ↔ 45;  64 ↔ (bolted) 68 Harvesters' Walk ↔ 58 North Walk
```

## Monsters

Map slots (W): slot 1 `HH Pyre-Gog` tier 3, 2-4, weight 40; slot 2 `HH Kreegan` tier 3, 2-3, weight 35; slot 3
`HH Brood` tier 3, 3-5, weight 25 (the cloister and the catacombs). Placed: the four keepers and their guards
(groups 51-54), Gloamers in the catacombs (`HH Gloamer`, 2 packs of 2-3 and the Hunger keeper's four), the Brood
Mother tier in the court and Greed, the High Pyre (slice 1, group 50), the Sin-Harvester (group 80). Egg clusters (the
D04 row) in the court and the nursery.

| Row | What | Level | Notes |
| --- | --- | --- | --- |
| Keepers | named elites of existing rows: Pyre Zealot (Wrath), Overseer (Pride), Gloamer C (Hunger), Brood Mother tier D (Greed) | their row | `name:` on the placed monster; hp ×2 through `hp` |
| `HH Sin-Harvester` (boss) | Kreegan noble-priest with four arms and two blades, horn crown, chitin mantle (K2 h05, K7) | 120, hp ×8, xp ×8 | melee and Fire Bolt; the grafts below |

About 140 monsters when the map fills (about 40 spawn markers, 14 placed keepers and guards, 10 Gloamers, 8 egg
clusters, two bosses), the density of Baa's late-game halls.

## The pyres and the Pyre Gate

H-112 (lane DT, 2026-11-28): only Wrath (1) and Pride (2) are cold pyres with `evt:w_pyre_<k>`; `evt:w_gate` waits for
those two (map vars 9 and 10). Hunger's and Greed's fire bowls and lights are on from the start, with no event. The
text below is the original four-pyre design.

- **Pyre k** (k = 1 Wrath, 2 Pride, 3 Hunger, 4 Greed): a cold horn brazier on the chapel's dais (K6 `hh_pyre_cold`)
  with the lit brazier (`hh_horn_fire_bowl` ×2) hidden in the same place and its light off. `evt:pyre_<k>` (click on
  the cold brazier, once): condition `kills: {group: 50 + k}`; effects hide the cold one, show the lit one,
  `lights_on`, `add` 1 to map variable `pyres`, text "The pyre of <Wrath> catches. (n of 4)" (the count by `lua`).
  Locked text: "The pyre's keeper still stands guard."
- **The gate:** `mover:pyre_gate` in the nave, rect(-384, 3504, 384, 3552), height 1088, horn-spike surface
  (`hh_horn`), `travel: [0, 0, -1104]`, speed 128. `evt:pyres_lit` (timer 2 s, once, `map_var: {name: pyres,
  at_least: 4}`): opens the mover, shake 0.5 for 1.5 s, text "Far off in the nave, the horn gate sinks into the floor."
  Step on the Twelve Steps before then: `evt:gate_text` "A gate of horn bars the altar stair. Four pyres, four keepers."
- The Pyre Bridge's parapets (160) keep the party from dropping to the altar before the gate sinks; the playtest
  checks it with a jump.

## Ward I

Slice 1's wiring stays as it is (`evt:ward_broken`, the cinematic, `evt:pyre_dead` opening the reliquary). Only the
way to the altar changes. `tests/slice_route.yml` and `maps/d05/playtest.yml` need the four pyres first (or a test
switch that sets `pyres` to 4).

## The final boss: the Sin-Harvester, step by step

1. **Entry.** From the antechamber (step event on the Sanctum, once): "The Sin-Harvester turns from his cradles.
   'More champions. I will take what is worth keeping.'" Sets `in_sanctum`. The four Ancient cradles glow cold blue
   round the room; a husk hangs in each.
2. **Harvesting.** Every 12 s while `in_sanctum` is set and he lives, he harvests the next intact cradle in turn: its
   blue light flares red for 3 s (the warning), then a Brood Stalker bursts from its husk (`evt:harvest`, lane W's
   `Hesper.harvesterHarvest()`: pick the cradle, pulse its light, summon `HH Brood C` there, group 81). No intact
   cradle, no adds.
3. **Grafts.** At two thirds and one third of his hit points (W/K10: an actor behaviour, docs/ACTOR_SCRIPTING) he
   tears the implant from an intact cradle and drives it into himself: the cradle goes dark and breaks, text "The
   Sin-Harvester tears an implant from a cradle and grafts it into his own flesh." Graft 1: he blinks (the `blink`
   modifier). Graft 2: haste and regeneration. With no intact cradle left: "He reaches for a cradle, but none is
   left." and no graft.
4. **The choice.** Each cradle is a destructible (hp 600, metal); breaking one costs time under his blades but takes
   away an add source and a graft. Breaking all four first makes the fight a plain duel. This is the fight's
   readable rule, and it differs from the other bosses' shields (D03, D05 Ward, D06).
5. **Death.** `evt:harvester_dead` (timer 2 s, once, `kills: {group: 80}`): the dais ring channel dims, the Archive
   iris opens, the west and east doors unbolt, text "The Sin-Harvester falls among his cradles. Behind him, the
   Archive of the Eaten opens." Lane W's kill hook completes **The Archive of the Eaten** and pays its reward.
6. **The Archive.** The lectern (`evt:lectern`, click): `Hesper.archiveTerminal()` (K4/K10; H-38, H-41, H-51) teaches
   Implants to the character who uses it.

## Wiring list (new)

`evt:nave_text` (step on the nave, once), `evt:gate_text`, `evt:pyre_1..4`, `evt:pyres_lit`, `evt:sanctum_enter`,
`evt:harvest` (timer 12 s), `evt:cradle_1..4_broken` (each cradle's `on_destroyed`: light off, text "The cradle
shatters. One implant fewer for him."), `evt:harvester_dead`, `evt:archive_door` / `evt:west_door` /
`evt:east_door` (locked texts "Sealed from within the Sanctum."), `evt:lectern`, `evt:black_pool`
(`Hesper.blackIchorPool()`), `evt:tar_on/off/tar` (the Bone Pit), `evt:court_hatch` and `evt:nursery_hatch` (egg
clusters, once each, as D04), the new chests, the eight casks (`Hesper.drinkCask(...)`: Might in the Penitent Cell,
Speed in the Flagellants' Store, Accuracy in the Trophy Vault and the Archive, Personality in the Chapel of Pride,
Intellect in the Crypt of the First Eaten, Endurance on the Bone Pit's mound, Luck in the Brood Court).

Doors: `door:amb_w`, `door:amb_e` (the narthex's new irises, open), `door:cells` (two), `door:flagellants`,
`door:trophy_vault`, `door:first_eaten` (`secret: true`), `door:archive` (iris, sealed), `door:sanctum_w`,
`door:sanctum_e` (bolted), `door:wrath_jaw`, `door:pride_jaw`, `door:greed_jaw` (the chapels' jaw doors, open both
ways); the catacomb chapel and the nave keep open doorways.

## Directive hooks

- **First Ward** (exists): unchanged (`Hesper.wardBroken(1)`).
- The High Pyre's kill (exists) sets `d05_cleared` 120035 today; in the L it should move to the Sin-Harvester's kill
  (the dungeon is not cleared at the altar any more). Request to W.
- **The Archive of the Eaten** (W, new; design.py's Directive list): `when: {killed: [sin_harvester]}`, sets
  `d05_cleared` 120035, Lantern line, experience.
- Pyres: an autonote per pyre lit (optional, W).

## Paint targets (lane K2)

K2 has painted six (`hall_a/h01-h03`, `hall_b/h04-h06`). Their rooms and block-out cameras:

| Painting | Room | Camera |
| --- | --- | --- |
| h01 Gallery Ring | 17/27 upper choirs over 4 the nave | from the South Loft's balcony (0, -200, 768 + eye) looking north to the altar |
| h02 Pyre Chapel | 34 Chapel of Wrath (the others are its copies) | from its door (-3856, 380, eye) looking north at the dais |
| h03 Catacombs | 50 Pool Crossing | from the West Catacomb's doorway (-5480, 4640, -768 + eye) looking east over the pool |
| h04 Brood Cloister | 59 Brood Court | from the West Walk's middle arch (3300, 5280, eye) looking east |
| h05 Sanctum | 64 The Sanctum | from the antechamber door (0, 6900, eye) looking north at the dais |
| h06 Archive | 65 Archive of the Eaten | from its west door (-200, 9170, eye) looking east to the lectern |

Worth one more painting: **the Trophy Hall** (40) from the Bell Stair's top (4150, -1216, 384 + eye) looking east, and
**the Bone Pit** (51) from its ledge.

## Requests and open questions

- **W:** slot 3, the keepers' names, `HH Sin-Harvester`, the Directive, `d05_cleared` moved, the harvest and graft
  hooks, the cask, pool and lectern hooks. **K7:** the Sin-Harvester (H-47: new). **K6:** `hh_pyre_cold`, the
  Ancient implant cradle (Sanctum and Archive), rib bridge, tusks. **T:** `hh_ossniche`. **K5:** the
  core's look revision stays compatible: nothing in rooms 1-28 moves; the new doorways are in the narthex's end walls,
  the altar's side walls (at 384) and the reliquary's north wall.
- **Taken without asking:** the Pyre Gate is a mover in the nave rather than a door on the Twelve Steps' opening,
  because that opening is the full width (760) and full height (1072) of the steps; the Pyre Bridge closes the 384
  ring over the altar behind the Heart (its parapets stop a drop before the gate sinks); the Sanctum floor is 0 and
  the Way of the Eaten steps down 192 from the reliquary so the cloister and catacomb shortcuts meet it without
  stairs; the Black Ichor Pool sits in the catacombs' crossing (h03), not in a chapel.
