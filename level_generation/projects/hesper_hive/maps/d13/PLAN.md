# D13 The Hive-Ship (`hh_d13.blv`, map 9223): plan

Lane K3b, 2026-11-25. Build source for `maps/d13/gen.py`: the outlines and heights in `plan.py` (run it after any
change: it checks every opening the way the Studio builds one, redraws `plan.svg`/`plan.png` with one panel per deck
and rewrites the tables below). Concept: "Inside the crashed meteor-ship, built directly from the MM6 Hive's materials:
flesh corridors framed by purple chitin girders, organic machinery and iris doors. A labyrinth on three decks around
the reactor." Fight: "The Hierarch holds the reactor chamber, shielded by the throne conduits. Destroying the reactor is
a cinematic with heavy shake, and it opens the Descent." Per H-74 the four conduits stand in remote rooms across the
three decks (a ship-wide hunt) and the fight itself is a duel. Reward: Hierarch's regalia; the Descent opens. Directive
**Kill the Ship** (`d13_cleared` 120043). Entrance: the torn bow of the ship in the Crown's crater (map-2 cell
(104, 46), concept/map2/design.py; see "Outdoor entrance").

![plan](plan.png)

## Purpose and size

- **Size class L**, map 2's first big dungeon and the last one before the finale. Target 75-120 minutes.
- <!-- stats -->
65 rooms (6 secret), 83 links; footprint 11,136 × 7,424 units; floor area 87.7 million square units; floor heights -2304, -1536, -768, 0.
<!-- /stats -->
- **Three decks stacked round one atrium:** the Hull Deck (0), the Organ Deck (-768), the Keel Deck (-1536); the
  Descent falls on to -2304 under the ship. Each deck room ends 64 under the floor of the deck above, so the decks
  stack in plan; the stairs, the Sinew Lift, the Bio-forge, the Shell Crack and the atrium have nothing over them.
- **The shape:** the ship lies west to east, its bow torn open where it struck. Every deck is a ring of rooms round the
  reactor atrium (an octagon 2,432 across and 2,816 tall); four galleries on each deck look into it (the six
  balconies on decks 1 and 2, the two throne irises and the two sealed doors on deck 3). The party sees the Hierarch
  on his throne from the first gallery and reaches him only at the bottom.
  H-113 (lane DT): each balcony's opening has an unseen wall (16 inside the gallery, 464 high), so no jump from a
  balcony reaches the atrium; sight lines, picks and missiles pass it.
- **Vertical moments:** the first balcony over the reactor (1,536 down); the Shell Crack open to the eclipsed sky; the
  two-deck Bio-forge; the Spawning Vats' sphincter that drops the party into the Brood Pit; the Descent ramp out of the
  ship's broken keel into raw rock.
- **Loops:** each deck's ring; Gut Stair (NW, deck 1 → 2) and Sinew Stair (SE, deck 1 → 2) close a figure eight
  through the pumps; deck 2 → 3 by the Keel Stair (SW) or the Vats' drop; the Sinew Lift (Brood Pit → Lancer
  Barracks) is the shortcut back to the entrance from the reactor deck.
- **Secrets (6):** Brood-Keeper's Cell, Trophy Vault, Marrow Sac, Ballast Cache, Hierarch's Cache, Shed Skin Store.
- **No softlock:** the drop lands in the Brood Pit, which leaves by the Ballast Gut, the South Keel and the lift.

### Against the Supreme Temple of Baa and the MM6 Hive

Measured from `assets_dev/worlds/mm6/maps/hive.blv` with `tools/mm_export/map_export.py`'s `parse_blv_file` (floor area: the
non-portal floor faces, facet type 3, per sector, as K3 measured Baa):

| | Baa (6t6) | MM6 Hive (`hive.blv`) | Hive-Ship (plan) |
| --- | --- | --- | --- |
| Rooms and passages (sectors) | 66 | 81 (70 with floor faces) | 65 |
| Footprint | 14,688 × 11,136 | 17,184 × 25,274 | 11,136 × 7,424 |
| Floor heights | -1024 … 2048 | -2304 … 0 (it goes down) | -2304 … 0 |
| Total floor area | 48.4 M | 84.9 M | 87.7 M |
| Median room | 460 k | 258 k | 1.6 M (decks are big rooms) |

The room count matches Baa; the floor area matches the Hive itself, because three decks stack on a footprint smaller
than Baa's. Like the Hive, it goes down from the entrance to the boss. If a play run shows empty decks, the cheapest
cut is the Keel Deck's north half (Spore Hold, Nerve Keel, Shed Skin Store: 4.6 M) and the four north/south arteries
(deck 2) as plain walls, about 10 M in all.

## The decks

| Deck | Rooms | Floor | What it is |
| --- | --- | --- | --- |
| Deck 1, the Hull Deck | 1-25 | 0 | The shell and the crew: the Breach, the Bow Hall, crew and Lancer barracks, the north and south hull walks, the Shell Crack open to the sky, the Navigator's Eye, **Conduit Root I** (north), the dead engines at the stern, the Trophy Hold; the first balconies over the reactor |
| Deck 2, the Organ Deck | 26-47 | -768 | The ship's living machinery: the ichor pumps, the **Black Ichor Pool** in the Ichor Bladder, the Nursery and Spawning Vats, the **Feeding Font**, the two-deck Bio-forge, the Arming Bay, the Bile Press, **Conduit Root II** (south, under the Trophy Hold) |
| Deck 3, the Keel Deck | 47-65 | -1536 (the Descent -2304) | The keel and the reactor: the two throne irises, **the Reactor Heart** (the Hierarch), the Regalia Vault, the Reactor Root and the Descent, the brood holds with **Conduit Roots III** (the Spore Hold, north-west) **and IV** (the Incubator Hold, south-east), the Sinew Lift |

### The flow (MM style)

1. Through the Breach into the Bow Hall; east along the West Spine to the West Gallery: the first look down into the
   Reactor Heart. Text (step plate, once): "Far below, the reactor burns in a cage of horn. Before it, on a throne of
   chitin, the Hierarch. Cables run from his spine down through the walls, into the ship's roots."
2. North through the Crew Warrens and the North Hull Walk to the North Gallery and the Shell Crack; **Conduit Root I**
   off the Crack. Its death: "A throne conduit tears loose. The Hierarch's cables flicker. (1 of 4)".
3. East along the hull to the stern engines, south and down the Sinew Stair to the Organ Deck; through the Arming Bay
   and the Bile Press to **Conduit Root II** under the Trophy Hold (2 of 4).
4. West and down the Keel Stair to the West Keel; through the Ballast Gut to **Conduit Root III** in the Spore Hold
   (3 of 4); back through the Brood Pit and along the South Keel to **Conduit Root IV** in the Incubator Hold (4 of 4).
   The fourth death drops the Hierarch's shield and opens both throne irises at once (text: "The last conduit dies.
   Deep in the keel, the throne irises unclench."). The South Throne Iris is next door: the duel.
5. The Hierarch dies: the Regalia Vault opens. The reactor's cage unclenches; the party breaks the reactor: the
   cinematic, the Reactor Root tears open, the Descent leads down to D14. The Sinew Lift takes a party back up to the
   Lancer Barracks next to the Bow Hall.

The west half of decks 1 and 2 (Gut Stair, pumps, Bladder, Nursery, Font, Spawning Vats) and the Keel Deck's holds are
optional side loops with the pool, the font, casks, chests and the secrets.

## Themes

The concept asks for the MM6 Hive's own materials. Hesper's `hh_*` faces were painted from the Hive's x4 masters
(`hvwl3`, `hvflore`, `hvtrim*`), so the plan uses them (open question below). Kit (`maps/kit.py`): `hive_bays`
(chitin piers, framed flesh panels, girder frieze) in every `hull`, `corridor` and `gallery` room, `rib_vault` over the
halls; no texture over 45 % of a room's walls (KD's rule); stair risers count as wall, so the three stairs alternate
calm and busy flesh panels between ribs.

| Theme | Wall | Bands and ends | Floor | Ceiling | Door/reveal |
| --- | --- | --- | --- | --- | --- |
| `shell` | `hh_basraw` (the meteor's rock) | band 160 `hh_lavacrt` (fused by the impact); the hull's layers as panels: `hh_chitpan` over `hh_fleshwl` | `hh_lavacrt` / `hh_basraw` | `hh_basraw`; the Crack's tear `sky: true` | exit only / `hh_horn` |
| `hull` | `hh_chitpan` | hive_bays with `hh_fleshcm` panels, band 128 `hh_basblk`; ends 64 `hh_chitgir` | `hh_chitfl` | `hh_chitpan` between `hh_chitgir` ribs | `hh_iris` / `hh_chitgir` |
| `corridor` | `hh_fleshwl` panels framed by `hh_chitgir` (the MM6 Hive corridor) | piers `hh_chitpan`, band 96 `hh_basblk` | `hh_fleshfl` | `hh_skin` between `hh_bone` ribs every 256 | `hh_iris` / `hh_chitgir` |
| `gallery` | `hh_chitpan` | parapets and sills `hh_chitgir`; band 96 `hh_basblk` | `hh_chitfl` | `hh_skin` | `hh_iris` / `hh_chitgir` |
| `organ` | `hh_skin` | band 160 `hh_fleshwl`; ends 64 `hh_horn` (pipe collars) | `hh_fleshfl` | `hh_fleshcm` | `hh_iris` / `hh_bone` |
| `vat` | `hh_fleshcm` | band 128 `hh_chitpan` (vat rims) | `hh_fleshfl`; vats `hh_ichor` | `hh_skin` | `hh_iris` / `hh_chitgir` |
| `forge` | `hh_wariron` | band 128 `hh_basblk`; ends 64 `hh_chitgir` | `hh_grate` (glows) / `hh_chitfl` | `hh_chitpan` | `hh_iris` / `hh_wariron` |
| `keel` | `hh_chitpan` with `hh_chitgir` keel ribs floor to ceiling every 256 | band 128 `hh_basraw` | `hh_chitfl` | `hh_chitpan` | `hh_iris` / `hh_chitgir` |
| `vault` | `hh_chitpan` | band 96 `hh_basblk`; `hh_bone` stands | `hh_obsflr` | `hh_skin` | `hh_iris` / `hh_chitgir` |
| `reactor` | tiered arcades: `hh_chitpan` piers, `hh_fleshwl` arch infill, `hh_horn` ribs up to the roof | band 192 `hh_basblk` round the pits | walk `hh_chitfl`, dais `hh_obsflr`, pits `hh_ichor` | `hh_fleshwl` between `hh_horn` ribs; the tear `sky: true` | the irises `hh_iris` (512, `fit`) |

Liquids (art/liquids_hesper.yml): `hh_ichor` (the pits, vats, channels: 10 Fire every 2 s to the party; the Kreegan
are fire-immune), `hh_bile` (Digestion Sac: 10 Body every 2 s), `hh_tar` (Ballast Gut: 12 Body every 2 s), the black
ichor of the pool. Mist (docs/MIST.md): a low red mist over the atrium's pits, green over the Digestion Sac.
The atrium and the Shell Crack need `open_sky` in the map's `atmosphere.yml` (as the Hall's Brood Court).

## Rooms

<!-- rooms -->
| # | Id | Name | Outline (units) | Floor | Ceiling | Theme | In it |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `room:breach` | The Shell Breach | 960 × 1536 | 0 | 640 | shell | Arrival; exit in the west wall to the crater. The torn bow: meteor rock outside, the hull's chitin layers peeled back like bark round the hole (horn spikes along the tear). 2 Lancer guards (HH Lancer B, placed, group 40). 2 fire bowls by the exit (600, orange). Lava-crust floor where the impact fused the rock (hh_lavacrt, glows). |
| 2 | `room:bow` | Bow Hall | 1248 × 1920 | 0 | 640 | hull | The first Hive room: chitin bays framing calm flesh panels, girder frieze, a rib vault (rise 128). 1 Lancer pack (slot 1), 1 Overseer (HH Kreegan C, placed). Iris doors north and south. 4 fire bowls (600) on pier brackets. Step plate at the east door: "The ship is alive. It breathes through its walls." |
| 3 | `room:spine_w` | West Spine | 1696 × 384 | 0 | 384 | corridor | MM6 Hive corridor: flesh panels framed by girders, iris at each end. 1 Harrower pack (slot 3). 2 glow sacs (450). |
| 4 | `room:gal_w1` | West Gallery | 448 × 960 | 0 | 512 | gallery | Painting d13_b side: the first view. Balcony (parapet 128) over the atrium at 0 (opening 512 wide in the atrium's west side). Step plate (once): the Hierarch's line and the four conduits (boss step 1). 1 fire bowl (500). |
| 5 | `room:warrens_n` | Crew Warrens | 1248 × 1376 | 0 | 448 | hull | Kreegan barracks: sleeping niches cut into the chitin (alcove bays 192 deep, 1 m off the floor). 2 Kreegan packs (HH Kreegan B/C, placed, group 41), 1 Lancer pack (slot 1). War Coffer (treasure 6). 3 fire bowls (500). |
| 6 | `room:cells` | Brood-Keeper's Cell *(secret)* | 704 × 704 | 0 | 320 | vault | Secret. Ichor cask (Luck, pale white). Hoard Gizzard (treasure 6, 3 items, 4,000 gold). 1 glow sac (400). |
| 7 | `room:walk_nw` | North Hull Walk, west | 2912 × 320 | 0 | 384 | corridor | Painting d13_d (the Hive corridor). Flesh panels in girder frames, a rib every 256. The Gut Stair goes down from its south wall. 1 Lancer pack (slot 1). 3 glow sacs (450). |
| 8 | `room:gal_n1` | North Gallery | 960 × 1120 | 0 | 512 | gallery | A cross hall: balcony over the atrium in its south wall (512 wide, parapet 128), the Shell Crack's door in its north wall, the two north walks either side. 1 Harrower pack (slot 3). 2 fire bowls (500). |
| 9 | `room:crack` | The Shell Crack | 2560 × 1440 | 0 | 1536 | shell | Painting d13_e. Where the shell split on impact: a tall hall whose roof is torn open to the eclipsed sky over rect(-768, 3008, 768, 3840) (`sky: true`, atmosphere `open_sky`); the hull's layers show in section in the walls (basalt shell, chitin, flesh). Rubble mounds (platforms rise 64-128). 2 Harrower packs (slot 3) drop from the tear (they are winged), 1 Overseer. Ichor seeps down the north wall (liquid wall panel, light 600, [235, 52, 36]). Light: the sky and the seep. |
| 10 | `room:nav` | Navigator's Eye | 1248 × 928 | 0 | 512 | vault | The ship's steering organ: a great dead eye in a horn frame on the west wall (membrane picture), a nerve lectern before it (dressing). 1 Noble (HH Noble A, placed, group 42). Ichor cask (Intellect, ember orange). Hoard Gizzard (treasure 6). Light: the eye's dim glow (500, [255, 120, 60], pulse 0.2). |
| 11 | `room:conduit_n` | Conduit Root I | 1248 × 928 | 0 | 768 | organ | Throne Conduit I (HH Throne Conduit B, group 91) rooted in the floor at the centre, its cable running down through the hull towards the reactor (a horn-sheathed trunk into the floor). Guard (group 43): 1 Court Noble (HH Noble C) and 2 Lancers C. Reactor-green light from the conduit (700, [120, 255, 90], pulse 0.8), off when it dies. |
| 12 | `room:walk_ne` | North Hull Walk, east | 2912 × 320 | 0 | 384 | corridor | As the west walk. 1 Lancer pack (slot 1). 3 glow sacs (450). |
| 13 | `room:vent_n` | North Vent Hall | 1248 × 1376 | 0 | 448 | forge | Exhaust vents of the dead engines: ember grates in the floor (hh_grate, glows), horn pistons frozen mid-stroke (dressing). 1 Pyre-Gog pack (HH Pyre-Gog C, placed, group 44). Breach Cache (treasure 6). |
| 14 | `room:stern` | Stern Engine Hall | 1248 × 1920 | 0 | 640 | forge | The ship's drive: two organic engine bulbs (platforms 8-gon r 256, rise 160, scorched iron and flesh) either side of the middle. 1 Lancer pack (slot 1), 1 Overseer. 4 fire bowls (600) and the bulbs' furnace mouths (2, 500, [255, 110, 40]). |
| 15 | `room:spine_e` | East Spine | 1696 × 384 | 0 | 384 | corridor | As the West Spine. 1 Harrower pack (slot 3). 2 glow sacs (450). |
| 16 | `room:gal_e1` | East Gallery | 448 × 960 | 0 | 512 | gallery | Balcony over the atrium (parapet 128). 1 fire bowl (500). |
| 17 | `room:vent_s` | South Vent Hall | 1248 × 1376 | 0 | 448 | forge | As the North Vent Hall. 1 Lancer pack (slot 1). Hoard Gizzard (treasure 6). |
| 18 | `room:walk_se` | South Hull Walk, east | 2912 × 320 | 0 | 384 | corridor | As the north walks; the Sinew Stair goes down from its north wall. 1 Harrower pack (slot 3). 3 glow sacs. |
| 19 | `room:gal_s1` | South Gallery | 960 × 1120 | 0 | 512 | gallery | Cross hall: balcony over the atrium in its north wall, the Trophy Hold's door south. 1 Lancer pack (slot 1). 2 fire bowls (500). |
| 20 | `room:walk_sw` | South Hull Walk, west | 2912 × 320 | 0 | 384 | corridor | As the north walks. 1 Lancer pack (slot 1). 3 glow sacs. |
| 21 | `room:warrens_s` | Lancer Barracks | 1248 × 1376 | 0 | 448 | hull | Lance racks along the walls (dressing). 2 Lancer packs (HH Lancer B, placed, group 45). Ichor cask (Might, blood red). War Coffer (treasure 6). The Sinew Lift's upper iris in the west wall (gate, opened by the lever at its foot). 3 fire bowls (500). |
| 22 | `room:trophy` | Trophy Hold | 2560 × 1184 | 0 | 640 | vault | Plunder of eaten worlds hung from rib beams (dressing: banners, skulls, an Ancient hull plate). 1 Noble pack (HH Noble B, placed, group 46), 1 Pit Lord (HH Pit Lord B). Spoils Cage and War Coffer (treasure 6). 4 fire bowls (600). |
| 23 | `room:trophy_vault` | Trophy Vault *(secret)* | 800 × 672 | 0 | 448 | vault | Secret. Ichor cask (Accuracy, cold blue). Hoard Gizzard (treasure 6, 3 items, 5,000 gold). |
| 24 | `room:gut_stair` | Gut Stair | 384 × 1536 | 0 → -768 (s) | 320 | corridor | 24 steps of 32 down to the south (0 → -768); ceiling slopes with it to -448. Ribbed flesh tube, girder every 256. 1 Brood pack (slot 2) on the landing. Stair risers count as wall in the share check: alternate calm/busy flesh panels between the ribs. |
| 25 | `room:sinew_stair` | Sinew Stair | 384 × 1536 | 0 → -768 (n) | 320 | corridor | 24 steps of 32 down to the north (0 → -768). As the Gut Stair. 1 Harrower pack (slot 3). |
| 26 | `room:pumps_w` | West Ichor Pumps | 1696 × 896 | -768 | -128 | organ | Twin heart-pumps (platforms 8-gon r 192, rise 256, flesh with chitin bands) beating ichor through horn pipes along the ceiling. 1 Brood pack (slot 2), 2 Bile Bloats (HH Bile Bloat C, placed). Light: two ichor sight-tubes on the walls (liquid wall panels, 2 × 450, [235, 52, 36], pulse 1.0). |
| 27 | `room:gal_w2` | West Pump Gallery | 448 × 960 | -768 | -128 | gallery | Balcony over the atrium at -768 (parapet 128). 1 glow sac (450). |
| 28 | `room:bladder` | The Ichor Bladder | 1248 × 1920 | -768 | -128 | organ | The Black Ichor Pool: sunken level 12-gon r 384 at (-4080, 0), floor -832, black ichor (liquid), rim deco `x_pool_black`; click: `Hesper.blackIchorPool()` (Hive Sight + a brood wave). Flesh walls stretched thin over the ichor sacs behind them. 2 Bile Bloats (placed). Light: the pool's sickly glow (height -800, 900, [120, 200, 60], pulse 0.15) and 2 glow sacs. |
| 29 | `room:nursery` | Nursery Vats | 1248 × 1376 | -768 | -128 | vat | Rows of ichor vats (sunken levels 256 × 256 at -832, hh_ichor) with embryos (dressing). 4 egg clusters (HH Egg Cluster A, hatch 2 Brood each when the party enters, group 50), 1 Brood Mother (HH Brood D). Hoard Gizzard (treasure 6). Light: the vats (4 × 400, [235, 52, 36]). |
| 30 | `room:artery_nw` | North Artery, west | 2912 × 320 | -768 | -128 | corridor | A pulsing flesh tube under the north walk (floor ribs). 1 crawler pack (HH Crawler C, placed, group 51). 2 glow sacs. |
| 31 | `room:gal_n2` | North Pump Gallery | 960 × 1120 | -768 | -128 | gallery | Cross hall at -768: balcony over the atrium, the Feeding Font's door north. 1 Brood pack (slot 2). 1 glow sac. |
| 32 | `room:font` | The Feeding Font | 2560 × 1184 | -768 | -128 | organ | Under the Shell Crack. The hive font (K6 `hh_hive_fount`) on a stepped dais (platform 8-gon r 384 at (0, 3000), rise 64): `Hesper.FONTS.ship_fount`, an Ember Font (restores hit and spell points, cures Weak, once a day) with its own day counter, as the Hall's Brood Court fount. 2 Brood packs (slot 2) feed at it. Light: the font (700, [255, 90, 50], pulse 0.3). |
| 33 | `room:marrow_sac` | Marrow Sac *(secret)* | 1248 × 672 | -768 | -320 | vat | Secret (behind a soft flesh leaf in the Font's west wall). Hoard Gizzard (treasure 6, 4 items). Breach Cache (treasure 6). 1 glow sac (400). |
| 34 | `room:artery_ne` | North Artery, east | 2912 × 320 | -768 | -128 | corridor | As the west artery. 1 Brood pack (slot 2). 2 glow sacs. |
| 35 | `room:forge` | The Bio-forge | 1664 × 1504 | -768 | 640 | forge | Painting d13_c. Two decks tall (nothing above it): a flesh anvil-organ (platform rect(2304, 1056, 2880, 1472), rise 96) under a horn hammer on a sinew cable (mover, idle stroke), molten channels (sunken levels 128 wide at -832, hh_ichor) round it, half-grown Lancer carapaces on racks. 1 Bulwark (HH Bulwark C, placed, group 52) and 1 Lancer pack (slot 1). War Coffer (treasure 6). Lights: the channels (3 × 600, [255, 110, 40]) and the anvil's glow (800). |
| 36 | `room:gland_ne` | Digestion Sac | 1248 × 1376 | -768 | -128 | vat | An acid sac where the ship breaks down ore and meat: bile pool (sunken level rect(3712, 1248, 4448, 2112) at -832, hh_bile, 10 Body every 2 s), a flesh ledge round it. 2 Bile Bloats, 1 crawler pack. Light: the bile (2 × 600, [200, 230, 60]). |
| 37 | `room:pumps_e` | East Ichor Pumps | 1696 × 896 | -768 | -128 | organ | As the West Pumps. 1 Brood pack (slot 2). 2 Bile Bloats (placed). Lights as the west pumps. |
| 38 | `room:gal_e2` | East Pump Gallery | 448 × 960 | -768 | -128 | gallery | Balcony over the atrium at -768. 1 glow sac. |
| 39 | `room:arming` | Arming Bay | 1248 × 1920 | -768 | -128 | forge | Where Lancers are fitted: chitin cradles (dressing) and a lance rack. 2 Lancer packs (HH Lancer C, placed, group 53), 1 Noble (HH Noble B). Ichor cask (Accuracy, cold blue). Breach Cache (treasure 6). 4 fire bowls (500). |
| 40 | `room:press` | Bile Press | 1248 × 1376 | -768 | -128 | vat | Horn press-plates squeezing bile out of flesh (dressing). 1 crawler pack, 1 Brood pack (slot 2). Hoard Gizzard (treasure 6). Light: bile troughs (2 × 450, [200, 230, 60]). |
| 41 | `room:ballast_cache` | Ballast Cache *(secret)* | 704 × 704 | -768 | -384 | vault | Secret (soft leaf in the Press's east wall). Ichor cask (Speed, violet). Hoard Gizzard (treasure 6, 3 items). |
| 42 | `room:artery_se` | South Artery, east | 2912 × 320 | -768 | -128 | corridor | As the north arteries. 1 Brood pack (slot 2). 2 glow sacs. |
| 43 | `room:conduit_s` | Conduit Root II | 2560 × 1184 | -768 | -128 | organ | Throne Conduit II (HH Throne Conduit B, group 92) at (0, -3000), its cable trunk into the floor; nerve cords over the walls. Guard: 1 Court Noble (HH Noble C) and 1 Pit Lord (HH Pit Lord C), group 47. Three doors (the two south arteries, the South Pump Gallery). Reactor-green light (700, [120, 255, 90], pulse 0.8), off when it dies. |
| 44 | `room:gal_s2` | South Pump Gallery | 960 × 1120 | -768 | -128 | gallery | Balcony over the atrium at -768. 1 Brood pack (slot 2). 1 glow sac. |
| 45 | `room:artery_sw` | South Artery, west | 2912 × 320 | -768 | -128 | corridor | As the others; the Keel Stair goes down from its north wall. 1 crawler pack. 2 glow sacs. |
| 46 | `room:spawning` | Spawning Vats | 1248 × 1376 | -768 | -128 | vat | Ichor vats as the Nursery; a sphincter in the floor (8-gon r 160 at (-4080, -1680)) opens when the party steps on its rim and drops it to the Brood Pit (one way, 768, no damage). 3 egg clusters (group 54), 1 Brood pack. Light: the vats (3 × 400). |
| 47 | `room:keel_stair` | Keel Stair | 384 × 1536 | -768 → -1536 (n) | -384 | corridor | 24 steps of 32 down to the north (-768 → -1536). Ribs every 256, a girder at each landing. 1 Brood pack. |
| 48 | `room:keel_mid` | West Keel | 1696 × 896 | -1536 | -832 | keel | The keel girders in section: chitin ribs 256 apart from floor to ceiling. 1 Pit Lord (HH Pit Lord C, placed, group 55) and 2 Lancers C guard the throne iris. 2 fire bowls (500). |
| 49 | `room:approach_w` | West Throne Iris | 448 × 960 | -1536 | -832 | gallery | The way into the atrium: the great iris (hh_iris, 512 wide) in its east wall, shut until all four Throne Conduits are dead. Painting d13_a's camera stands in its doorway. 2 horn fire bowls (600). |
| 50 | `room:atrium` | The Reactor Heart **(boss)** | 2432 × 2432 | -1536 | 1280 | reactor | Painting d13_a (the concept painting). The ship's core, three decks tall: tiered chitin arcades up its walls with the six balconies (0 and -768 on W, N, E, S), a ragged tear in the shell over its north-east roof (sky face, ngon r 384 at (420, 420) at 1280). Floor: ichor pits (sunken, -1600, hh_ichor, 10 Fire every 2 s) inside a perimeter walk 256 wide; four causeways (W, E, S, N, 320 wide, spiked chitin parapets 96) to the central dais (8-gon r 640, rise 64, hh_obsflr). On the dais: the reactor (destructible, a molten orb 768 across in a cage of horn ribs, hh_horn; light 2000, [255, 140, 50], pulse 0.25) at (192, 0); the Hierarch's throne at (-352, 0) facing west; no conduit is left in the room (H-74): the throne's four cable sockets glow green while their conduits live and go dark one by one. The Hierarch (HH Hierarch, group 90, leash 640 to the dais). 4 horn fire bowls on the perimeter walk (700). |
| 51 | `room:regalia` | Regalia Vault | 960 × 1120 | -1536 | -832 | vault | Sealed until the Hierarch dies (the iris in the atrium's north wall). The Hierarch's court plunder on bone stands. Ichor cask (Personality, sulphur yellow). War Coffer (treasure 6, 4 items, 10,000 gold), Spoils Cage (treasure 6). 2 fire bowls (500). |
| 52 | `room:hierarch_cache` | Hierarch's Cache *(secret)* | 704 × 608 | -1536 | -1024 | vault | Secret (a chitin leaf in the Regalia Vault's east wall). Hoard Gizzard (treasure 6, 4 items). 1 glow sac. |
| 53 | `room:reactor_root` | Reactor Root | 448 × 960 | -1536 | -832 | keel | Sealed until the reactor is destroyed: the iris in the atrium's east wall tears open with it. Burst cable trunks (dressing), ichor dripping (light 450). |
| 54 | `room:descent` | The Descent | 1696 × 640 | -1536 → -2304 (e) | -832 | shell | Ramp down to the east (-1536 → -2304) through the split keel into the planet's crust: the ship's floor gives way to raw basalt. Lava cracks in the floor (hh_lavacrt, glows). |
| 55 | `room:descent_mouth` | Descent Mouth | 992 × 1152 | -2304 | -1600 | shell | Raw rock under the ship. The transition to D14 The Brood Throne (`hh_d14.blv`) in its east wall: a root-choked shaft mouth ("The Descent. The roots go down to the core."). Light: lava cracks (2 × 500). |
| 56 | `room:approach_s` | South Throne Iris | 960 × 1120 | -1536 | -832 | gallery | The second iris into the atrium (north wall), shut until all four conduits are dead. 2 horn fire bowls (600). |
| 57 | `room:keel_w` | South Keel, west | 2912 × 320 | -1536 | -832 | keel | Keel corridor. 1 Brood pack (slot 2). 2 glow sacs. |
| 58 | `room:keel_e` | South Keel, east | 2912 × 320 | -1536 | -832 | keel | Keel corridor. 1 Harrower pack (slot 3). 2 glow sacs. |
| 59 | `room:incubator` | Incubator Hold (Conduit Root IV) | 1248 × 1376 | -1536 | -832 | vat | Warm dark hold of sealed pods (dressing). Throne Conduit IV (HH Throne Conduit B, group 94) at (4080, -1680), its cable trunk into the keel wall towards the atrium (conduit 512 high under the 704 ceiling). Guard: 3 egg clusters (group 56) and 1 Brood Mother (HH Brood D). Hoard Gizzard (treasure 6). Light: the conduit's green (600, [120, 255, 90], pulse 0.8, off when it dies) and the pods' glow (2 × 400, [190, 210, 70]). |
| 60 | `room:brood_pit` | Brood Pit | 1248 × 1376 | -1536 | -832 | vat | Where the Spawning Vats' sphincter drops: a flesh floor littered with shells. 2 Brood packs (placed, group 57). The Sinew Lift's lower door in the west wall and its lever (switch beside it). 1 glow sac. |
| 61 | `room:ballast` | Ballast Gut | 1248 × 1920 | -1536 | -832 | vat | The ship's bottom gut, half full of tar-black sludge (sunken level rect(-4448, -704, -3712, 704) at -1600, hh_tar, 12 Body every 2 s), a flesh ledge round it. 2 Bile Bloats, 1 crawler pack. 2 glow sacs. |
| 62 | `room:spore_hold` | Spore Hold (Conduit Root III) | 1248 × 1376 | -1536 | -832 | vat | Spore pods on the ceiling (dressing), a membrane floor. Throne Conduit III (HH Throne Conduit B, group 93) at (-4080, 1680), its trunk into the floor. Guard: 1 Court Noble (HH Noble C) and 2 crawler packs (group 58). Light: the conduit's green (600, pulse 0.8, off when it dies) and 1 glow sac. |
| 63 | `room:shed_store` | Shed Skin Store *(secret)* | 704 × 704 | -1536 | -1024 | vault | Secret (a skin leaf in the Spore Hold's west wall). Ichor cask (Endurance, sickly green). Hoard Gizzard (treasure 6, 3 items). |
| 64 | `room:keel_n` | Nerve Keel | 2912 × 320 | -1536 | -832 | keel | Dead-end keel corridor of exposed nerve cords; the Hierarch's spine cables pass here into the Regalia Vault's wall. 1 Harrower pack (slot 3). Hoard Gizzard (treasure 6). 2 glow sacs. |
| 65 | `room:lift` | Sinew Lift | 704 × 896 | -1536 | 256 | organ | A muscle-driven platform (mover rect(-5376, -2144, -4800, -1376), travel 1536 up) in a flesh shaft from the Keel Deck to the Hull Deck. Doors: the Brood Pit (deck 3, open) and the Lancer Barracks (deck 1, iris gate). The lever in the Brood Pit sends it up and opens the barracks iris: the way back to the entrance from the reactor deck. Light: 2 glow sacs. |
<!-- /rooms -->

### Outlines

<!-- outlines -->
| # | Outline points (x, y), counter-clockwise, or the build call |
| ---: | --- |
| 1 | `[[-5696, -512], [-5120, -768], [-4736, -512], [-4736, 512], [-5120, 768], [-5696, 512]]` |
| 2 | `[[-4704, -960], [-3456, -960], [-3456, 960], [-4704, 960]]` |
| 3 | `[[-3424, -192], [-1728, -192], [-1728, 192], [-3424, 192]]` |
| 4 | `[[-1696, -480], [-1248, -480], [-1248, 480], [-1696, 480]]` |
| 5 | `[[-4704, 992], [-3456, 992], [-3456, 2368], [-4704, 2368]]` |
| 6 | `[[-5440, 1248], [-4736, 1248], [-4736, 1952], [-5440, 1952]]` |
| 7 | `[[-3424, 2048], [-512, 2048], [-512, 2368], [-3424, 2368]]` |
| 8 | `[[-480, 1248], [480, 1248], [480, 2368], [-480, 2368]]` |
| 9 | `[[-1280, 2400], [1280, 2400], [1280, 3840], [-1280, 3840]]` |
| 10 | `[[-2560, 2656], [-1312, 2656], [-1312, 3584], [-2560, 3584]]` |
| 11 | `[[1312, 2656], [2560, 2656], [2560, 3584], [1312, 3584]]` |
| 12 | `[[512, 2048], [3424, 2048], [3424, 2368], [512, 2368]]` |
| 13 | `[[3456, 992], [4704, 992], [4704, 2368], [3456, 2368]]` |
| 14 | `[[3456, -960], [4704, -960], [4704, 960], [3456, 960]]` |
| 15 | `[[1728, -192], [3424, -192], [3424, 192], [1728, 192]]` |
| 16 | `[[1248, -480], [1696, -480], [1696, 480], [1248, 480]]` |
| 17 | `[[3456, -2368], [4704, -2368], [4704, -992], [3456, -992]]` |
| 18 | `[[512, -2368], [3424, -2368], [3424, -2048], [512, -2048]]` |
| 19 | `[[-480, -2368], [480, -2368], [480, -1248], [-480, -1248]]` |
| 20 | `[[-3424, -2368], [-512, -2368], [-512, -2048], [-3424, -2048]]` |
| 21 | `[[-4704, -2368], [-3456, -2368], [-3456, -992], [-4704, -992]]` |
| 22 | `[[-1280, -3584], [1280, -3584], [1280, -2400], [-1280, -2400]]` |
| 23 | `[[1312, -3328], [2112, -3328], [2112, -2656], [1312, -2656]]` |
| 24 | `[[-2976, 480], [-2592, 480], [-2592, 2016], [-2976, 2016]]` |
| 25 | `[[2592, -2016], [2976, -2016], [2976, -480], [2592, -480]]` |
| 26 | `[[-3424, -448], [-1728, -448], [-1728, 448], [-3424, 448]]` |
| 27 | `[[-1696, -480], [-1248, -480], [-1248, 480], [-1696, 480]]` |
| 28 | `[[-4704, -960], [-3456, -960], [-3456, 960], [-4704, 960]]` |
| 29 | `[[-4704, 992], [-3456, 992], [-3456, 2368], [-4704, 2368]]` |
| 30 | `[[-3424, 2048], [-512, 2048], [-512, 2368], [-3424, 2368]]` |
| 31 | `[[-480, 1248], [480, 1248], [480, 2368], [-480, 2368]]` |
| 32 | `[[-1280, 2400], [1280, 2400], [1280, 3584], [-1280, 3584]]` |
| 33 | `[[-2560, 2656], [-1312, 2656], [-1312, 3328], [-2560, 3328]]` |
| 34 | `[[512, 2048], [3424, 2048], [3424, 2368], [512, 2368]]` |
| 35 | `[[1760, 512], [3424, 512], [3424, 2016], [1760, 2016]]` |
| 36 | `[[3456, 992], [4704, 992], [4704, 2368], [3456, 2368]]` |
| 37 | `[[1728, -448], [3424, -448], [3424, 448], [1728, 448]]` |
| 38 | `[[1248, -480], [1696, -480], [1696, 480], [1248, 480]]` |
| 39 | `[[3456, -960], [4704, -960], [4704, 960], [3456, 960]]` |
| 40 | `[[3456, -2368], [4704, -2368], [4704, -992], [3456, -992]]` |
| 41 | `[[4736, -2112], [5440, -2112], [5440, -1408], [4736, -1408]]` |
| 42 | `[[512, -2368], [3424, -2368], [3424, -2048], [512, -2048]]` |
| 43 | `[[-1280, -3584], [1280, -3584], [1280, -2400], [-1280, -2400]]` |
| 44 | `[[-480, -2368], [480, -2368], [480, -1248], [-480, -1248]]` |
| 45 | `[[-3424, -2368], [-512, -2368], [-512, -2048], [-3424, -2048]]` |
| 46 | `[[-4704, -2368], [-3456, -2368], [-3456, -992], [-4704, -992]]` |
| 47 | `[[-2976, -2016], [-2592, -2016], [-2592, -480], [-2976, -480]]` |
| 48 | `[[-3424, -448], [-1728, -448], [-1728, 448], [-3424, 448]]` |
| 49 | `[[-1696, -480], [-1248, -480], [-1248, 480], [-1696, 480]]` |
| 50 | `[[-504, 1216], [-1216, 504], [-1216, -504], [-504, -1216], [504, -1216], [1216, -504], [1216, 504], [504, 1216]]` |
| 51 | `[[-480, 1248], [480, 1248], [480, 2368], [-480, 2368]]` |
| 52 | `[[512, 1504], [1216, 1504], [1216, 2112], [512, 2112]]` |
| 53 | `[[1248, -480], [1696, -480], [1696, 480], [1248, 480]]` |
| 54 | `[[1728, -320], [3424, -320], [3424, 320], [1728, 320]]` |
| 55 | `[[3456, -576], [4448, -576], [4448, 576], [3456, 576]]` |
| 56 | `[[-480, -2368], [480, -2368], [480, -1248], [-480, -1248]]` |
| 57 | `[[-3424, -2368], [-512, -2368], [-512, -2048], [-3424, -2048]]` |
| 58 | `[[512, -2368], [3424, -2368], [3424, -2048], [512, -2048]]` |
| 59 | `[[3456, -2368], [4704, -2368], [4704, -992], [3456, -992]]` |
| 60 | `[[-4704, -2368], [-3456, -2368], [-3456, -992], [-4704, -992]]` |
| 61 | `[[-4704, -960], [-3456, -960], [-3456, 960], [-4704, 960]]` |
| 62 | `[[-4704, 992], [-3456, 992], [-3456, 2368], [-4704, 2368]]` |
| 63 | `[[-5440, 1248], [-4736, 1248], [-4736, 1952], [-5440, 1952]]` |
| 64 | `[[-3424, 2048], [-512, 2048], [-512, 2368], [-3424, 2368]]` |
| 65 | `[[-5440, -2208], [-4736, -2208], [-4736, -1312], [-5440, -1312]]` |
<!-- /outlines -->

## Connections

<!-- links -->
| From | To | Kind | Width | Where (x, y) | Note |
| --- | --- | --- | ---: | --- | --- |
| 1 The Shell Breach | 2 Bow Hall | opening **critical** | 384 | -4720, 0 |  |
| 2 Bow Hall | 3 West Spine | iris door | 256 | -3440, 0 |  |
| 3 West Spine | 4 West Gallery | iris door | 256 | -1712, 0 |  |
| 4 West Gallery | 50 The Reactor Heart | opening | 512 | -1232, 0 | Balcony, sill 0 + parapet 128 (atrium floor 1536 below). |
| 2 Bow Hall | 5 Crew Warrens | iris door **critical** | 256 | -4080, 976 |  |
| 5 Crew Warrens | 6 Brood-Keeper's Cell | secret door | 192 | -4720, 1600 | Chitin leaf; perception 20. |
| 5 Crew Warrens | 7 North Hull Walk, west | iris door **critical** | 256 | -3440, 2208 |  |
| 7 North Hull Walk, west | 8 North Gallery | opening **critical** | 256 | -496, 2208 |  |
| 8 North Gallery | 50 The Reactor Heart | opening | 512 | 0, 1232 | Balcony at 0. |
| 8 North Gallery | 9 The Shell Crack | opening **critical** | 384 | 0, 2384 |  |
| 9 The Shell Crack | 10 Navigator's Eye | iris door | 256 | -1296, 3120 |  |
| 9 The Shell Crack | 11 Conduit Root I | iris door **critical** | 256 | 1296, 3120 |  |
| 12 North Hull Walk, east | 11 Conduit Root I | iris door **critical** | 256 | 1936, 2512 |  |
| 8 North Gallery | 12 North Hull Walk, east | opening | 256 | 496, 2208 |  |
| 12 North Hull Walk, east | 13 North Vent Hall | iris door **critical** | 256 | 3440, 2208 |  |
| 13 North Vent Hall | 14 Stern Engine Hall | opening **critical** | 384 | 4080, 976 |  |
| 14 Stern Engine Hall | 15 East Spine | iris door | 256 | 3440, 0 |  |
| 15 East Spine | 16 East Gallery | iris door | 256 | 1712, 0 |  |
| 16 East Gallery | 50 The Reactor Heart | opening | 512 | 1232, 0 | Balcony at 0. |
| 14 Stern Engine Hall | 17 South Vent Hall | opening **critical** | 384 | 4080, -976 |  |
| 17 South Vent Hall | 18 South Hull Walk, east | iris door **critical** | 256 | 3440, -2208 |  |
| 18 South Hull Walk, east | 19 South Gallery | opening | 256 | 496, -2208 |  |
| 19 South Gallery | 50 The Reactor Heart | opening | 512 | 0, -1232 | Balcony at 0. |
| 19 South Gallery | 22 Trophy Hold | iris door | 384 | 0, -2384 |  |
| 22 Trophy Hold | 23 Trophy Vault | secret door | 192 | 1296, -2992 | Behind a hanging Ancient hull plate; perception 20. |
| 19 South Gallery | 20 South Hull Walk, west | opening | 256 | -496, -2208 |  |
| 20 South Hull Walk, west | 21 Lancer Barracks | iris door | 256 | -3440, -2208 |  |
| 21 Lancer Barracks | 2 Bow Hall | iris door | 256 | -4080, -976 |  |
| 7 North Hull Walk, west | 24 Gut Stair | opening | 256 | -2784, 2032 | Top of the stair (0). |
| 18 South Hull Walk, east | 25 Sinew Stair | opening **critical** | 256 | 2784, -2032 | Top of the stair (0). |
| 24 Gut Stair | 26 West Ichor Pumps | opening | 256 | -2784, 464 | Foot of the stair (-768). |
| 25 Sinew Stair | 37 East Ichor Pumps | opening **critical** | 256 | 2784, -464 | Foot of the stair (-768). |
| 26 West Ichor Pumps | 27 West Pump Gallery | iris door | 256 | -1712, 0 |  |
| 27 West Pump Gallery | 50 The Reactor Heart | opening | 512 | -1232, 0 | Balcony at -768. |
| 26 West Ichor Pumps | 28 The Ichor Bladder | iris door | 256 | -3440, 0 |  |
| 28 The Ichor Bladder | 29 Nursery Vats | iris door | 256 | -4080, 976 |  |
| 28 The Ichor Bladder | 46 Spawning Vats | iris door | 256 | -4080, -976 |  |
| 29 Nursery Vats | 30 North Artery, west | iris door | 256 | -3440, 2208 |  |
| 30 North Artery, west | 31 North Pump Gallery | opening | 256 | -496, 2208 |  |
| 31 North Pump Gallery | 50 The Reactor Heart | opening | 512 | 0, 1232 | Balcony at -768. |
| 31 North Pump Gallery | 32 The Feeding Font | iris door | 384 | 0, 2384 |  |
| 32 The Feeding Font | 33 Marrow Sac | secret door | 192 | -1296, 2992 | Soft flesh leaf; perception 20. |
| 31 North Pump Gallery | 34 North Artery, east | opening | 256 | 496, 2208 |  |
| 34 North Artery, east | 35 The Bio-forge | iris door | 320 | 2592, 2032 |  |
| 34 North Artery, east | 36 Digestion Sac | iris door | 256 | 3440, 2208 |  |
| 35 The Bio-forge | 36 Digestion Sac | opening | 384 | 3440, 1504 |  |
| 35 The Bio-forge | 37 East Ichor Pumps | iris door | 320 | 2592, 480 |  |
| 37 East Ichor Pumps | 38 East Pump Gallery | iris door | 256 | 1712, 0 |  |
| 38 East Pump Gallery | 50 The Reactor Heart | opening | 512 | 1232, 0 | Balcony at -768. |
| 37 East Ichor Pumps | 39 Arming Bay | iris door **critical** | 256 | 3440, 0 |  |
| 36 Digestion Sac | 39 Arming Bay | iris door | 256 | 4080, 976 |  |
| 39 Arming Bay | 40 Bile Press | iris door **critical** | 256 | 4080, -976 |  |
| 40 Bile Press | 41 Ballast Cache | secret door | 192 | 4720, -1760 | Soft leaf; perception 20. |
| 40 Bile Press | 42 South Artery, east | iris door **critical** | 256 | 3440, -2208 |  |
| 42 South Artery, east | 43 Conduit Root II | iris door **critical** | 256 | 896, -2384 |  |
| 42 South Artery, east | 44 South Pump Gallery | opening | 256 | 496, -2208 |  |
| 44 South Pump Gallery | 50 The Reactor Heart | opening | 512 | 0, -1232 | Balcony at -768. |
| 44 South Pump Gallery | 43 Conduit Root II | iris door | 256 | 0, -2384 |  |
| 43 Conduit Root II | 45 South Artery, west | iris door **critical** | 256 | -896, -2384 |  |
| 44 South Pump Gallery | 45 South Artery, west | opening | 256 | -496, -2208 |  |
| 45 South Artery, west | 46 Spawning Vats | iris door | 256 | -3440, -2208 |  |
| 45 South Artery, west | 47 Keel Stair | opening **critical** | 256 | -2784, -2032 | Top of the stair (-768). |
| 46 Spawning Vats | 60 Brood Pit | hole in the floor (one way down) | 0 | -4080, -1680 | Sphincter 8-gon r 160 at (-4080, -1680); one way down. |
| 47 Keel Stair | 48 West Keel | opening **critical** | 256 | -2784, -464 | Foot of the stair (-1536). |
| 48 West Keel | 49 West Throne Iris | iris door | 256 | -1712, 0 |  |
| 49 West Throne Iris | 50 The Reactor Heart | gate (lever or event) | 512 | -1232, 0 | The West Throne Iris: opens on the fourth conduit's death (groups 91-94), with the south one. |
| 56 South Throne Iris | 50 The Reactor Heart | gate (lever or event) **critical** | 512 | 0, -1232 | The South Throne Iris: opens on the fourth conduit's death. |
| 50 The Reactor Heart | 51 Regalia Vault | sealed until the boss dies | 384 | 0, 1232 | Opens when the Hierarch (group 90) dies. |
| 51 Regalia Vault | 52 Hierarch's Cache | secret door | 192 | 496, 1808 | Chitin leaf; perception 25. |
| 50 The Reactor Heart | 53 Reactor Root | sealed until the boss dies **critical** | 512 | 1232, 0 | Torn open when the reactor is destroyed. |
| 53 Reactor Root | 54 The Descent | opening **critical** | 512 | 1712, 0 |  |
| 54 The Descent | 55 Descent Mouth | opening **critical** | 512 | 3440, 0 | Foot of the ramp (-2304). |
| 48 West Keel | 61 Ballast Gut | iris door **critical** | 256 | -3440, 0 |  |
| 61 Ballast Gut | 60 Brood Pit | iris door **critical** | 256 | -4080, -976 |  |
| 61 Ballast Gut | 62 Spore Hold (Conduit Root III) | iris door **critical** | 256 | -4080, 976 |  |
| 62 Spore Hold (Conduit Root III) | 63 Shed Skin Store | secret door | 192 | -4720, 1600 | Skin leaf; perception 20. |
| 62 Spore Hold (Conduit Root III) | 64 Nerve Keel | iris door | 256 | -3440, 2208 |  |
| 60 Brood Pit | 57 South Keel, west | iris door **critical** | 256 | -3440, -2208 |  |
| 57 South Keel, west | 56 South Throne Iris | opening **critical** | 256 | -496, -2208 |  |
| 56 South Throne Iris | 58 South Keel, east | opening **critical** | 256 | 496, -2208 |  |
| 58 South Keel, east | 59 Incubator Hold (Conduit Root IV) | iris door **critical** | 256 | 3440, -2208 |  |
| 60 Brood Pit | 65 Sinew Lift | opening | 384 | -4720, -1760 | Lift foot (-1536). |
| 65 Sinew Lift | 21 Lancer Barracks | gate (lever or event) | 384 | -4720, -1760 | Lift head (0): the barracks iris opens with the lever in the Brood Pit. |
<!-- /links -->

Graph (critical path in bold):

```
**1 Breach → 2 Bow → 5 Warrens → 7 N Walk W → 8 N Gallery → 9 Crack → 11 Conduit Root I → 12 N Walk E → 13 N Vent → 14 Stern → 17 S Vent → 18 S Walk E → 25 Sinew Stair ↓ 37 E Pumps → 39 Arming → 40 Press → 42 S Artery E → 43 Conduit Root II → 45 S Artery W → 47 Keel Stair ↓ 48 W Keel → 61 Ballast → 62 Spore Hold (Conduit III) → 61 → 60 Brood Pit → 57 S Keel W → 56 S Throne Iris → 58 S Keel E → 59 Incubator (Conduit IV) → 58 → 56 → [gate: 4 conduits] 50 Reactor Heart → (reactor) 53 Reactor Root → 54 Descent → 55 Descent Mouth → D14**
Deck 1: 2 ↔ 3 W Spine ↔ 4 W Gallery (balcony);  5 ↔ (secret) 6;  9 ↔ 10 Navigator's Eye;  8 ↔ 12;  14 ↔ 15 E Spine ↔ 16 E Gallery;  18 ↔ 19 S Gallery ↔ 20 S Walk W ↔ 21 Barracks ↔ 2;  19 ↔ 22 Trophy Hold ↔ (secret) 23;  7 ↔ 24 Gut Stair ↓ 26
Deck 2: 26 W Pumps ↔ 27 W Gallery, 28 Bladder (pool) ↔ 29 Nursery ↔ 30 N Artery W ↔ 31 N Gallery ↔ 32 Font ↔ (secret) 33;  31 ↔ 34 N Artery E ↔ 35 Bio-forge, 36 Digestion Sac;  35 ↔ 36, 37;  37 ↔ 38 E Gallery;  36 ↔ 39;  40 ↔ (secret) 41;  42 ↔ 44 S Gallery ↔ 43, 45;  45 ↔ 46 Spawning Vats ↔ 28;  46 ⇓ 60 Brood Pit
Deck 3: 48 ↔ 49 W Throne Iris [gate: 4 conduits] 50;  62 ↔ (secret) 63, 64 Nerve Keel;  50 (sealed) ↔ 51 Regalia ↔ (secret) 52;  60 ↔ 65 Sinew Lift ↔ [lever] 21 Barracks (deck 1)
```

## Monsters

Map slots (W): slot 1 `HH Lancer` tier 3, 2-3, weight 35 (the Hull Deck's garrison); slot 2 `HH Brood` tier 3, 3-5,
weight 40 (the Organ and Keel Decks); slot 3 `HH Harrower` tier 3, 1-2, weight 25 (the walks, the Crack, the keels).
Placed: Lancer and Kreegan guards (groups 40-45, 53), Nobles at the Navigator's Eye, the Trophy Hold, the Arming Bay
and Conduit Roots I-III, Pit Lords at the throne irises and Conduit Root II, the Bulwark in the Bio-forge, Pyre-Gogs in
the vents, Bile Bloats and crawlers in the organ rooms, egg clusters (D04's row) in the Nursery, Spawning Vats and
Incubator with two Brood Mothers (Brood D), the four Throne Conduits (groups 91-94), the Hierarch (group 90).

Rows (MAP2_CREATURES.md): `HH Lancer A-C`, `HH Harrower A-C`, `HH Noble A-C`, `HH Bulwark C`, `HH Throne Conduit B`,
`HH Hierarch`; map 1's `HH Kreegan`, `HH Brood`, `HH Crawler`, `HH Bile Bloat`, `HH Egg Cluster A`, `HH Pyre-Gog`,
`HH Pit Lord`. Levels (H-72): the Crown's tiers 90-125 (Lancer C 110, Harrower C 115, Noble A-C 95-120, Bulwark
115, Throne Conduit 110); the Hierarch 145, the top of the 125-145 boss band (the last boss before the finale).
Map 1's Brood and crawler rows are levels 50-85: maps.yml's LowerToEqual bolstering lifts them.

About 180 monsters when the map fills (about 32 spawn markers drawing some 90, about 70 placed, 10 egg clusters
hatching 20 Brood), the Hall's density per floor area (H-58: about 2 per million square units).

## The boss: the Hierarch, step by step

1. **The first look.** The West Gallery's step plate (once) gives the Hierarch's line (flow step 1) and sets
   `seen_hierarch`. From any of the six balconies the party can see him; he does not leave the dais (leash 640 round
   the throne: KD2's lesson from the Ossuary Tyrant, who charged out with his shield up and stood unkillable in the
   way). His shield shows on every hit from a balcony; the throne's four cable sockets glow green.
2. **The hunt (H-74).** The four conduits stand in remote rooms, one or two per deck: I (deck 1, off the Shell Crack),
   II (deck 2, under the Trophy Hold), III (deck 3, the Spore Hold, north-west) and IV (deck 3, the Incubator Hold,
   south-east). Each is a `HH Throne Conduit B` (stationary, no attack, 512 high) with its own guard. Each death
   (`evt:conduit_<k>_dead`, timer 2 s, once): shake 0.6 for 1 s, its green light out, one throne socket goes dark,
   text "A throne conduit tears loose. (n of 4)" with the running count (map variable `conduits`, so any order works).
3. **Shielded.** The Hierarch's shield (Ward grade, `requires_link` to groups 91-94; link radius 6000: the farthest
   conduit, IV in the Incubator Hold, is about 4,800 from the throne in plan and 5,000 with the deck heights, I about
   4,400) holds while any conduit lives. The throne irises are locked by the same count: both open at once on the
   fourth death (`evt:irises_open`, `map_var: {name: conduits, at_least: 4}`), so the party never meets him shielded.
   Text on the locked irises: "The iris is clenched shut. The throne's cables hold it." Entering the atrium (step
   plate on the West or South causeway, once): "The Hierarch rises. 'You cut my ship's roots. Now face its crown.'"
   Sets `in_heart`.
4. **The duel.** He fights from the dais: Light bolts and Fireball (the Kreegan's own fire does not burn them), melee
   on anyone who reaches the throne. Every 15 s while `in_heart` is set he calls a Noble (`summon` `HH Noble A`, count
   1, at the north or east perimeter walk, alternating; at most 4 alive, group 95). The causeways are 320 wide over
   burning ichor: the danger is being pushed or stepping into the pits (10 Fire every 2 s).
5. **The summons are the clock.** Nobles keep coming until he dies: a party that kills them as they land fights him
   alone; one that ignores them is fighting four Nobles by the falter.
6. **Faltering.** At one third of his hit points (W/K10: an actor behaviour as the Sin-Harvester's) he rises from the
   throne, haste for 30 s, fights in melee on the dais; text "The Hierarch tears his cables free."
7. **Death.** `evt:hierarch_dead` (timer 2 s, once, `kills: {group: 90}`): shake 0.8 for 1.5 s, the Regalia Vault iris
   opens, the reactor's horn cage opens (mover: the ribs sink 512, as D05's Pyre Gate), text "The Hierarch falls. Behind
   his throne, the reactor's cage unclenches. The ship's heart is bare." W's kill hook pays the Hierarch's regalia.
8. **Kill the ship.** The reactor (destructible, `decoration_cog`, hp 3000, glass; immune until the cage opens:
   the cage faces block every shot, and its event refuses damage before `evt:hierarch_dead`). On breaking:
   `cinematic:reactor_dies` (four shots: the orb flaring white from the West Throne Iris; the galleries shaking from
   the North Gallery's balcony; the sky through the roof tear with the eclipse; the orb collapsing into the pits from
   the dais edge; cue at 0.6 hides the orb faces and its light), shake 1.0 for 3 s, every ichor light in the atrium
   dims to a dull red (`lights_off` on the reactor light, the pit lights to 40 %), the breathing ambience stops.
   The Reactor Root iris tears open. Text: "The reactor tears itself apart. Under the Reactor Root, the ship's keel
   splits open: the Descent." `Hesper.shipKilled()` completes **Kill the Ship**.

## Wiring list

`evt:arrive` (load, once: "The Hive-Ship. It crashed alive, and it is still breathing."), `evt:exit`,
`evt:bow_text` (plate), `evt:first_look` (plate in the West Gallery), `evt:conduit_1_dead` ... `evt:conduit_4_dead`
(each adds 1 to map variable `conduits` and prints the count), `evt:irises_open` (timer 2 s, once, `conduits` at least
4: both throne irises open, the throne sockets dark, the shield is gone with the links), `evt:iris_locked` (the throne
irises' locked text), `evt:heart_enter` (plates on the W and S causeways), `evt:court_call` (timer 15 s, summon cap 4),
`evt:hierarch_falter` (actor behaviour hook),
`evt:hierarch_dead`, `evt:reactor_hit` (refuses before the cage opens), `evt:reactor_dies` (the destructible's
`on_destroyed`), `evt:ship_spent` (load: with `d13_cleared` set the orb, cage and lights stay dead, the root iris open),
`evt:regalia_locked`, `evt:root_locked` ("The reactor's roots hold the keel shut."), `evt:vats_rim` (plate on the
sphincter rim: "The floor ripples." then the drop), `evt:nursery_hatch`, `evt:spawning_hatch`, `evt:incubator_hatch`
(egg clusters, once each, as D04; the Incubator's clutch guards Conduit IV), `evt:lift_lever` (switch in the Brood Pit: lift up, barracks iris open, text
"Muscle tightens in the shaft; the platform rises."), `evt:lift_locked`, `evt:pits_on/off/pits` (ichor, 10 Fire every
2 s), `evt:bile_*`, `evt:tar_*`, `evt:black_pool` (`Hesper.blackIchorPool()`), `evt:ship_font`
(`Hesper.FONTS.ship_fount`), `evt:to_d14` (the Descent Mouth's transition), chests, the eight casks
(`Hesper.drinkCask(...)`: Luck in the Brood-Keeper's Cell, Intellect in the Navigator's Eye, Might in the Lancer
Barracks, Accuracy in the Trophy Vault and the Arming Bay, Speed in the Ballast Cache, Personality in the Regalia Vault,
Endurance in the Shed Skin Store).

Doors: every `iris` link is an `hh_iris` door, open both ways; `door:throne_w`, `door:throne_s` (512-wide irises,
locked until `evt:irises_open`, the fourth conduit's death), `door:regalia` (sealed, the Hierarch), `door:reactor_root` (sealed, the reactor),
`door:lift_top` (gate, the lever), the six secret leaves (`secret: true`). Movers: the reactor cage, the Sinew Lift
platform, the Bio-forge's hammer (idle stroke, no damage).

## Directive hooks

- **Kill the Ship** (W, new; design: "The Hive-Ship's reactor is destroyed", 300k XP, the Descent opens):
  `when: {called: ship}` from `Hesper.shipKilled()` in `evt:reactor_dies`; sets `d13_cleared` 120043 and a map-2 bit
  that opens the crater's Descent shaft (D14's outdoor entrance).
- The Hierarch's kill (W, kill hook): the Hierarch's regalia (H-12). He is not the Directive: the reactor is.
- Black Ichor Pool (Ichor Bladder): `Hesper.blackIchorPool()`, once a day; a brood wave of 6-8 `HH Brood`.
- Feeding Font: an Ember Font with its own day counter (`Hesper.FONTS.ship_fount`, as `hall_fount`).

## Paint targets (lane K2)

| Painting | Room | Camera |
| --- | --- | --- |
| d13_a The Reactor Heart (= the concept painting `concept/site/art/d13_hive_ship.webp`) | 50 from 49 | in the West Throne Iris's doorway (-1300, 0, -1536 + eye) looking east along the causeway at the throne and the reactor, the galleries rising behind (the painting's two green pylons become the throne's glowing cable sockets, H-74) |
| d13_b The galleries | 50 from 8 | on the North Gallery's balcony (0, 1300, 0 + eye) looking south and down: the tiers of arcades, the dais, the pits |
| d13_c The Bio-forge | 35 | from the North Artery's door (2600, 2000, -768 + eye) looking south at the anvil-organ, the hammer and the channels |
| d13_d The Hive corridor | 7 | from the North Hull Walk's west end (-3300, 2208, 0 + eye) looking east: flesh panels in girder frames, the ribs, the gallery's light at the end (the MM6 Hive homage) |
| d13_e The Shell Crack | 9 | from the North Gallery's north door (0, 2450, 0 + eye) looking north and up at the tear and the eclipse |

## Outdoor entrance

- **Where:** the Crown's crater (H-71, radius 8 cells round (104, 46), map 2's layout in concept/map2/design.py is
  authoritative), the ship lying across the crater with its torn bow at the south end, about cell (104, 53).
- **Facing:** south (the bow struck first; the road from Hornholt and the south pass ends at the crater's south rim,
  (104, 56)). The BLV's own axes are not the map's: the outdoor transition turns the party.
- **Footprint:** the interior is 11,136 × 7,424 units (about 22 × 15 cells) and 3,584 deep. The exterior shell (a
  modelled BModel landmark, H-44: the burnt meteor-ship, its cracked shell open to red flesh and violet chitin, the
  Shell Crack's tear visible on its flank, the Hierarch's reactor glow through it) fits the crater's 16-cell bowl as
  a hull about 14 × 9 cells, half sunk in the crater floor; the interior is larger than the hull (MM style: the
  outdoor shell is a landmark, not a container), and the BLV is entered only by the transition. The door: a 384-wide tear at ground
  level in the bow's broken plates with a rubble ramp of 2 cells up to it.
- **After Kill the Ship:** the reactor glow in the tear goes out (map 2 reads `d13_cleared`), and the crater's Descent
  shaft (D14's outdoor door, cell (120, 44), north-east of the crater) is unsealed.

## Requests and open questions

- **W/K10:** map row 9223, slots, the rows above, the Directive and `Hesper.shipKilled()`, `Hesper.FONTS.ship_fount`,
  the Hierarch's shield links (four conduits in four rooms, radius 6000) and falter behaviour, the summon limit, the cask and pool hooks, the
  ichor damage rule (10 Fire every 2 s) if map 1 has not fixed one. **K7/creature lane:** the Hierarch, Throne
  Conduit, Lancers, Harrowers, Nobles, Bulwark (MAP2_CREATURES.md). **K6:** the reactor orb and its horn cage
  (destructible + mover), the throne, cable trunks, `hh_hive_fount` (exists), lance racks, ichor vats. **K2:** the
  five paint targets. **Map-2 layout:** the ship's exterior and the crater shaft.
- **Taken without asking:**
  - H-74 (decider): all four conduits in remote rooms (I deck 1 north, II deck 2 south, III deck 3 north-west, IV
    deck 3 south-east), one all-or-nothing link (H-64's mechanism). Taken here: both throne irises open together on the
    fourth death, counted in any order, so the shield and the doors fall at once and the party never reaches a
    shielded Hierarch; the fight is a duel with Noble summons (cap 4) and the falter at one third.
  - The reactor dies after the Hierarch, not with him: his death opens its cage, the party breaks it; the Directive is
    the reactor's (the concept's "Kill the Ship"), the regalia his.
  - Textures: Hesper's `hh_*` family, painted from the Hive's masters, not MM6's own `hv*` files (Hesper stays out of
    other worlds' packages). Undo: copy the Hive's x4 masters under `hh_` names for this map only.
  - The Feeding Font (an Ember Font) halfway down an L, as the Hall's Brood Court fount.
  - The Sinew Lift works from the Brood Pit's lever at any time (not only after the boss): the pit is reached by a
    one-way drop, so the lift is also its way back up.
- **Open:** whether Map Studio builds one sector over three decks for the atrium with balcony openings at three heights
  on one wall (D05's nave did it for 0/384/768); if not, the atrium splits into three stacked sectors joined by
  portals at -768 and 0.
