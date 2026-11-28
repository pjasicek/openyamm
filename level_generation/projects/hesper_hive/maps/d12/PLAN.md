# D12 The Forsaken Palace (`hh_d12.blv`, map 9222): plan

Lane K3b, 2026-11-25. Build source for `maps/d12/gen.py`: the outlines and heights in `plan.py` (run it after any
change: it checks every opening, redraws `plan.svg`/`plan.png` and rewrites the tables below). Concept: "The court of
the Kreegan nobles. Obsidian floors reflect the fire, gilded bone sits on black chitin, and a dais holds three horn
thrones." Fight: "Lady Ssekh, Lord Mraal and Lord Xith fight one after another on the duelling floor. Each one blinks
when its shield breaks. Their treasury waits behind the dais." Reward: noble arms (Noble Fang, Sidearm), the treasury.
Directive "Depose the Court" (sets `d12_cleared` 120042). Entrance: the palace front on the caldera's north rim,
north-east of the crater (map-2 cell (114, 32), concept/map2/design.py), its door facing west onto the rim road.

![plan](plan.png)

The drawing has two panels at one scale: the palace floor with the court and the two towers (0 to 384), and the
undercroft under the court (-768 to -384). The stairs 19 and 22 appear in both.

## Purpose and size

- **Size class M.** Target 35-50 minutes. A duelling dungeon: fewer, harder rooms of Nobles, and three named fights in
  a row at the end.
- <!-- stats -->
24 rooms (3 secret), 25 links; footprint 8,256 × 8,352 units; floor area 39.2 million square units; floor heights -768, -384, 0, 192, 384.
<!-- /stats -->
- Three levels: the palace floor (0, the treasury and the dais at 192), the two lords' towers (384), the undercroft
  (-384, Mraal's pit sunk to -768).
- **The shape:** a palace laid out like a court: the portico and the Bridge of Fangs on the south axis, the Hall of
  Petitions, then the Court of Horns with the treasury behind its dais. Two symmetrical wings off the Hall: the west
  (the Seneschal's side: Gallery of Ancestors, Banquet Hall, the Seneschal's Study, Lady Ssekh's Bower up a stair) and
  the east (the Chamberlain's side: Gallery of Conquests, Hall of the Guard, the Chamberlain's Office, Lord Xith's
  Observatory up a stair). Under the court, Lord Mraal's world: the cistern with the Black Ichor Pool, his fighting pit,
  his den, the oubliette under the dais.
- **MM puzzle:** the Great Doors of the court open only when both court levers are pulled, the west one in the
  Seneschal's Study and the east one in the Chamberlain's Office, each held by a named Court Noble. Each lever: "Far
  off, a bolt of the Great Doors draws back. (n of 2)".
- **Loops:** Hall of Petitions → west wing → Kitchen Stair → undercroft (cistern, pit, oubliette) → Guard Stair → east
  wing → Hall of Petitions. Either wing can be done first; the undercroft joins them.
- **Each lord's home is a hint:** Ssekh's bower (fangs, poison), Xith's gun range, Mraal's pit and beasts: the party
  meets the lords' household before the lords, and the rooms say how each lord fights.
- **Secrets:** the Crown Vault (behind the treasury), Ssekh's Venom Closet, Xith's Gunroom.
- **No softlock:** the court seals only while a duel runs; between duels the Great Doors open (rest, retreat, return).

## Themes

Pure Kreegan (H-68), the richest rooms on Hesper: black chitin, gilded bone, polished obsidian that mirrors the fire.
Texture share under 45 % per room: chitin walls in `hive_bays` with the gilded-bone pilasters as piers and
`hh_fleshcm`/`hh_skin` panels (membrane banners) framed in `hh_chitgir`; basalt only at the foot. The tower stairs
take the basalt band to the step line (risers count as wall).

| Theme | Wall | Bands and ends | Floor | Ceiling | Door/reveal |
| --- | --- | --- | --- | --- | --- |
| `palace` | `hh_chitpan` | band 128 `hh_basblk`; piers and ends 64 `hh_bone` (gilded bone, see Requests) | `hh_obsflr` | `hh_chitpan` between bone ribs | `hh_jawdoor` / `hh_bone` |
| `court` | `hh_chitpan`; membrane panels (`hh_skin`, the painting's red banners) framed in `hh_chitgir` | band 128 `hh_basblk`; bone rib arches on the side walls every 384; lava niches | `hh_obsflr` (the mirror floor; a gilt star inlay) | `hh_chitpan` between bone ribs; a membrane oculus (`hh_skin`) over the circle | the Great Doors `hh_jawdoor` / `hh_horn` |
| `chasm` | `hh_basraw` (the chasm's rock) | band 192 `hh_lavacrt` at the lava line; the bridge edges `hh_chitgir` | the bridge `hh_bone`; lava `lavatyl` | `hh_chitpan` | `hh_jawdoor` / `hh_horn` |
| `gallery` | `hh_chitpan` | band 96 `hh_basblk`; ends 64 `hh_bone` | `hh_chitfl` | `hh_chitpan` | `hh_jawdoor` / `hh_chitgir` |
| `treasury` | `hh_chitpan` | band 96 `hh_basblk`; shelves of `hh_chitgir` | `hh_obsflr` | `hh_chitpan` | horn screen `hh_horn` |
| `bower` | `hh_skin` (veils) framed in `hh_chitgir` | band 96 `hh_basblk` | `hh_chitfl` | `hh_fleshcm` | `hh_iris` / `hh_chitgir` |
| `observatory` | `hh_chitpan` | band 96 `hh_basblk`; horn ribs up to the oculus | `hh_chitfl` | sky over the oculus, `hh_chitpan` round it | `hh_jawdoor` / `hh_chitgir` |
| `under` | `hh_basraw` | band 64 `hh_chitgir`; chitin pillars | `hh_chitfl` | `hh_chitpan` | `hh_iris` / `hh_chitgir` |
| `pit` | `hh_bone` (railings, beast skulls) over `hh_basraw` | band 128 `hh_basraw` | ash (`hh_lavacrt` dark side) in the pit, `hh_chitfl` on the ledge | `hh_chitpan` | `hh_jawdoor` / `hh_bone` |

Map atmosphere: `open_sky` (the observatory's oculus) with the Crown's eclipse preset; a low red haze over the
bridge's lava (scene `mist`). The court is the brightest room on Hesper: its braziers and lava niches are its whole
light, mirrored in the floor.

## Rooms

<!-- rooms -->
| # | Id | Name | Outline (units) | Floor | Ceiling | Theme | In it |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `room:portico` | Palace Portico | 1536 × 768 | 0 | 768 | palace | Arrival; exit in the south wall. Gilded-bone pilasters on black chitin, two horn braziers on bone tripods (600, orange) by the exit, two by the bridge door (500). 1 Kreegan pack (slot 2). Banners of the three houses (membrane, dressing) on the north wall. |
| 2 | `room:bridge` | Bridge of Fangs | 1536 × 2048 | 0 | 768 | chasm | Painting d12_b. The room's floor is the bridge: everything but rect(-192, 288, 192, 2336) is a sunken level at -512, a chasm of lava (liquid lavatyl, Hesper lava damage), so one bridge of fused bone 384 wide crosses it at 0 (`hh_bone` top, `hh_chitgir` edges 512 deep down to the lava, fang spikes every 256 along both edges as low parapets 64 high). Bridge guards: a Pit Fiend (HH Pit Lord B) and a Pit Tyrant (HH Pit Lord C), group 130, leash 700, at (0, 900) and (0, 1800); the Tyrant charges along the bridge (his row's charge). A party that falls climbs out by basalt steps at both ends (flights of 4 x 128 up to 0 against the south and north walls, inside the chasm). Lights: the lava (3 at height -480, 1000, [255, 100, 30], pulse 0.2), 2 braziers at each end (500). |
| 3 | `room:petitions` | Hall of Petitions | 2560 × 1280 | 0 | 896 | palace | Antechamber of the court: the Great Doors in its north wall (horn-and-bone double door 512 wide, gate) stay shut until both court levers are pulled (Seneschal's and Chamberlain's). Two Court Noble heralds (HH Noble C, placed, group 135) and 1 Kreegan pack (slot 2). Ichor cask (Personality, sulphur yellow) by a petitioner's bench. Lights: 4 gilded horn braziers (550), the doors' two lamps. |
| 4 | `room:court` | The Court of Horns **(boss)** | 3072 × 2560 | 0 | 1536 | court | Painting d12_a (the concept). Obsidian floor (mirror-polished `hh_obsflr`), the duelling circle a gilded twelve-pointed star 1792 across inlaid at (0, 4800) (decal or floor faces in a gilt variant, request T), its plate `plate:circle` the whole star. The dais at the north (level rect(-1280, 5600, 1280, 6240) at 192, six steps of 32 across its front middle) with three horn thrones (K6 `hh_horn_throne`): Lady Ssekh's west (-704, 6000), Lord Xith's centre (0, 6080, the tallest), Lord Mraal's east (704, 6000). Bone-rib vault (ribs E-W every 384, a skylight ring of membrane over the circle). Lava arches: four shallow niches in each side wall (192 deep) with lava falls behind bone grilles, as the painting's glowing arches. The three lords are placed hidden on their thrones (groups 131-133, leash 1400 from the throne). Lights: 4 great gilded braziers round the circle (800, [255, 130, 50]), 2 on the dais by the thrones (600), the lava niches (8, height 96, 400, [255, 90, 30], pulse). |
| 5 | `room:treasury` | Treasury of the Court | 1536 × 1024 | 192 | 704 | treasury | Behind the dais: a horn screen in the back wall of the dais sinks when the third lord dies. Hoards of eaten worlds on chitin shelves. War Coffer ×2 (treasure 6, 4 items, 8,000 gold each), Spoils Cage (treasure 6). Lights: 2 gilded braziers (500); gilt-bone glints (emission on the shelves' trim). The secret leaf to the Crown Vault is in the north wall. |
| 6 | `room:crown_vault` | The Crown Vault *(secret)* | 1024 × 512 | 192 | 512 | treasury | Secret (gilt-bone leaf, perception 18). The court's regalia. Ichor cask (Luck, pale white). Breach Cache (treasure 6, 3 items, 6,000 gold), Hoard Gizzard (treasure 6). 1 brazier (400). |
| 7 | `room:west_gallery` | Gallery of Ancestors | 1248 × 384 | 0 | 512 | gallery | Busts of eaten worlds' kings on chitin plinths (dressing). 1 Noble patrol (slot 1). 3 wall braziers (400). |
| 8 | `room:banquet` | Banquet Hall | 1504 × 1536 | 0 | 896 | palace | A long bone table set with the remains of a feast (dressing). 2 Noble packs (slot 1), 1 Overseer. Hoard Gizzard (treasure 6). Lights: 3 hanging horn chandeliers (600) over the table, 2 braziers (500). |
| 9 | `room:seneschal` | Seneschal's Study | 1024 × 896 | 0 | 576 | gallery | The Seneschal (HH Noble C, named "the Seneschal", group 136, hp ×2) and 2 Nobles (HH Noble A). The west court lever (`lever:court_w`) behind his desk. Ichor cask (Intellect, ember orange). War Coffer (treasure 6). Lights: 2 braziers (450). |
| 10 | `room:ssekh_stair` | Bower Stair | 384 × 1088 | 0 → 384 (n) | 896 | gallery | 12 steps of 32 up to the north; basalt band to the step line. 1 wall brazier (400). |
| 11 | `room:ssekh` | Lady Ssekh's Bower | 1344 × 1120 | 384 | 896 | bower | Her apartments: hanging membrane veils, a bone couch, racks of fangs. 3 Noble Duellists (HH Noble B, placed, group 137). Hoard Gizzard (treasure 6, 3 items). Lights: 2 braziers (500), a lava basin (height 420, 450, [255, 100, 30]). The secret leaf to the Venom Closet is in the west wall. |
| 12 | `room:venom` | Ssekh's Venom Closet *(secret)* | 512 × 512 | 384 | 704 | bower | Secret (membrane leaf, perception 15). Ichor cask (Speed, violet). Breach Cache (treasure 6, 3 items). 1 brazier (350). |
| 13 | `room:east_gallery` | Gallery of Conquests | 1248 × 384 | 0 | 512 | gallery | Trophy weapons of eaten worlds' armies (dressing). 1 Noble patrol (slot 1). 3 wall braziers (400). |
| 14 | `room:guard_hall` | Hall of the Guard | 1504 × 1536 | 0 | 896 | palace | The court guard's barracks. 1 Lancer pack (slot 3), 1 Pit Lord (HH Pit Lord A, placed). War Coffer (treasure 6). Lights: 4 braziers (500). |
| 15 | `room:chamberlain` | Chamberlain's Office | 1024 × 896 | 0 | 576 | gallery | The Chamberlain (HH Noble C, named "the Chamberlain", group 138, hp ×2) and 2 Crown Lancers (HH Lancer C). The east court lever (`lever:court_e`). Hoard Gizzard (treasure 6). Lights: 2 braziers (450). |
| 16 | `room:xith_stair` | Observatory Stair | 384 × 1088 | 0 → 384 (n) | 896 | gallery | 12 steps of 32 up to the north. 1 wall brazier (400). |
| 17 | `room:xith` | Lord Xith's Observatory | 1344 × 1120 | 384 | 1152 | observatory | Open to the eclipse (`sky: true` over its middle, a horn-ribbed oculus round it): Xith's gun range and star chart. Targets on the east wall (scorched bone, dressing). 3 Noble Duellists with storm rifles (HH Noble B, group 139). Breach Cache (treasure 6). Lights: the eclipse's corona (none cast), 2 braziers (500), the gun racks' ember coils (2, 300, [255, 160, 80]). The secret leaf to the Gunroom is in the east wall. |
| 18 | `room:gunroom` | Xith's Gunroom *(secret)* | 512 × 512 | 384 | 704 | observatory | Secret (chitin leaf, perception 15). Racks of storm rifles. Hoard Gizzard (treasure 6, 3 items, 4,000 gold). 1 ember coil (350). |
| 19 | `room:w_down` | Kitchen Stair | 704 × 544 | 0 → -384 (e) | 448 | under | 12 steps of 32 down to the east from the Banquet Hall; ceiling falls with it. 1 wall brazier (350). |
| 20 | `room:cistern` | Court Cistern | 1600 × 1536 | -384 | -64 | under | Under the Hall of Petitions and the court's south half: the Black Ichor Pool, sunken 12-gon r 320 at (-1024, 4096), floor -448, black ichor (liquid), the rim (`deco:x_pool_black`); click `Hesper.blackIchorPool()`. Chitin pillars hold the court's floor (4, 8-gon r 96). 1 Kreegan pack (slot 2). Light: the pool (height -320, 800, [120, 200, 60], pulse 0.15), 1 brazier (350). |
| 21 | `room:mraal_pit` | Lord Mraal's Pit | 2016 × 1536 | -768 | -64 | pit | Painting d12_c. Mraal's fighting pit under the court: a sunken sand-and-ash floor at -768 ringed by a ledge at -384 (level: the pit's outer 320; inner pit rect(128, 3648, 1504, 4544)), bone railings, two flights of 12 steps down from the ledge (north-west and south-east corners). His beasts: 2 Cerberus (HH Hound D) and 4 Hellmaws (HH Hound C), group 134, in the pit. Lights: 4 fire bowls on the ledge (500), the pit's brazier ring (6 at height -700, 350). |
| 22 | `room:e_down` | Guard Stair | 704 × 544 | 0 → -384 (w) | 448 | under | 12 steps of 32 down to the west from the Hall of the Guard. 1 wall brazier (350). |
| 23 | `room:oubliette` | The Oubliette | 2048 × 1280 | -384 | -64 | under | Under the dais: cells of chained eaten champions (husks, dressing) along three walls. Jailers: 3 Harrowers (HH Harrower A, placed, group 140). Spoils Cage (treasure 6, 3 items). Lights: 2 braziers (400); the cells dark (ambient 20). |
| 24 | `room:mraal_den` | Mraal's Den | 1280 × 736 | -384 | -64 | pit | Mraal's trophy den off the pit: skulls of beasts he fed to his hounds, a cleaver rack. Hoard Gizzard (treasure 6, 3 items, 4,000 gold). 1 Cerberus (HH Hound D, group 134). 2 fire bowls (400). |
<!-- /rooms -->

### Outlines

<!-- outlines -->
| # | Outline points (x, y), counter-clockwise, or the build call |
| ---: | --- |
| 1 | `[[-768, -512], [768, -512], [768, 256], [-768, 256]]` |
| 2 | `[[-768, 288], [768, 288], [768, 2336], [-768, 2336]]` |
| 3 | `[[-1280, 2368], [1280, 2368], [1280, 3648], [-1280, 3648]]` |
| 4 | `[[-1536, 3680], [1536, 3680], [1536, 6240], [-1536, 6240]]` |
| 5 | `[[-768, 6272], [768, 6272], [768, 7296], [-768, 7296]]` |
| 6 | `[[-512, 7328], [512, 7328], [512, 7840], [-512, 7840]]` |
| 7 | `[[-2560, 2880], [-1312, 2880], [-1312, 3264], [-2560, 3264]]` |
| 8 | `[[-4096, 2368], [-2592, 2368], [-2592, 3904], [-4096, 3904]]` |
| 9 | `[[-4096, 3936], [-3072, 3936], [-3072, 4832], [-4096, 4832]]` |
| 10 | `[[-2976, 3936], [-2592, 3936], [-2592, 5024], [-2976, 5024]]` |
| 11 | `[[-3584, 5056], [-2240, 5056], [-2240, 6176], [-3584, 6176]]` |
| 12 | `[[-4128, 5376], [-3616, 5376], [-3616, 5888], [-4128, 5888]]` |
| 13 | `[[1312, 2880], [2560, 2880], [2560, 3264], [1312, 3264]]` |
| 14 | `[[2592, 2368], [4096, 2368], [4096, 3904], [2592, 3904]]` |
| 15 | `[[3072, 3936], [4096, 3936], [4096, 4832], [3072, 4832]]` |
| 16 | `[[2592, 3936], [2976, 3936], [2976, 5024], [2592, 5024]]` |
| 17 | `[[2240, 5056], [3584, 5056], [3584, 6176], [2240, 6176]]` |
| 18 | `[[3616, 5376], [4128, 5376], [4128, 5888], [3616, 5888]]` |
| 19 | `[[-2560, 3328], [-1856, 3328], [-1856, 3872], [-2560, 3872]]` |
| 20 | `[[-1824, 3328], [-224, 3328], [-224, 4864], [-1824, 4864]]` |
| 21 | `[[-192, 3328], [1824, 3328], [1824, 4864], [-192, 4864]]` |
| 22 | `[[1856, 3328], [2560, 3328], [2560, 3872], [1856, 3872]]` |
| 23 | `[[-1024, 4896], [1024, 4896], [1024, 6176], [-1024, 6176]]` |
| 24 | `[[0, 2560], [1280, 2560], [1280, 3296], [0, 3296]]` |
<!-- /outlines -->

## Connections

<!-- links -->
| From | To | Kind | Width | Where (x, y) | Note |
| --- | --- | --- | ---: | --- | --- |
| 1 Palace Portico | 2 Bridge of Fangs | door **critical** | 384 | 0, 272 | Horn double door onto the bridge (at 0). |
| 2 Bridge of Fangs | 3 Hall of Petitions | opening **critical** | 384 | 0, 2352 | The bridge's north end (at 0). |
| 3 Hall of Petitions | 4 The Court of Horns | gate (lever or event) **critical** | 512 | 0, 3664 | The Great Doors: open when both court levers are pulled; seal while a duel runs. |
| 4 The Court of Horns | 5 Treasury of the Court | sealed until the boss dies **critical** | 384 | 0, 6256 | Horn screen in the dais's back wall (sill 192); sinks when the third lord dies. |
| 5 Treasury of the Court | 6 The Crown Vault | secret door | 192 | 0, 7312 | Gilt-bone leaf; perception 18. |
| 3 Hall of Petitions | 7 Gallery of Ancestors | opening **critical** | 256 | -1296, 3072 |  |
| 7 Gallery of Ancestors | 8 Banquet Hall | door **critical** | 256 | -2576, 3072 |  |
| 8 Banquet Hall | 9 Seneschal's Study | door **critical** | 256 | -3584, 3920 |  |
| 8 Banquet Hall | 10 Bower Stair | opening | 256 | -2784, 3920 |  |
| 10 Bower Stair | 11 Lady Ssekh's Bower | opening | 256 | -2784, 5040 |  |
| 11 Lady Ssekh's Bower | 12 Ssekh's Venom Closet | secret door | 192 | -3600, 5632 | Membrane leaf; perception 15. |
| 3 Hall of Petitions | 13 Gallery of Conquests | opening **critical** | 256 | 1296, 3072 |  |
| 13 Gallery of Conquests | 14 Hall of the Guard | door **critical** | 256 | 2576, 3072 |  |
| 14 Hall of the Guard | 15 Chamberlain's Office | door **critical** | 256 | 3584, 3920 |  |
| 14 Hall of the Guard | 16 Observatory Stair | opening | 256 | 2784, 3920 |  |
| 16 Observatory Stair | 17 Lord Xith's Observatory | opening | 256 | 2784, 5040 |  |
| 17 Lord Xith's Observatory | 18 Xith's Gunroom | secret door | 192 | 3600, 5632 | Chitin leaf; perception 15. |
| 8 Banquet Hall | 19 Kitchen Stair | door | 256 | -2576, 3600 |  |
| 19 Kitchen Stair | 20 Court Cistern | opening | 256 | -1840, 3600 |  |
| 20 Court Cistern | 21 Lord Mraal's Pit | opening | 256 | -208, 4096 | Onto the pit's ledge (-384). |
| 21 Lord Mraal's Pit | 22 Guard Stair | opening | 256 | 1840, 3600 | From the ledge (-384). |
| 22 Guard Stair | 14 Hall of the Guard | door | 256 | 2576, 3600 |  |
| 20 Court Cistern | 23 The Oubliette | door | 256 | -624, 4880 |  |
| 21 Lord Mraal's Pit | 23 The Oubliette | door | 256 | 416, 4880 | From the ledge. |
| 21 Lord Mraal's Pit | 24 Mraal's Den | door | 256 | 640, 3312 | From the ledge. |
<!-- /links -->

Graph (critical path in bold; both lever wings in either order):

```
**1 Portico → 2 Bridge of Fangs → 3 Hall of Petitions → [both levers] (Great Doors) 4 Court: Ssekh, Mraal, Xith → (sealed) 5 Treasury**
**3 ↔ 7 Gallery of Ancestors ↔ 8 Banquet ↔ 9 Seneschal (lever W)**;  8 ↔ 10 Bower Stair ↔ 11 Ssekh's Bower ↔ (secret) 12 Venom Closet
**3 ↔ 13 Gallery of Conquests ↔ 14 Hall of the Guard ↔ 15 Chamberlain (lever E)**;  14 ↔ 16 Observatory Stair ↔ 17 Xith's Observatory ↔ (secret) 18 Gunroom
8 ↔ 19 Kitchen Stair ↔ 20 Cistern (Black Ichor Pool) ↔ 21 Mraal's Pit ↔ 22 Guard Stair ↔ 14
20 ↔ 23 Oubliette ↔ 21;  21 ↔ 24 Mraal's Den;  5 ↔ (secret) 6 Crown Vault
```

## Monsters

Map slots (W): slot 1 `HH Noble` tier 3 (A-C), 1-2, weight 40; slot 2 `HH Kreegan` tier 3 (Overseers), 2-3, weight
35; slot 3 `HH Lancer` tier 3, 2-3, weight 25. Placed: the bridge guards (Pit Fiend, Pit Tyrant, group 130), the two
heralds (Court Noble, group 135), the Seneschal and the Chamberlain (named Court Nobles, groups 136, 138) with their
escorts, Ssekh's three Duellists (137), Xith's three riflemen (139), Mraal's beasts (2 Cerberus, 4 Hellmaws and the
den's Cerberus, group 134), the oubliette's Harrower jailers (140), a Pit Lord in the guard hall, the three lords
(groups 131-133).

| Row | What | Level | Notes |
| --- | --- | --- | --- |
| `HH Noble A/B/C` | winged aristocrats, sidearm and blade | 100 / 112 / 125 | Crown tiers 90-125 (H-72); MAP2_CREATURES.md; Standard shield, `blink` on break |
| `HH Lady Ssekh` (boss) | twin fangs, fast melee, poison | 130 | blink `on_shield_break` and `on_hit_chance` 0.15; the first duel |
| `HH Lord Mraal` (boss) | cleaver, grounded, charge (`use_melee`, knockback 320) | 135 | blink only on shield break; the second duel |
| `HH Lord Xith` (boss) | storm rifle, `true_aim` bolts, keeps distance (`reposition`) | 140 | blink on shield break and `every_seconds` 10; the last duel |

About 60 monsters when the map fills (about 14 spawn markers, 30 placed), the three lords not counted.

## The boss: the three duels, step by step

1. **The Great Doors.** Both levers pulled (map variable `court_bolts` 2): `evt:doors_open` opens the doors, text
   "The Great Doors of the court swing open. Three thrones wait on the dais, and none is empty for long."
2. **The challenge.** The first step onto the duelling star (`plate:circle`, condition no duel running and a lord
   left): the Great Doors close and lock (`duel` set), the braziers flare, the next lord in order is revealed on its
   throne with the arcane-pulse effect (placed hidden: MM's Invisible group bit off, then hostile and aware) and
   steps down. Text per lord: Ssekh "Lady Ssekh uncoils from her throne. 'A little blood first, I think.'"; Mraal
   "Lord Mraal drops from his throne and the dais cracks. He does not speak."; Xith "Lord Xith rises last, rifle in
   hand. 'You have killed my peers. Now entertain me.'"
3. **The duel.** One lord at a time, nothing else in the court. Each lord has a Standard energy shield (W:
   grade `Standard`, opt-in in Hesper's own `shields.yml` only (H-76), regen after 6 s) and the `blink` modifier: on the shield's break (and the
   per-lord triggers in the table) a short teleport, `min_distance` 384, `max_distance` 768, `max_height_change` 224.
   **The blink stays in the arena:** the modifier picks only free spots the lord can see within those limits; while
   a duel runs the court is a closed room (the Great Doors locked, the treasury screen shut, no galleries, no other
   openings, the lava niches behind bone grilles that are solid faces), and the dais's 192 is the only floor within
   224 of the court's 0, so every spot it can pick is on the court floor or the dais. Each lord is leashed 1400 from
   its throne, so no lord stands in the doorway or kites to the doors.
4. **Between duels.** A lord's death (`evt:lord_<k>_dead`, timer 2 s, `kills: {group: 130 + k}`): text, shake 0.4,
   `duel` cleared, the Great Doors unlock and open; the next lord waits on its throne, hidden, until the party steps
   onto the star again. The party may rest, leave or come back.
5. **Order:** Lady Ssekh (west throne, the fast one) → Lord Mraal (east throne, the charger) → Lord Xith (centre
   throne, the marksman). The court teaches each: Ssekh punishes standing still, Mraal punishes standing in a line,
   Xith punishes hiding (true aim).
6. **Deposed.** The third death (`evt:court_deposed`, timer 2 s, once, all three groups dead): the horn screen in the
   dais's back wall sinks (mover, shake 0.6), text "The court is empty. Behind the thrones, the treasury opens." Lane
   W's kill hooks pay each lord's arms (Noble Fang from Ssekh, Mraal's cleaver, Xith's Sidearm, as the design page's
   rewards) and the last completes **Depose the Court**, sets `d12_cleared` 120042.

## Wiring list

`evt:arrive` (load, once: "The Forsaken Palace. The court still sits, though the kingdom it ruled was eaten long
ago."), `evt:exit`, `evt:bridge` (step on the bridge's middle plate, once: the Tyrant turns), `evt:lava_on/off/lava`
(the chasm's lava: Hesper lava damage while in it; the flights at both ends lead out), `evt:lever_w`, `evt:lever_e`
(switches; add 1 to `court_bolts`, text), `evt:doors` (locked text "The Great Doors are bolted from within the palace.
Two bolts, two keys." until both; "The doors are sealed while a lord fights." during a duel), `evt:doors_open`,
`evt:circle` (the challenge), `evt:lord_1..3_dead`, `evt:court_deposed`, `evt:treasury` (locked text "A screen of horn
behind the thrones. It does not move while the court sits."), `evt:court_spent` (load: with the Directive done, the
screen down, no lord revealed), `evt:pit_wake` (step on the pit's ledge, once: the beasts wake), `evt:black_pool`
(`Hesper.blackIchorPool()`), chests, the four casks (`Hesper.drinkCask('intellect' | 'personality' | 'speed' |
'luck')`).

Doors: `door:portico` (horn double door), `door:great` (the Great Doors, 512, lever-bolted, locked during duels),
`door:screen` (the treasury's horn screen, mover sinking 512, sealed), `door:banquet`, `door:seneschal`,
`door:guard`, `door:chamberlain`, `door:kitchen`, `door:guard_stair`, `door:oubliette_w`, `door:oubliette_e`,
`door:den` (jaw doors, open both ways), `door:vault`, `door:venom`, `door:gunroom` (`secret: true`).

## Directive hooks

- **Depose the Court** (W, new): `when: {killed: [lady_ssekh, lord_mraal, lord_xith]}` (all three), sets
  `d12_cleared` 120042, experience; each lord's own kill hook pays its arms.
- Black Ichor Pool: `Hesper.blackIchorPool()` in the Court Cistern.

## Paint targets (lane K2)

1. **d12_a, the Court of Horns** (4) = the concept painting: from inside the Great Doors at (0, 3780, eye) looking
   north over the star to the dais and the three thrones, the banners, the lava arches, the mirror floor.
2. **d12_b, the Bridge of Fangs** (2) from the portico's door at (0, 320, eye) looking north along the bone bridge
   over the lava to the Hall of Petitions' doors; the Pit Lords on the bridge.
3. **d12_c, Lord Mraal's Pit** (21) from the cistern's doorway on the ledge at (-160, 4096, -384 + eye) looking east
   down into the pit. Worth a fourth: Lord Xith's Observatory (17) under the eclipse from its stair head.

## Outdoor entrance

- **Where:** map 2's caldera north rim, north-east of the Hive-Ship crater, cell (114, 32) (map 2's layout,
  concept/map2/design.py, is authoritative).
- **Facing:** the door faces **west**, where the rim road from the west pass ends at (112, 32); the party climbs to
  it. The façade's long side still looks south over the crater, so the silhouette reads from the caldera floor.
- **Footprint:** a palace front 5 cells wide × 3 deep (2,560 × 1,536): a stepped façade of black chitin with gilded
  bone ribs and three horn spires (the thrones' echo, the middle one tallest, about 1,800 high), a portico 768 wide
  on the west end at the top of a 2-cell ramp or stair from the rim road's end. Keep 6 × 6 cells of rim clear behind it for the silhouette
  seen from the Shelf through the Crown Shield (H-71).

## Requests and open questions

- **W:** map row 9222, the slots, rows Noble A-C, Lady Ssekh, Lord Mraal, Lord Xith (MAP2_CREATURES.md) with their
  modifiers (blink numbers above, Mraal's charge, Xith's `true_aim` and `reposition`), a `Standard` shield grade,
  opt-in in Hesper's own shields.yml only (H-76), named placed nobles (the Seneschal, the Chamberlain), the Directive and the three arms rewards, the cask
  and pool hooks. **K7 (map 2):** the Nobles and the three lords (H-4 from `hes_nobles_claude`). **K6:**
  `hh_horn_throne` (three: a large centre, two side), gilded braziers on bone tripods, the bone feast table, busts.
  **T:** a gilded-bone variant of `hh_bone` (`hh_bonegilt`, the painting's gold trim on pilasters and ribs) and a
  gilt star inlay for the duelling floor (a picture texture 1792 across, or gilt `hh_obsflr` faces).
- **Engine check (E or K10, before the build):** that `blink` never picks a spot on another sector's floor through
  a closed door or a solid grille face; the plan relies on the court being a closed room during the duel.
- **Taken without asking:** the doors reopen between duels (no softlock, MM-style resting) rather than one sealed
  fight of three; the lords are placed hidden and revealed in turn (no summons, so names, leashes and kill hooks come
  from placements); the order Ssekh, Mraal, Xith by level; the lever pair on the Great Doors is the dungeon's puzzle
  instead of a key item (cheapest, uses the tested switch-and-map-variable pattern of D05's pyres).
