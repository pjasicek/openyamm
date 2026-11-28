# Lane K3b: dungeon plans for map 2 (D08-D14)

Owner: a Claude agent of the Hesper program. No heavy jobs. Same form as lane K3 (lanes/K3.md): per dungeon
`maps/<key>/PLAN.md`, `plan.py` (exact outlines; `plan_draw.run` checks openings, overlaps at one height and
reachability, draws `plan.svg`/`plan.png` and rewrites the PLAN.md tables), plus `maps/MAP2_CREATURES.md` (families,
rows, routes). Decisions read: H-32, H-59, H-68-H-71 and every earlier row; lessons from lanes KD/KD2.

## State

2026-11-25 19:40: **done**, revised to the decider's rulings H-72 to H-76 and to map 2's layout (entrance cells from
`concept/map2/design.py`, authoritative for outdoor positions). Every plan.py reruns with no ERROR; map-1 SVGs unchanged.
2026-11-25 19:00: first version done. Seven plans written (by five forks of this lane, each owning only its own
`maps/<key>/`); every plan.py runs with no ERROR; casks match the allocation below; one Black Ichor Pool each.

## Shared allocations (proposals for W/K10 and the map-2 layout)

| | D08 Hellforge | D09 Hellwyrm Roost | D10 Storm Spire | D11 Demon Gate | D12 Forsaken Palace | D13 Hive-Ship | D14 Brood Throne |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Size | M | M (optional, hardest M) | M (vertical) | M | M | L (60-70 rooms) | L (finale) |
| Map row / stem | 9218 `hh_d08.blv` | 9219 `hh_d09.blv` | 9220 `hh_d10.blv` | 9221 `hh_d11.blv` | 9222 `hh_d12.blv` | 9223 `hh_d13.blv` | 9224 `hh_d14.blv` |
| Cleared bit | 120038 | 120039 | 120040 | 120041 | 120042 | 120043 | 120044 |
| Directive | Bank the Forge | Slay the Matriarch (optional) | Ground the Storm (Ward III, bit `ward3` 120071) | Shut the Gate | Depose the Court | Kill the Ship | End the Brood (`cleansed` 120060) |
| Casks (+4) | Might, Endurance, Accuracy, Speed | Might, Intellect, Endurance, Luck | Intellect, Personality, Accuracy, Speed | Might, Personality, Endurance, Luck | Intellect, Personality, Speed, Luck | all seven + Accuracy | all seven + Might |
| Map-2 cell (design.py MAP['dungeons'], y south) | west cliff, (38, 68) | Wyrm cliffs, (44, 32) | offshore at the rib causeway's east end, (130, 103) | caldera west, (86, 42) | caldera north rim, (114, 32) | the crater, (104, 46) | north-east, (120, 44), sealed until the reactor dies; also entered from D13's reactor |

Casks: 36 on map 2 (M 4 each, L 8 each, map 1's split); one Black Ichor Pool in every map-2 dungeon (all are M or L).
Chests as on map 1: Hoard Gizzard, War Coffer, Breach Cache, Spoils Cage; treasure 6 throughout (map 2 is endgame),
boss rewards through W's kill hook (H-12). Map 2's arrival is the south-west corner (H-69), the Crown in the
north-east behind its cliffs and lava (H-71); the cells above are map 2's layout's.

## Done

- `maps/plan_draw.py`: opt-in `panels` (one plan per floor range at one scale, for stacked levels), `panel_columns`,
  `bands` (a plan's own height colours), critical path in runs. Map-1 plans redraw byte-identical SVGs (checked).
- `maps/MAP2_CREATURES.md`: levels, existing families reused, 21 new rows with one-line specs and routes, must-be-new
  list (Hive Queen; Hellwyrm family + Cinder Matriarch).

- The seven plans ([d08](../maps/d08/PLAN.md) ... [d14](../maps/d14/PLAN.md), each with plan.py, plan.svg, plan.png):

| Dungeon | Rooms (secret) | Footprint | Floors | Paint targets | Outdoor entrance |
| --- | --- | --- | --- | --- | --- |
| D08 The Hellforge (M) | 28 (2) | 10,898 × 11,808; 41.9 M | 0, -384, -768, -1152 | Smelting Floor, Anvil Hall, West Capacitor Bay | faces east onto the cliff road, 3 × 1.5 cells, (38, 68) |
| D09 Hellwyrm Roost (M, optional) | 23 (2) | 8,736 × 9,216; 38.9 M | 0, -256, -512, -1024; lava -1280 | the Roost, Whelp Warrens, Lava Falls Grotto | cave mouth facing south, 2 × 2 cells, (44, 32) |
| D10 Storm Spire (M) | 29 (2) | 5,524 × 3,712 × 4,608 high; 36.8 M | 0 to 3,584 in steps of 512 | Coil Well, Relay Room, Chitin Ramp, Storm Crown | hatch facing west onto the causeway, islet 8 × 8 cells, (130, 103) |
| D11 The Demon Gate (M) | 26 (2) | 9,536 × 8,096; 39.0 M | -384, 0, 384 | Gate Yard, South-West Anchor, Cradle Hall | faces south onto the west-pass road, (86, 42) |
| D12 The Forsaken Palace (M) | 24 (3) | 8,256 × 8,352; 39.2 M | -768, -384, 0, 192, 384 | the Court, Bridge of Fangs, Mraal's Pit | faces west onto the rim road's end, façade south, (114, 32) |
| D13 The Hive-Ship (L) | 65 (6) | 11,136 × 7,424; 87.7 M | 0, -768, -1536 (three decks), Descent -2304 | Reactor Heart (two cameras), Bio-forge, North Hull Walk, Shell Crack | torn bow at the south end facing south, hull about 14 × 9 cells, (104, 46) |
| D14 The Brood Throne (L, finale) | 55 (4) | 12,672 × 15,680; 88.1 M | 0 to -4,736 (crust, root caverns, throne) | Brood Throne, Root Nexus, Tar Fens, Seam Hall, Court of Husks | from D13's Descent, and a 3 × 3-cell shaft, cage door facing west, (120, 44) |

- The forks' fix: `svg_panels` takes a critical path given as runs (map-1 SVGs still byte-identical).
- MM6's Hive measured for D13 (hive.blv: 81 sectors, 17,184 × 25,274, 84.9 M of floor): D13 sits at the Hive's own
  floor area, 1.8 × Baa.

## Next

- Review (orchestrator/decider), then builders write gen.py per dungeon once map 2 starts (H-32).

## Rulings folded in (decider, 2026-11-25)

- **H-72 levels:** Shelf packs from 100-110, Crown tiers 90-125, bosses 125-145 (Forgemaster 130, Conductor 135,
  Matriarch 140, Gatekeeper 135, Ssekh/Mraal/Xith 130/135/140, Hierarch 145), the Hive Queen alone at 160.
- **H-73 routes:** new only for the Hive Queen and the Hellwyrm family; silhouette lines for the seven named bosses in
  MAP2_CREATURES.md.
- **H-74:** D08's Forgemaster has no shield: each living column heals him 1 % every 4 s (`Hesper.forgeHeal()`, green
  arcs). D13: the four conduits moved out of the throne room to remote rooms on all three decks (Shell Crack, under
  the Trophy Hold, Spore Hold, Incubator Hold), "n of 4" in any order; the fourth death drops the shield and opens both
  throne irises; the fight is a duel (Noble summons, cap 4, falter at 1/3). D14's egg-sac shield stays.
- **H-75:** sizes kept. D14 straightened as a descent: the Root Gate needs two hearts (Tar Fens, Brood Nurseries),
  each one passage off the Nexus; the Marrow Pits are an optional side cavern.
- **H-76:** the Standard grade is opt-in in Hesper's shields.yml only.

## Open questions (option taken, cheapest to undo)

- Map rows 9218-9224 and the cleared bits 120038-120044 follow map 1's pattern (120030 + dungeon number).
- Map-1 families placed on map 2 (Pit Lords 75-95, machines 50-85, Kreegan, Brood ...) sit below the H-72 bands: the
  plans ask W for Crown/Shelf tiers in new blocks or a level floor per map; map 1's rows never change.
- A tier row has one level; where two plans state different numbers for one tier, W picks one.
- D08 conveyors static (no moving-belt support found); the guaranteed Kreegan weapon is paid by the kill hook.
- D09 crumbling: six destructible floor pieces (four bridges, two perches, 400 hp); monsters cannot damage
  destructibles, so a map script breaks the piece under the party after each breath (2 s warning); the shore, one
  bridge, the central perch and the crown ledge never crumble; the Slag Tunnel leads out of the lava.
- D10: one tall Coil Well the ramps wrap round; straight half-turn ramps (the opening check wants straight walls);
  slits as sky wall panels (fallback: glowing panels); the turrets die with Ward III (fallback: turn friendly, go dark);
  a Grounding Rod teleport takes the party down after the Ward.
- D11 surges are timed summons (one wave per 30 s, anchors left + 1, capped at 12 alive), not spawn slots; bosses in
  D11 and D12 are placed hidden and revealed.
- D12: two court levers (not a key item) open the Great Doors; the court seals during each duel. To check before the
  build: `blink` must not land beyond closed doors or grille faces.
- D13 uses Hesper's `hh_*` Hive-style textures, not MM6's own `hv*`; the reactor dies after the Hierarch (his death
  opens its cage). Unconfirmed: whether the Studio builds the three-deck atrium as one sector (fallback: three
  stacked sectors).
- D14: the Queen's shield is raised at 70 % by her behaviour (fallback: linked from load); the finale cinematic plays indoors and the sky change is seen when the Ascent Root lands the
  party in the crater (map 2 plays a one-time sky cinematic); the way home is a transition.

## Requests

- **W/K10:** the rows in MAP2_CREATURES.md, map rows, Directives and bits above, `Hesper.wardBroken(3)` doing the
  H-70 sky and weather swap on map 2.
- **Map-2 layout lane:** each PLAN.md's "Outdoor entrance" section (facing, footprint, cell); D14's crater shaft and
  the cleansed-sky cinematic on landing.
- **K6:** the props and destructibles listed in MAP2_CREATURES.md "Added by the plans". **K7-type lanes:** the
  creature routes there. **T:** `hh_bonegilt`, `hh_portal`.
