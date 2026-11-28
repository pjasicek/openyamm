# D10 Storm Spire (`hh_d10.blv`, map 9220): plan

Lane K3b, 2026-11-25. Build source for `maps/d10/gen.py`: the outlines and heights in `plan.py` (run it after any
change: it checks every opening, redraws `plan.svg`/`plan.png` and rewrites the tables below). Concept: "A vertical
climb up a spiral chitin ramp around a conductor coil, with the storm outside the slits. The third Ward Heart sits at
the top." Fight: the Conductor, with lightning turrets on the landings; breaking Ward III ends the storm over the whole
Brimstone Shelf. Reward: Ward III down, Storm Coil. Directive "Ground the Storm". Per DECISIONS H-68 the coil is an
Ancient machine the Kreegan took over: the lower turn reads Ancient (D03's alloy, cold blue light), the middle turn
is the graft, the top turn and the crown are Kreegan. Entrance: an offshore rock in the lava sea at the end of the rib
causeway across the Burning Sea (map-2 cell (130, 103), concept/map2/design.py), hatch facing west.

![plan](plan.png)

The plan is drawn in four panels, one per turn of the spiral, because the floors stack: a room is drawn in every panel
its floor range touches (the ramps appear in two). The Coil Well (3) is one room from the floor to the crown and is
drawn only in the first panel.

## Purpose and size

- **Size class M**, the Brimstone Shelf's Ward dungeon. Target 35-50 minutes.
- <!-- stats -->
29 rooms (2 secret), 42 links; footprint 5,524 × 3,712 units; floor area 36.8 million square units; floor heights 0, 512, 1024, 1536, 2048, 2560, 3072, 3584.
<!-- /stats -->
- **The shape:** a square spiral. The Coil Well (1,536 square, 3,520 high) stands in the middle with the conductor
  coil rising through it. Round it run ramps 512 wide: each half-turn is one ramp room (a path round two corners)
  rising 512; between the half-turns are flat landings on the west and east sides. Three and a half turns climb from
  the base (0) to the Crown Landing (3,584); the Storm Crown sits on top of the well, open to the sky.
- **Levels:** base 0 (Ancient), turn 1 0 → 1,024 (Ancient), turn 2 1,024 → 2,048 (graft), turn 3 2,048 → 3,072
  (Kreegan), the crown ramp 3,072 → 3,584 and the Storm Crown 3,584 (Kreegan, open sky).
- **Why one tall well:** the coil is the dungeon's subject; one room from the floor to the crown lets every ramp and
  landing look into it through wide balcony windows, lets the landings' lightning turrets fire across it at the far
  ramp, and gives the base the look up the whole coil. A room per floor would cut the coil into slices and hide it.
- **Side rooms** stand off the landings in three columns outside the spiral: west (the hatch, the Flesh Breach, the
  Lancer Barracks, the Conductor's Vestry), east (the Relay Room, the Coolant Tank, the Storm Balcony) and the base's
  north (the Capacitor Bank). Every side room is a dead end off a landing: the climb never doubles back.
- **MM puzzle:** the Graft Bulkhead at the top of turn 1 (Bulkhead Landing, 12) is fused shut; its release is the
  Ancient console in the Relay Room (10), off the turn's middle landing.
- **Loop at the base:** Base Landing → Machine Gallery (under the first north ramp) → Grounding Room → the Coil Well
  → Base Landing.
- **Secrets:** the Maintenance Crawl (off the Grounding Room) and the Lightning Cache (off the Vestry).
- **The way down:** after Ward III breaks, the Grounding Rod plate on the crown throws the party down the dead coil to
  the Base Landing (a teleport, as D06's Spit Vent), so nobody walks three turns back.

## Themes

Native keys (art/textures/INDEX.md): `hh_alloywl` alloy wall, `hh_alloyfl` deck, `hh_alloytr` trim with the cold blue
strip (glows indoors), `hh_alloylt` the Derelict's armoury lamp panel, `hh_hatch` the pressure hatch picture,
`hh_wariron` scorched iron, `hh_graft` alloy with encroaching veins (512 × 256), `hh_fleshcm` calm flesh, `hh_fleshwl`
busy flesh, `hh_skin` membrane, `hh_chitpan`, `hh_chitgir`, `hh_chitfl`, `hh_basraw`, `hh_basblk`, `hh_obsflr`,
`hh_bone`, `hh_horn`, `hh_iris`.

| Theme | Wall | Bands and ends | Floor | Ceiling | Door/reveal |
| --- | --- | --- | --- | --- | --- |
| `ancient` | `hh_alloywl` with `hh_wariron` machine bays (every other bay, the kit's `panel_alt`) | foot 128 `hh_basraw` (the island's rock), trim 64 `hh_alloytr` at 256 | `hh_alloyfl` | `hh_alloywl` | `hh_hatch` / `hh_alloytr` |
| `ancient_ramp` | outer wall `hh_alloywl`, slit windows every 512 (see below) | foot 96 `hh_basraw`; inner parapet 160 `hh_alloytr` | `hh_alloyfl` | `hh_alloywl`, sloped with the floor | - |
| `graft` | `hh_graft` band 256 over a 128 `hh_alloywl` foot; `hh_fleshcm` above | ends 64 `hh_chitgir` (the Kreegan's first bracing) | `hh_alloyfl`, `hh_fleshfl` where the growth reaches the floor | `hh_skin` | `hh_hatch` / `hh_chitgir` |
| `graft_ramp` | outer wall alternating `hh_graft` and `hh_fleshcm` strips (one per slit bay) | foot 96 `hh_alloywl`; inner parapet 160 `hh_chitgir` | `hh_alloyfl` | `hh_skin`, sloped | - |
| `hive` | KD's `hive_bays`: chitin piers, calm flesh panels framed by girders | foot 128 `hh_basblk` (`pier_base`), girder frieze 64 | `hh_chitfl` | `hh_chitpan` between bone ribs | `hh_iris` / `hh_chitgir` |
| `hive_ramp` | outer wall `hh_chitpan` with `hh_fleshcm` panels between slits; horn spikes (K6 tusks) on the parapet as the painting | foot 96 `hh_basblk`; inner parapet 160 `hh_chitgir` | `hh_chitfl` | `hh_chitpan`, sloped, bone ribs every 512 | - |
| `crown` | parapet 192 `hh_chitgir` with `hh_horn` spikes; no walls above it | - | `hh_obsflr`, the strike rings `hh_chitfl` | sky (`sky: true`, `open_sky` in the map's atmosphere, as D05's Brood Court) | - |
| `well` | by height: 0-1,024 `ancient`, 1,024-2,048 `graft`, 2,048-3,520 `hive` (the Studio's wall bands by height) | trim rings `hh_alloytr` at every landing height | `hh_alloyfl` | `hh_chitpan` (under the crown) | - |

**The coil:** built geometry (not a Meshy prop): an octagonal column r 224 at (0, 0) from the well's floor to 3,904
(through the crown floor), alternating 128 drums of `hh_alloytr` (glowing strip) and 384 drums of `hh_alloywl`, with a
raised winding of floating 64 platform rings (a 16-gon r 288) every 256 up to 2,048 and horn struts from 2,048 up
(the Kreegan's grafting). Coil lights (the only light in the well): green-white [190, 255, 170], height 400, 1,200,
2,000, 2,800 and 3,400, radius 1,400, pulse (intensity 0.6-1.0, frequency 0.9-1.3, out of step) until Ward III breaks.

**Slits:** the ramps' outer walls carry narrow windows (64 wide, 320 high, sill 96) every 512, faced with the sky
surface so the storm shows (the Studio's `sky: true` surface on a wall panel); if the Studio draws sky only on
ceilings, a glowing storm-glass panel (`hh_alloytr` turned on end) in each slit instead. Each slit throws a faint
green-white light (radius 300) that flickers with the lightning.

Room `ambient` (darkness, higher is darker, KD2's lesson): ramps 18 (the slits and the coil light them), side rooms 14,
the well 10 (lit by the coil), the crown 8 (sky).

## Rooms

<!-- rooms -->
| # | Id | Name | Outline (units) | Floor | Ceiling | Theme | In it |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `room:hatch` | Causeway Hatch | 1024 × 896 | 0 | 768 | ancient | Arrival; exit in the angled west wall (the Ancient pressure hatch, `hh_hatch` on both faces, 192 × 256 as D03). The Kreegan guard post: 2 Kreegan Troopers (placed, group 40) and 2 horn fire bowls (500, orange) by the inner doorway; the hatch room's own alloy lamps are dead but one (`hh_alloylt` panel over the exit, 350, cold blue [140, 190, 255], flicker). The storm's thunder is loudest here (sound hh_amb_storm, radius 2500). |
| 2 | `room:w0` | Base Landing | 512 × 640 | 0 | 640 | ancient | Four ways: the hatch (west), the Coil Well (east, a 384 arch), the Machine Gallery (north) and the first ramp (south). 1 machine pack (slot 3). Light: an `hh_alloylt` lamp panel on its west wall (400, cold blue). The Grounding Rod teleport lands here (at (-1056, 0), facing east). |
| 3 | `room:well` | The Coil Well | 1536 × 1536 | 0 | 3520 | well | One room from the floor to the crown (painting d10_a looks up it). The coil (see Themes) at the centre: octagonal column r 224 rising through the crown floor, glowing trim drums, a floating winding up to 2,048, horn struts above. Floor: a ring of `hh_alloyfl` deck round the coil's base with four `hh_grate` floor grates (glowing) at the coil's foot. Every ramp and landing looks in through a balcony window (parapet 160). 1 Lancer pack (slot 1) round the coil's base. Lights: the coil (five, green-white, height 400-3,400, 1,400, pulse). Every 20 s while the Ward stands: a discharge up the coil (shake 0.15 for 0.8 s, the crackle sound, all coil lights flare 1.4 for 0.3 s). |
| 4 | `room:gallery` | Machine Gallery | 2624 × 960 | 0 | 448 | ancient | Path room under the first north ramp (its ceiling 448 is that ramp's floor less 64). The Ancient machine gallery: `hh_wariron` machine bays on the outer wall, arches into the Coil Well on the inner wall (three, 256 wide, at x -512, 0, 512). 2 machine packs (slot 3). Lights: `hh_alloytr` strips at 256 on the outer wall (glowing), 3 alloy lamp panels (350, cold blue, one flickering). |
| 5 | `room:bank` | Capacitor Bank | 1792 × 896 | 0 | 896 | ancient | Rows of dead Ancient capacitors (`hh_wariron` blocks 256 × 128 × 384 as low platforms in three rows, built geometry). 2 Grafted Wardens (machines C, placed, stationary, group 41) at the far end; 1 machine pack. Breach Cache (treasure 6, 3 items). Lights: 4 alloy lamp panels (400, cold blue), two dead. |
| 6 | `room:grounding` | Grounding Room | 512 × 640 | 0 | 448 | ancient | Low service room under the Relay Landing: the coil's grounding bus (a `hh_alloytr` trench in the floor, glowing). Arch west into the Coil Well. 1 machine pack. The Maintenance Crawl's secret panel is in its east wall (`hh_wariron`, perception 15). Light: the trench (250, cold blue, along its length). |
| 7 | `room:crawl` | Maintenance Crawl *(secret)* | 512 × 512 | 0 | 320 | ancient | Secret. A cramped Ancient service bay. Ichor cask (Intellect, ember orange). Breach Cache (treasure 6, 3 items, 3,000 gold). Light: one alloy lamp panel (300, cold blue). |
| 8 | `room:r1a` | Alloy Ramp South | 2624 × 960 | 0 → 512 (along path) | 960 | ancient_ramp | Half-turn 0 → 512, slits every 512 on the outer wall, balcony window into the well along the south side (1,024 wide, parapet 160). 1 Lancer pack (slot 1) at the south-east corner. Lights: the slits. |
| 9 | `room:e1` | Relay Landing | 512 × 640 | 512 | 960 | ancient | Lightning Turret B (placed, group 91) at the well window: it fires across the coil at the party on the far ramps. 1 Kreegan pack (slot 2). Light: the turret's coil (300, green-white, pulse). |
| 10 | `room:relay` | Relay Room | 1300 × 1300 | 512 | 1280 | ancient | Octagonal Ancient relay chamber (painting d10_b). The bulkhead console (K6 `hh_ancient_console`, cold blue screen) on the east side: click: opens `door:bulkhead` (text "The console wakes. Far above, a bulkhead unseals."). 2 Corrupted Sentinels (machines B, placed, group 42) flank it. Ichor cask (Accuracy, cold blue). Lights: the console (300, cold blue), 4 alloy lamp panels (400) on alternate sides, an `hh_alloytr` ring at 256. |
| 11 | `room:r1b` | Alloy Ramp North | 2624 × 960 | 512 → 1024 (along path) | 1472 | ancient_ramp | Half-turn 512 → 1,024, slits, balcony window into the well along the north side. 1 machine pack (slot 3). Lights: the slits. |
| 12 | `room:w1` | Bulkhead Landing | 512 × 640 | 1024 | 1472 | graft | Where the Ancient machine meets the hive: the Graft Bulkhead (an Ancient pressure door half fused with flesh, `hh_hatch` framed by `hh_graft`) shuts the south ramp until the Relay Room's console opens it. Locked text: "The bulkhead is sealed. Its lock glows blue, waiting for a signal from below." 1 Kreegan pack. Light: the bulkhead's blue pilot (250). |
| 13 | `room:breach` | The Flesh Breach | 1152 × 1152 | 1024 | 1792 | graft | Where the hive broke through the hull and grew in: torn alloy plates (`hh_wariron` platforms tilted as debris) and flesh pouring through a rent in the west wall. The Black Ichor Pool: sunken level 12-gon r 320 at (-1984, -96), floor 960, black ichor (liquid), the pool-rim prop (`deco:x_pool_black`); click: `Hesper.blackIchorPool()`. 1 Lancer pack, 1 Kreegan pack. Hoard Gizzard (treasure 6). Lights: the pool's sickly glow (height 1000, 800, [120, 200, 60], pulse 0.15), 2 glow sacs (K6, 450, pale red). |
| 14 | `room:r2a` | Grafted Ramp South | 2624 × 960 | 1024 → 1536 (along path) | 1984 | graft_ramp | Half-turn 1,024 → 1,536 behind the Graft Bulkhead, slits, balcony window. 1 Lancer pack. Flesh creeps over the deck from the west end. Lights: slits and 2 glow sacs (400). |
| 15 | `room:e2` | Seized Landing | 512 × 640 | 1536 | 1984 | graft | Lightning Turret B (group 91) at the well window. 1 Kreegan pack. Light: the turret's coil (300, pulse). |
| 16 | `room:coolant` | Coolant Tank | 1152 × 1280 | 1536 | 2304 | graft | An Ancient coolant tank the Kreegan filled with hive ichor: sunken level rect(1600, -512, 2368, 512) at 1472, ichor (`hh_ichor`, liquid; 10 Fire every 2 s while in it; the Kreegan are immune), an alloy catwalk across it (platform rect(1600, -96, 2368, 96), rise 64) to a Spoils Cage (treasure 6) on the east rim. 1 Lancer pack, 1 Kreegan Overseer (placed). Lights: the ichor (2 at height 1500, 900, [235, 52, 36], pulse 0.2). |
| 17 | `room:r2b` | Grafted Ramp North | 2624 × 960 | 1536 → 2048 (along path) | 2496 | graft_ramp | Half-turn 1,536 → 2,048, slits, balcony window. 1 Kreegan pack. The last alloy gives way to chitin at its west end. Lights: slits, 2 glow sacs. |
| 18 | `room:w2` | Hive Landing | 512 × 640 | 2048 | 2496 | hive | Lightning Turret B (group 91) at the well window. 1 Lancer pack. Light: the turret, 1 horn fire bowl (450). |
| 19 | `room:loft` | Lancer Barracks | 1280 × 1152 | 2048 | 2816 | hive | Hive bays with lance racks (dressing). 2 Lancer packs (slot 1), 1 Kreegan Overseer (placed). War Coffer (treasure 6). Lights: 4 horn fire bowls (600), alternate bays dark. |
| 20 | `room:r3a` | Chitin Ramp South | 2624 × 960 | 2048 → 2560 (along path) | 3008 | hive_ramp | Painting d10_c (the concept's view): half-turn 2,048 → 2,560, horn spikes on the parapet, slits, balcony window onto the coil. 1 Kreegan pack. Lights: slits, 2 fire bowls at the corners (450). |
| 21 | `room:e3` | Storm Landing | 512 × 640 | 2560 | 3008 | hive | Lightning Turret B (group 91) at the well window; 1 Lancer pack. Lights: the turret, 1 fire bowl. |
| 22 | `room:balcony` | Storm Balcony | 896 × 896 | 2560 | 3328 | crown | Open to the sky (the storm overhead, `open_sky`): a chitin balcony over the lava sea with four lightning rods (horn pillars 64 square, 512 high, `hh_horn`) on its rim. A taste of the crown: two strike rings (plates 8-gon r 128 at (1700, -200) and (1900, 250)) flare 1.5 s before lightning hits them (Air 40 to anyone on them), every 8 s. 2 Heavy Lancers (HH Lancer B, placed). Lights: the rods' tips (300, green-white, flash with each strike). |
| 23 | `room:r3b` | Chitin Ramp North | 2624 × 960 | 2560 → 3072 (along path) | 3520 | hive_ramp | Half-turn 2,560 → 3,072, slits, balcony window. 1 Lancer pack (Crown Lancers). Lights: slits, fire bowls. |
| 24 | `room:w3` | Horn Landing | 512 × 640 | 3072 | 3520 | hive | Last landing of the spiral: its window looks straight into the coil's top under the crown. 1 Kreegan pack (Overseers). Iris door west to the Vestry. Lights: 2 horn fire bowls (500). |
| 25 | `room:vestry` | Conductor's Vestry | 1024 × 896 | 3072 | 3712 | hive | The Conductor's robing room: a horn rack of conducting staves, a bone lectern. 2 Crown Lancers (HH Lancer C, placed). Ichor cask (Personality, sulphur yellow). War Coffer (treasure 6). The Lightning Cache's secret leaf is in the west wall (a chitin plate, perception 20). Lights: 2 fire bowls (500), a caged coil spark on the lectern (250, green-white, pulse). |
| 26 | `room:cache` | Lightning Cache *(secret)* | 480 × 512 | 3072 | 3392 | hive | Secret. Ichor cask (Speed, violet). Hoard Gizzard (treasure 6, 3 items, 5,000 gold). Light: a caged spark (250). |
| 27 | `room:r4a` | Crown Ramp | 2624 × 960 | 3072 → 3584 (along path) | 4032 | hive_ramp | The last half-turn, 3,072 → 3,584; its slits are wide here (128) and the storm is loud. 1 Lancer pack (slot 1, Crown Lancers). Text at its foot (step plate, once): "Above, the storm is being drawn into the spire." |
| 28 | `room:e4` | Crown Landing | 512 × 640 | 3584 | 4032 | hive | The threshold: a horn arch west onto the crown. Step plate (once) starts the fight (see the boss). Lights: 2 fire bowls (500). |
| 29 | `room:crown` | The Storm Crown **(boss)** | 2624 × 3168 | 3584 | 4608 | crown | Painting d10_d. Open to the storm (sky ceiling). The coil's tip rises through the floor at (0, 0) and carries Ward Heart III in its rib cage (`hh_ward_cage` + `hh_ward_heart`, destructible hp 1,200, glass) with its beam rising into the clouds. The Conductor's dais: platform rect(-384, 1664, 384, 2176) rise 64, then rect(-256, 1792, 256, 2176) base 64 rise 64; the Conductor (boss, group 90, leash 900 round (0, 1984)). Lightning Turrets B (group 91) on four rim pedestals (platforms 192 square, rise 96) at (-1120, 560), (1120, 560), (-1120, 1600), (1120, 1600). 2 Crown Lancers (placed, group 92) at the dais steps. Eight strike rings (plates, 8-gon r 160, `hh_chitfl`) round the floor. The Grounding Rod: a plate rect(-128, -704, 128, -512) south of the coil (works after the Ward breaks). Lights: the Ward Heart (height 3800, 1,600, [255, 40, 30], pulse 0.3), the coil tip (green-white, 1,200, pulse), 4 horn fire bowls on the rim (600), lightning flashes (the map's weather flashes do not reach a BLV: two lights at height 4400, 3,000, [200, 255, 200], off, flashed by the strike timer). |
<!-- /rooms -->

### Outlines

<!-- outlines -->
| # | Outline points (x, y), counter-clockwise, or the build call |
| ---: | --- |
| 1 | `[[-2368, -448], [-1344, -448], [-1344, 448], [-1920, 448], [-2368, 0]]` |
| 2 | `[[-1312, -320], [-800, -320], [-800, 320], [-1312, 320]]` |
| 3 | `[[-768, -768], [768, -768], [768, 768], [-768, 768]]` |
| 4 | `path [[1056, 352], [1056, 1056], [-1056, 1056], [-1056, 352]], width 512` |
| 5 | `[[-896, 1344], [896, 1344], [896, 2240], [-896, 2240]]` |
| 6 | `[[800, -320], [1312, -320], [1312, 320], [800, 320]]` |
| 7 | `[[1344, -256], [1856, -256], [1856, 256], [1344, 256]]` |
| 8 | `path [[-1056, -352], [-1056, -1056], [1056, -1056], [1056, -352]], width 512` |
| 9 | `[[800, -320], [1312, -320], [1312, 320], [800, 320]]` |
| 10 | `ngon((1994, 0), 704, 8)` |
| 11 | `path [[1056, 352], [1056, 1056], [-1056, 1056], [-1056, 352]], width 512` |
| 12 | `[[-1312, -320], [-800, -320], [-800, 320], [-1312, 320]]` |
| 13 | `[[-2496, -640], [-1344, -640], [-1344, 512], [-2496, 512]]` |
| 14 | `path [[-1056, -352], [-1056, -1056], [1056, -1056], [1056, -352]], width 512` |
| 15 | `[[800, -320], [1312, -320], [1312, 320], [800, 320]]` |
| 16 | `[[1344, -640], [2496, -640], [2496, 640], [1344, 640]]` |
| 17 | `path [[1056, 352], [1056, 1056], [-1056, 1056], [-1056, 352]], width 512` |
| 18 | `[[-1312, -320], [-800, -320], [-800, 320], [-1312, 320]]` |
| 19 | `[[-2624, -512], [-1344, -512], [-1344, 640], [-2624, 640]]` |
| 20 | `path [[-1056, -352], [-1056, -1056], [1056, -1056], [1056, -352]], width 512` |
| 21 | `[[800, -320], [1312, -320], [1312, 320], [800, 320]]` |
| 22 | `[[1344, -448], [2240, -448], [2240, 448], [1344, 448]]` |
| 23 | `path [[1056, 352], [1056, 1056], [-1056, 1056], [-1056, 352]], width 512` |
| 24 | `[[-1312, -320], [-800, -320], [-800, 320], [-1312, 320]]` |
| 25 | `[[-2368, -448], [-1344, -448], [-1344, 448], [-2368, 448]]` |
| 26 | `[[-2880, -256], [-2400, -256], [-2400, 256], [-2880, 256]]` |
| 27 | `path [[-1056, -352], [-1056, -1056], [1056, -1056], [1056, -352]], width 512` |
| 28 | `[[800, -320], [1312, -320], [1312, 320], [800, 320]]` |
| 29 | `[[-768, -768], [768, -768], [768, 352], [1312, 352], [1312, 1792], [800, 2400], [-800, 2400], [-1312, 1792], [-1312, 352], [-768, 352]]` |
<!-- /outlines -->

## Connections

<!-- links -->
| From | To | Kind | Width | Where (x, y) | Note |
| --- | --- | --- | ---: | --- | --- |
| 1 Causeway Hatch | 2 Base Landing | opening **critical** | 320 | -1328, 0 |  |
| 2 Base Landing | 3 The Coil Well | opening | 384 | -784, 0 | Arch into the well's floor. |
| 2 Base Landing | 4 Machine Gallery | opening | 448 | -1056, 336 |  |
| 2 Base Landing | 8 Alloy Ramp South | opening **critical** | 448 | -1056, -336 |  |
| 4 Machine Gallery | 3 The Coil Well | opening | 768 | 0, 784 | Three arches 256 wide (along 0.33, 0.5, 0.67). |
| 4 Machine Gallery | 5 Capacitor Bank | door | 320 | 0, 1328 | Ancient hatch (hh_hatch), opens both ways. |
| 4 Machine Gallery | 6 Grounding Room | opening | 448 | 1056, 336 |  |
| 6 Grounding Room | 3 The Coil Well | opening | 384 | 784, 0 |  |
| 6 Grounding Room | 7 Maintenance Crawl | secret door | 192 | 1328, 0 | Machine panel (hh_wariron); perception 15. |
| 8 Alloy Ramp South | 3 The Coil Well | opening | 1024 | 0, -784 | Balcony window, parapet 160 (H-55 jump test). |
| 8 Alloy Ramp South | 9 Relay Landing | opening **critical** | 448 | 1056, -336 |  |
| 9 Relay Landing | 3 The Coil Well | opening | 512 | 784, 0 | Turret window, parapet 160. |
| 9 Relay Landing | 10 Relay Room | opening **critical** | 320 | 1328, 0 | The console opens the Graft Bulkhead. |
| 9 Relay Landing | 11 Alloy Ramp North | opening **critical** | 448 | 1056, 336 |  |
| 11 Alloy Ramp North | 3 The Coil Well | opening | 1024 | 0, 784 | Balcony window, parapet 160. |
| 11 Alloy Ramp North | 12 Bulkhead Landing | opening **critical** | 448 | -1056, 336 |  |
| 12 Bulkhead Landing | 3 The Coil Well | opening | 512 | -784, 0 | Window, parapet 160. |
| 12 Bulkhead Landing | 13 The Flesh Breach | opening | 320 | -1328, 0 |  |
| 12 Bulkhead Landing | 14 Grafted Ramp South | gate (lever or event) **critical** | 448 | -1056, -336 | The Graft Bulkhead: opened by the Relay Room's console. |
| 14 Grafted Ramp South | 3 The Coil Well | opening | 1024 | 0, -784 | Balcony window, parapet 160. |
| 14 Grafted Ramp South | 15 Seized Landing | opening **critical** | 448 | 1056, -336 |  |
| 15 Seized Landing | 3 The Coil Well | opening | 512 | 784, 0 | Turret window, parapet 160. |
| 15 Seized Landing | 16 Coolant Tank | opening | 320 | 1328, 0 |  |
| 15 Seized Landing | 17 Grafted Ramp North | opening **critical** | 448 | 1056, 336 |  |
| 17 Grafted Ramp North | 3 The Coil Well | opening | 1024 | 0, 784 | Balcony window, parapet 160. |
| 17 Grafted Ramp North | 18 Hive Landing | opening **critical** | 448 | -1056, 336 |  |
| 18 Hive Landing | 3 The Coil Well | opening | 512 | -784, 0 | Turret window, parapet 160. |
| 18 Hive Landing | 19 Lancer Barracks | opening | 320 | -1328, 0 |  |
| 18 Hive Landing | 20 Chitin Ramp South | opening **critical** | 448 | -1056, -336 |  |
| 20 Chitin Ramp South | 3 The Coil Well | opening | 1024 | 0, -784 | Balcony window, parapet 160. |
| 20 Chitin Ramp South | 21 Storm Landing | opening **critical** | 448 | 1056, -336 |  |
| 21 Storm Landing | 3 The Coil Well | opening | 512 | 784, 0 | Turret window, parapet 160. |
| 21 Storm Landing | 22 Storm Balcony | opening | 320 | 1328, 0 |  |
| 21 Storm Landing | 23 Chitin Ramp North | opening **critical** | 448 | 1056, 336 |  |
| 23 Chitin Ramp North | 3 The Coil Well | opening | 1024 | 0, 784 | Balcony window, parapet 160. |
| 23 Chitin Ramp North | 24 Horn Landing | opening **critical** | 448 | -1056, 336 |  |
| 24 Horn Landing | 3 The Coil Well | opening | 512 | -784, 0 | Window onto the coil's top, parapet 160. |
| 24 Horn Landing | 25 Conductor's Vestry | iris door | 320 | -1328, 0 |  |
| 25 Conductor's Vestry | 26 Lightning Cache | secret door | 192 | -2384, 0 | Chitin plate; perception 20. |
| 24 Horn Landing | 27 Crown Ramp | opening **critical** | 448 | -1056, -336 |  |
| 27 Crown Ramp | 28 Crown Landing | opening **critical** | 448 | 1056, -336 |  |
| 28 Crown Landing | 29 The Storm Crown | opening **critical** | 384 | 784, 0 | Horn arch west onto the crown. |
<!-- /links -->

Graph (critical path in bold):

```
**1 Hatch → 2 Base Landing → 8 Alloy Ramp S → 9 Relay Landing → 10 Relay Room (console) → 9 → 11 Alloy Ramp N → 12 Bulkhead Landing → [Graft Bulkhead] 14 Grafted Ramp S → 15 Seized Landing → 17 Grafted Ramp N → 18 Hive Landing → 20 Chitin Ramp S → 21 Storm Landing → 23 Chitin Ramp N → 24 Horn Landing → 27 Crown Ramp → 28 Crown Landing → 29 The Storm Crown**
2 ↔ 3 Coil Well ↔ 4 Machine Gallery ↔ 6 Grounding Room ↔ 3 (the base loop);  2 ↔ 4;  4 ↔ (hatch) 5 Capacitor Bank;  6 ↔ (secret) 7 Maintenance Crawl
12 ↔ 13 Flesh Breach (Black Ichor Pool);  15 ↔ 16 Coolant Tank;  18 ↔ 19 Lancer Barracks;  21 ↔ 22 Storm Balcony
24 ↔ (iris) 25 Conductor's Vestry ↔ (secret) 26 Lightning Cache
every ramp and landing ↔ 3 Coil Well (balcony windows, parapet 160: sight and turret fire, no way through)
29 ⇒ 2 (the Grounding Rod teleport, after Ward III)
```

## Monsters

Map slots (W): slot 1 `HH Lancer` tier 3 (Lancer, Heavy Lancer, Crown Lancer by depth), 2-3, weight 40; slot 2
`HH Kreegan` tier 3 (Troopers and Overseers), 2-3, weight 35; slot 3 the map-2 machines family, tier 1 (Corrupted Drones, level 100; their
shield link names group 41, which here is the Capacitor Bank's Wardens, so the drones regenerate while the Wardens
live), 1-3, weight 25. Slot 3 markers only on the Ancient base and turn 1; slot 1 and 2 above.

Placed: 2 Troopers (hatch, group 40), 2 Grafted Wardens (bank, group 41), 2 Corrupted Sentinels (relay, group 42),
2 Overseers (coolant, barracks), 2 Heavy Lancers (balcony), 2 Crown Lancers (vestry) and 2 more at the dais (group 92),
8 Lightning Turrets (four landings, four crown pedestals, group 91), the Conductor (group 90).

| Row | What | Level | Notes |
| --- | --- | --- | --- |
| `HH Lancer A/B/C` | Kreegan lance caste (MAP2_CREATURES.md) | 100 / 110 / 120 | the spire's garrison; B and C carry a Standard shield |
| `HH Lightning Turret B` | stationary coil turret | 110 | Air bolt every 4 s after a 1 s glow (the warning); placed only; group 91 dies with Ward III |
| `HH Corrupted Sentinel`, `HH Grafted Warden` | a map-2 machines family (W: a new block, tiers A-C on the same bodies as map 1's 10050-10052: Drone, Sentinel, Warden) | 100 / 105 / 110 | the Ancient machine's own guards, gone over to the hive; map 1's rows (50 / 70 / 85) are too low for the Shelf |
| `HH Conductor` (boss) | Noble ×1.3 with a conducting staff | 135, hp ×6, xp ×6 | Air bolts, strike rings; Ward III shield (Ward grade) until `Hesper.wardBroken(3)`; leash 900 round his dais |

About 60 monsters when the map fills (18 spawn markers, 13 placed, 8 turrets, the Conductor). A vertical dungeon's
monsters stand on narrow ramps: the packs are small (2-3) and the turrets across the well do the rest.

## The boss: the Conductor, step by step

1. **The climb's warning.** From turn 1 up, each landing's turret fires across the coil at the party on the far ramp;
   the party learns that turrets are the spire's voice. At the Crown Ramp's foot (step plate, once): "Above, the storm
   is being drawn into the spire."
2. **Onto the crown.** The Crown Landing's plate (once) sets `in_crown`: "The Conductor lifts his staff. Lightning
   comes down the coil to meet it. Behind him, in a cage of ribs on the coil's tip, the third Ward Heart burns."
   The Conductor stands on his dais at the north end (leash 900 round (0, 1984): he never leaves it, KD2's Tyrant
   lesson; with his Ward up he would otherwise stand in a doorway unkillable).
3. **Warded.** The Conductor is immune while Ward III stands (Ward-grade shield, cleared by `Hesper.wardBroken(3)`,
   as the High Pyre and the Tyrant). Four rim turrets fire. Every 6 s (`evt:strike`, timer, while `in_crown` and the
   Ward stands) three of the eight strike rings flare (their lights on, 1.5 s, green-white), then lightning hits them:
   Air 60 to every member standing on one (the ring plates set and clear `on_ring_k` as D06's acid plates), a light
   flash at 4,400, shake 0.2. The rings are picked in a fixed rotating order so a party can read the pattern.
4. **Break the Heart.** The Heart (destructible, hp 1,200, glass) sits on the coil's tip at (0, 0), south of the dais:
   missiles from the crown landing or blows at the cage. On breaking: `Hesper.wardBroken(3)` (sets `ward3` 120071),
   cinematic `cinematic:ward3_falls` (D05/D07's three shots: the heart, the beam up into the clouds, the beam
   collapsing; cue at 0.42 hides the beam faces and the Ward light, shake 0.8 for 1 s), then: every group 91 turret
   dies (the coil's current is gone), the coil lights in the well and on the crown go out one by one top to bottom
   (a 2 s chain), the strike timer stops. Text: "Ward III is broken. The coil goes dark, and outside the storm falters."
   On re-entry with the bit set, `evt:ward3_spent` (load) hides the heart and beam and leaves the coil dark.
5. **The storm ends (H-70).** Not in this map: the `ward3` bit makes map 2 swap to the eclipse sky preset and turn its
   weather off on the next load or at once if K10's `Hesper.wardBroken(3)` calls `evt.SetOutdoorSky` and the weather
   switch for the outdoor map (lane W/K10). The crown's own open sky keeps the dungeon's sky; the text carries it.
6. **Kill the Conductor.** Without the Ward he is a Noble duellist with Air bolts; his dais steps (64 each) and the two
   Crown Lancers are the fight. `evt:conductor_dead` (timer 2 s, once, `kills: {group: 90}`): "The Conductor falls.
   The Grounding Rod hums at the coil's foot." Lane W's kill hook pays the Storm Coil and sets `d10_cleared` 120040.
7. **The way down.** The Grounding Rod plate (works once the Ward is broken): teleport to the Base Landing (-1056, 0,
   0) facing east, text "The dead coil carries you down in one long fall of light." The hatch is a short walk west.

## Wiring list

`evt:arrive` (load, once: "The Storm Spire. The whole rock hums."), `evt:exit`, `evt:discharge` (timer 20 s while
the Ward stands: shake 0.15 for 0.8 s, crackle sound, coil lights flare), `evt:console` (click in the Relay Room:
opens `door:bulkhead`, text), `evt:bulkhead` (locked text), `evt:crown_ramp` (step plate, text), `evt:crown_enter`
(step plate on the Crown Landing, sets `in_crown`), `evt:strike` (timer 6 s), `evt:ring_on_1..8` / `evt:ring_off_1..8`
(the crown's strike plates), `evt:balcony_strike` + `evt:balcony_ring_on/off_1..2` (the balcony's two rings, every 8 s,
until the Ward breaks), `evt:ward3_broken` (the Heart's `on_destroyed`), `evt:beam3_down` (the cinematic's cue),
`evt:ward3_spent` (load, ward3 bit set), `evt:conductor_dead`, `evt:grounding_rod` (step on the plate, condition the
ward3 bit: teleport), `evt:ichor_on/off/ichor` (the Coolant Tank's ichor: 10 Fire every 2 s), `evt:black_pool`
(`Hesper.blackIchorPool()`), chests, the four casks (`Hesper.drinkCask('intellect' | 'accuracy' | 'personality' |
'speed')`).

Doors: `door:bank` (Ancient hatch, `hh_hatch`, open both ways), `door:bulkhead` (the Graft Bulkhead: slides into the
floor, opened by the console only), `door:vestry` (iris), `door:crawl`, `door:cache` (`secret: true`). Balcony
windows: openings with a 160 sill (parapet) on every ramp and landing into the well; the playtest jumps from each turn
of ramps (H-55: raise the parapet until no jump clears it; a fall into the well from 3,000 kills).

## Directive hooks

- **Ground the Storm** (W, new): Ward Heart III breaking (`Hesper.wardBroken(3)` sets `ward3` 120071; the Lantern:
  "Ward Heart III is broken. The Crown's shield has nothing left to hold it."). With wards 1-3 set, map 2's
  **Break the Crown** fires (H-71, the Crown Shield falls; outdoor, map 2's).
- **The Conductor** (W): `when: {killed: [conductor]}`, items Storm Coil, sets `d10_cleared` 120040.
- Black Ichor Pool (the Flesh Breach): `Hesper.blackIchorPool()` (Hive Sight for 2 hours and a brood wave, as on
  map 1).

## Paint targets

K2 to paint four (none exist yet; the concept painting `concept/site/art/d10_storm_spire.webp` is the look):

1. **d10_a, the Coil Well from the floor** (3): from the Base Landing's arch at (-760, 0, eye) looking up and east at
   the coil: Ancient alloy and blue light at the bottom, the graft in the middle, chitin and horn struts at the top,
   balcony windows of every ramp, green-white lightning up the coil.
2. **d10_b, the Relay Room** (10): from its doorway (1380, 0, 512 + eye) looking east at the console between the two
   Sentinels: the purest Ancient room, the reference for the base's look.
3. **d10_c, the Chitin Ramp** (20) = the concept painting's view: from its west end at (-1056, -400, 2048 + eye)
   looking south and round the corner, the horn-spiked parapet on the left, the coil through the balcony window.
4. **d10_d, the Storm Crown** (29): from the Crown Landing's arch at (760, 0, 3584 + eye) looking north-west: the Ward
   Heart on the coil tip, the dais and the Conductor beyond, rim turrets, the storm overhead.

## Outdoor entrance

- **Where:** an offshore rock in the Burning Sea off the Brimstone Shelf, at the east end of the rib causeway (cells
  108-128 along y 100-106; its road comes from the Ruins of the Eaten, H-68); cell (130, 103) on the 160 grid (map
  2's layout, concept/map2/design.py, is authoritative). The rock islet about 8 × 8 cells, the spire's base 4 × 4 cells
  (2,048 square) at its centre.
- **Facing:** the hatch faces west, onto the causeway's last span (the party enters from the causeway's west end); the causeway lands on a 3 × 2 cell apron
  before it. The transition is the hatch (a BModel door face, `hh_hatch` in a chitin portal), arriving in the
  Causeway Hatch facing east.
- **Exterior look (landmark lane):** a tall Ancient conductor tower (pale alloy, the Derelict's material) grown over
  with Kreegan chitin from the middle up, horn spikes and a flared crown platform at the top, the coil's green-white
  light showing through slits; lightning strikes its crown every few seconds while Ward III stands, and the Ward's red
  beam rises from it (the same beam as Wards I and II). About 6,000 units tall outside (it must read from across the
  Shelf). After Ward III: the beam is gone, no lightning, the eclipse sky (H-70).
- The indoor footprint is 5,524 × 3,712 units, 4,608 high; the BLV need not fit inside the exterior.

## Requests and open questions

- **W/K10:** map row 9220, the slots, `HH Lancer`, `HH Lightning Turret B`, `HH Conductor`, the ward3 bit and
  `Hesper.wardBroken(3)` (with the H-70 sky and weather swap for map 2), the Directive Ground the Storm, the Conductor's
  kill hook (Storm Coil, `d10_cleared` 120040), the cask and pool hooks, and a way for map events to kill a group
  (`evt:ward3_broken` kills group 91).
- **K6:** `hh_ancient_console` (exists, place it), lightning rods if not built from `hh_horn` pillars, glow sacs,
  horn spikes for the hive ramps' parapets. **K2:** paintings d10_a-d. **Studio (K1S):** a sky surface on wall
  panels (the slits).
- **Taken without asking:** one tall well instead of a room per floor (the coil is the subject; every ramp sees it).
  A square spiral of straight ramps instead of a round one (the Studio opens only straight parallel walls, and path
  rooms already climb round corners as D06's coil). The way down is a teleport plate after the Ward (D06's tested
  Spit Vent), not a lift mover. Turrets die with the Ward rather than going dark (if the engine cannot kill a group
  from a map event, set them friendly and their lights off instead). The strike rings reuse D06's plate on/off flags
  for damage; the Ward is D05/D07's cage, heart, beam and cinematic again. The crown's open sky stays the storm
  preset after the Ward (an indoor sky swap is engine work); the text says the storm falters.
- **Open:** whether map events can kill a monster group; whether the Studio's sky surface works on wall panels (else a
  glowing storm-glass panel in each slit).
