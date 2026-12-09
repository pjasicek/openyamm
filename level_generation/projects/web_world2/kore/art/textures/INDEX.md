# Kore face textures (lane T)

Every BLV and BModel face texture of Kore, frozen on 2026-12-05 (T0-2, plan 10.10). **Written by
`art/tools/kr_faces.py index` from [`faces.yml`](faces.yml): edit that file, never this one.** Lane D's kit reads
`faces.yml` by role; this page is for people. A face is added under a new key, never renamed.

**Names.** `kr_`, two letters of the set, up to five more: ten bytes at most, as BLV and ODM faces store them. The
name is also the master's name (`finished/<key>.png`), so no renaming step stands between art and package.

**Size** is world units of one repeat at one texel a unit; the x4 master is four times that (a 256 tile is a 1,024
pixel master, 2.5 m of wall). **Cut** is how the kit and the seam pass may cut a face (Hesper's classes,
`hesper_hive/maps/common.py`): `module u x v` has tile lines every u and v texels (0: none that way); `organic` has
none; `structural` is a strip shown whole across its short side; `special` is a picture laid whole (`fit`).
Pictures are painted at their opening's proportions: doors 256 x 256 for 384 x 384 openings (main doors 512 x 448
take them too), gates painted 6:5 for 768 x 640 and stored square (256 x 256; the cooker takes powers of two only),
the face's `fit` restoring the proportions.

**Glow and glass** (inventory A): `glowing` glows always; `glass` gives relief and reflection and glows at night
outdoors, always indoors. A class is not transparency. **Lay**: `translucent` faces are the map's choice
(`translucent_faces`, opacity times the texture's alpha): their alpha is 255 and the map gives the opacity in the
table, except the two panes, whose glazing bars are opaque and glass graded in the texture (64 and 192), laid at
opacity 1 so that lane P's outdoor glasshouses (where alpha is the opacity) take the same texture. `cutout` faces
have a clean alpha of 0 and 255 and are laid as ordinary faces.

**Placeholders** (until a face's art is finished): flat colours of `kore_data.py` `PALETTE` with the key, role and
size written on and the tile module drawn as thin lines, in the runtime tree
`work/runtime/worlds/kore/textures_x2/<key>.png` (x2: two pixels a unit). Finished faces replace them under the same
name (x4 `.oytex`, x2 `.png`, surface maps). Lane D's kit writes its own placeholders elsewhere, never over these.

**Install (lane W).** `world/source/deliveries.yml` copies `art/textures/work/runtime/worlds/kore/` (`textures_x4/`,
`textures_x2/`, `surface_materials_x4/` with `glow_kore.txt`) into the package's `worlds/kore/`. Masters go to
`assets_source/worlds/kore/textures_x4/` as each face is finished.

**Wave 0 status (T0-4, 2026-12-05).** Rime Alloy and Glasshouse are finished (34 faces, with relief, classes and
glow; `kr_ghalga` is wave 3): Codex masters through `kr_tex.py` (seam pass, alignment to the module, depth pass,
classes), the trims drawn from the wall master (`trims`), the irons cut from painted stacks (`unstack`), the panes
and the clear glass drawn (`panes`). Sheets: `output/kore/review/T/rime_alloy.png`, `glasshouse.png` (2 x 2
repeats), `repeat_<key>.jpg` (colour, relief, classes 3 x 3). In the game on MM6's sci-fi.blv as a stand-in:
`output/kore/review/T/testview_rime.jpg`, `testview_glass.jpg` (MM6's own lighting, brighter than Kore's will be).
Seen in `kr_p0.blv`: pending lane D's first build.

## Rime Alloy (`t01_rime_alloy`, wave 0)

Used by R00 the Rind (hull structures), D01, D02, D03, kr_p0.blv, lane P's hull structures.

| Key | Role | Size | Cut | Class | Glow | Lay | What | Where | State |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `kr_rawall` | wall | 256 x 256 tile | module 128 x 128 | bright_metal | none | opaque | bone-white alloy, four rounded panels per tile parted by inlaid cross lines, hairline cracks, faint stains | the set's main wall; beams, parapets | finished |
| `kr_racalm` | calm | 256 x 256 tile | module 256 x 256 | bright_metal | none | opaque | the same alloy, one large plain panel a tile with a faint inlaid border, almost no marks | large wall areas where kr_rawall reads busy; tall shafts | finished |
| `kr_rafrost` | wall | 256 x 256 tile | module 128 x 128 | bright_metal | none | opaque | kr_rawall's panels under hoar frost, short icicles along the lines | airlocks, hatch rooms, the cold upper halves | finished |
| `kr_ramoss` | wall | 256 x 256 tile | module 128 x 128 | bright_metal | none | opaque | kr_rawall's panels under moss and lichen, roots in the lines, warm | D01's lift lower half and Window gallery | finished |
| `kr_raice` | special | 256 x 256 tile | organic | glass | none | translucent 0.75 | blue ice, cracks and trapped bubbles, no panel lines | D03's east wall over the aurora, ice panels and door leaves with a shape frozen behind (burst tell), D14's Winter ring | finished |
| `kr_rafloor` | floor | 256 x 256 tile | module 128 x 128 | bright_metal | none | opaque | alloy deck plates, 2 x 2 a tile, worn walking line, frost in the seams | every Rime Alloy floor, ramps, landings | finished |
| `kr_ragrate` | floor | 256 x 256 tile | module 128 x 128 | bright_metal | glowing (the cyan light between the bars) | opaque | verdigris grating in 2 x 2 frames over cyan light | D03's coolant gallery and pump hall, the Fin crown | finished |
| `kr_radrawr` | wall | 256 x 256 tile | module 128 x 128 | bright_metal | glowing (each drawer's small index light) | opaque | a wall of frozen specimen drawers, 2 x 2 fronts a tile, frost behind each pane, a small cyan index light on each | D02's index hall, towers, thaw bay and stacks; the shelf movers | finished |
| `kr_radrred` | wall | 256 x 256 tile | module 128 x 128 | painted | none | opaque | kr_radrawr's drawers enamelled oxblood red, sealed, no lights | D02's sealed optional room (the one Kreegan drawer bank) | finished |
| `kr_racool` | wall | 256 x 256 tile | module 0 x 256 | bright_metal | glowing (the coolant behind the glass) | opaque | horizontal coolant pipes behind glass in an alloy frame, cyan coolant, valves | D02's tube gallery bands, D03's gallery walls and pump column | finished |
| `kr_ratrim` | trim | 256 x 64 trim | structural | bright_metal | glowing (the cyan strip in its middle channel) | opaque | alloy rail with a cyan light strip along its middle | wall tops, door frames, ledges, recess rims | finished |
| `kr_raslit` | trim | 256 x 32 trim | structural | bright_metal | glowing (the slot) | opaque | a narrow slot of cyan light in an alloy lip | the frame round every drop slab (the Rime Alloy drop tell) | finished |
| `kr_raslab` | ceiling | 256 x 256 tile | module 128 x 128 | bright_metal | none | opaque | ceiling panels with inset rims, a little frost | Rime Alloy ceilings; the underside of every drop slab | finished |
| `kr_rascan` | special | 256 x 64 trim | structural | glowing | glowing (all) | opaque | a bar of soft cyan scan light with a bright core | D01's three scan bars (mover faces) | finished |
| `kr_raplate` | special | 256 x 256 picture | special | bright_metal | glowing (the lamp ring) | opaque | a square hatch plate set in the deck, latches, a ring lamp, frost-free (the hatch tell) | D03-1's two plates (faces 1,024 square); any hatch ambush in the set | finished |
| `kr_rabulge` | special | 256 x 256 picture (painted 384:320) | special | bright_metal | none | opaque | a kr_rawall panel bulged and cracked from behind, scratched from inside, frost-free (the burst tell) | burst door leaves in Rime Alloy walls (D01-S, D02-3; 768 x 640 and 512 x 448) | finished |
| `kr_radoor` | door | 256 x 256 picture | special | bright_metal | glowing (the pilot light) | opaque | a round-cornered alloy hatch door, inset latch, a cyan pilot light, full rim | 384 x 384 doors | finished |
| `kr_rahatch` | gate | 256 x 256 picture (painted 384:320) | special | bright_metal | glowing (the pilot lights) | opaque | a heavy double pressure hatch, ribbed leaves, frost in the seam, two pilot lights | 768 x 640 gates (D01 2-3, 3-4) and main doors | finished |
| `kr_rahull` | wall | 256 x 256 tile | module 256 x 256 | bright_metal | none | opaque | weathered outer hull plate, one big plate a tile, pitted, ice in the seams | the Rind's hull structures (lane P's hull wall module may take it), outside faces | finished |
| `kr_raglass` | special | 256 x 256 tile | organic | glass | none | translucent 0.12 | clear glass, faint frost veils, nearly no colour | the Great Skylight's eight wedges, D01's Window gallery pane, kr_p0's glass | finished |
| `kr_ragird` | trim | 256 x 256 tile | module 256 x 128 | patina | none | opaque | a plain verdigris bronze girder plate: rivet rows along the top and bottom edges, a weld seam through the middle | D01's and D02's ceiling rails (the rail beam's sides and underside), girders | placeholder |

## Glasshouse (`t02_glasshouse`, wave 0)

Used by D04, D07, D09 (flooded), lane P's outdoor glasshouses.

| Key | Role | Size | Cut | Class | Glow | Lay | What | Where | State |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `kr_ghtile` | wall | 256 x 256 tile | module 64 x 64 | painted | none | opaque | white enamel tiles, crazed glaze, moss in some joints | the set's main wall above the dado | finished |
| `kr_ghcalm` | calm | 256 x 256 tile | module 64 x 64 | painted | none | opaque | the same white tiles, clean, almost no marks | large wall areas, domes' drums | finished |
| `kr_ghdado` | wall | 256 x 256 tile | module 64 x 64 | painted | none | opaque | green glazed tiles, crazed, darker in the joints | the lower 256 of every tiled wall, kr_ghtrim laid along its top | finished |
| `kr_ghrib` | trim | 256 x 64 trim | structural | painted | none | opaque | white-painted cast iron rib, rivets, flaking paint | ribs, arches, mullion beams, the dome's frame | finished |
| `kr_ghpane` | special | 256 x 256 tile | module 128 x 256 | glass | none | translucent 1.0 (alpha 255 / 64) | white glazing bars (opaque) round clear panes (alpha about 0.25), a bar every 128 across and 256 up | glass roofs, walls and domes over sky faces; lane P's outdoor glasshouses (graded alpha) | finished |
| `kr_ghfog` | special | 256 x 256 tile | module 128 x 256 | glass | none | translucent 1.0 (alpha 255 / 192) | kr_ghpane's bars round fogged panes with algae and condensation (alpha about 0.75) | the Orchid house roof; the fogged pane of D04-2 (the burst tell) | finished |
| `kr_ghbed` | wall | 256 x 128 tile | module 64 x 128 | painted | none | opaque | a raised bed's wall: white and green tile under a stone coping, ferns spilling over the top edge; laid once up from the floor | raised beds, tier risers, planter walls | finished |
| `kr_ghchan` | special | 256 x 256 tile | module 64 x 64 | painted | none | opaque | green-blue tiled bed and sides of a water channel, a little algae | channels, the Lily tank's bed and walls under water | finished |
| `kr_ghflag` | floor | 256 x 256 tile | organic | stone | none | opaque | wet irregular flagstones, moss in the joints | every Glasshouse floor | finished |
| `kr_ghtrim` | trim | 256 x 64 trim | structural | painted | none | opaque | green-painted iron trim with a rolled edge and rivets | wall tops, ceiling edges, door frames | finished |
| `kr_ghdoor` | door | 256 x 256 picture | special | painted | none | opaque | a green-painted iron door, glazed upper half (opaque fogged glass), brass handle | 384 x 384 doors and main doors | finished |
| `kr_ghgate` | gate | 256 x 256 picture (painted 384:320) | special | painted | none | opaque | a double iron gate with glazed fanlight (opaque fogged glass), fern-pattern ironwork | 768 x 640 gates (D04 4-6) | finished |
| `kr_ghcover` | special | 256 x 256 picture | special | painted | none | opaque | a round iron planter cover in a stone rim, soil showing through its grille | covers of sunk planters (a hatch ambush's plates, D04-1's last resort) | finished |
| `kr_ghalga` | wall | 256 x 256 tile | module 64 x 64 | painted | none | opaque | kr_ghtile under green algae and silt (the flooded set) | D09's walls below the waterline | finished (wave 3) |

## Heartwood (`t03_heartwood`, wave 2)

Used by D06, the root cellars.

| Key | Role | Size | Cut | Class | Glow | Lay | What | Where | State |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `kr_hwbark` | wall | 256 x 256 tile | organic | wood | none | opaque | deep ridged bark | the set's main wall, ceilings | finished |
| `kr_hwsap` | calm | 256 x 256 tile | organic | wood | none | opaque | pale sapwood with faint growth rings | large walls, cut faces | finished |
| `kr_hwroot` | special | 256 x 256 tile | module 128 x 128 | wood | none | cutout | a lattice of roots, open between (clean alpha) | screens, railings, root walls seen through | finished |
| `kr_hwambr` | special | 256 x 256 tile | organic | glass | glowing (all) | translucent 0.8 | amber sap window, bubbles and a dark seed inside | sap windows, the Sap cistern's glow | finished |
| `kr_hwfung` | special | 256 x 128 tile | module 128 x 0 | wood | none | opaque | the tops and edges of shelf-fungus steps | fungus steps and ledges | finished |
| `kr_hwflor` | floor | 256 x 256 tile | organic | wood | none | opaque | a floor grown in one piece, swirling grain | every Heartwood floor | finished |
| `kr_hwmoss` | floor | 256 x 256 tile | organic | foliage | none | opaque | grown floor under moss | the ring ramp's edges, the crown | finished |
| `kr_hwseam` | ceiling | 256 x 256 picture | special | wood | none | opaque | a loose ceiling seam with cables hanging out (the drop tell) | round every Heartwood drop slab | finished |
| `kr_hwtrim` | trim | 256 x 64 trim | structural | wood | none | opaque | a band of twisted root | wall tops, ledges, frames | finished |
| `kr_hwdoor` | door | 256 x 256 picture | special | wood | none | opaque | a door of grown wood, bark rim | 384 x 384 doors | finished |
| `kr_hwgate` | gate | 256 x 256 picture (painted 384:320) | special | wood | none | opaque | a double gate of grown wood, roots across it | 768 x 640 gates | finished |

## Comb (`t04_comb`, wave 2)

Used by D05, the comb spires.

| Key | Role | Size | Cut | Class | Glow | Lay | What | Where | State |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `kr_cbcell` | wall | 256 x 256 tile | organic | painted | none | opaque | open hexagonal wax cells | the set's main wall | finished |
| `kr_cbcap` | special | 256 x 256 tile | organic | glass | glowing (all) | translucent 0.85 | capped cells lit from behind, shapes inside | lit walls, the burst tell (shapes through wax) | finished |
| `kr_cbprop` | wall | 256 x 256 tile | organic | stone | none | opaque | dark propolis arch stone | arches, piers, frames | finished |
| `kr_cbflor` | floor | 256 x 256 tile | organic | painted | none | opaque | worn wax floor | every Comb floor | finished |
| `kr_cbwax` | calm | 256 x 256 tile | organic | painted | none | opaque | plain wax wall | large areas, ceilings | finished |
| `kr_cbfram` | trim | 256 x 64 trim | structural | painted | glowing (the cyan light) | opaque | wax over an alloy frame with a cyan light | trims, door frames | finished |
| `kr_cbroyl` | wall | 256 x 256 tile | organic | painted | none | opaque | royal cell wall, deeper and richer | the Royal cell | finished |
| `kr_cbdoor` | door | 256 x 256 picture | special | painted | none | opaque | a wax door over a frame | 384 x 384 doors | finished |
| `kr_cbgate` | gate | 256 x 256 picture (painted 384:320) | special | painted | none | opaque | a double wax gate in propolis | 768 x 640 gates | finished |

## Granary (`t05_granary`, wave 3)

Used by D08, D11, D12, the silos.

| Key | Role | Size | Cut | Class | Glow | Lay | What | Where | State |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `kr_grflut` | wall | 256 x 256 tile | module 32 x 0 | painted | none | opaque | fluted cream ceramic, flutes upright every 32 | the set's main wall | finished |
| `kr_grcalm` | calm | 256 x 256 tile | module 256 x 256 | painted | none | opaque | plain cream ceramic, faint panel line | large walls | finished |
| `kr_grband` | trim | 256 x 64 trim | structural | patina | none | opaque | brass band going green | trims, wall bands, frames | finished |
| `kr_grtile` | floor | 256 x 256 tile | module 64 x 64 | painted | none | opaque | threshing tile with chaff | floors | finished |
| `kr_grseed` | floor | 256 x 256 tile | organic | earth | none | opaque | seed drift | drifts, heaps | finished |
| `kr_grbelt` | special | 256 x 64 trim | module 64 x 0 | patina | none | opaque | bronze-link belt | conveyor faces | finished |
| `kr_grvent` | wall | 256 x 256 tile | module 128 x 128 | painted | glowing (amber daylight through the slats) | opaque | slatted vent with leaves caught in it, amber daylight through (the light of every Granary room) | vent bands in every room | finished |
| `kr_grpier` | special | 128 x 256 tile | module 128 x 0 | painted | none | opaque | fluted pillar shaft with a brass collar | piers, pillars | finished |
| `kr_grroof` | ceiling | 256 x 256 tile | module 128 x 128 | painted | none | opaque | roof panel | ceilings, D11's falling roof | finished |
| `kr_grgrat` | floor | 256 x 256 tile | module 32 x 32 | iron | none | cutout | iron grate floor, open between (clean alpha) | D12's sieve decks | finished |
| `kr_grchaf` | floor | 256 x 256 tile | organic | earth | glowing (dim gold) | opaque | heaped chaff glowing dim gold | D12's Chaff pit floor | finished |
| `kr_grdoor` | door | 256 x 256 picture | special | patina | none | opaque | a ceramic door with brass bands | 384 x 384 doors | finished |
| `kr_grgate` | gate | 256 x 256 picture (painted 384:320) | special | patina | none | opaque | a double silo gate, brass and ceramic | 768 x 640 gates | finished |

## Rot (`t06_rot`, wave 3)

Used by D10, the Midden.

| Key | Role | Size | Cut | Class | Glow | Lay | What | Where | State |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `kr_rtloam` | calm | 256 x 256 tile | organic | earth | none | opaque | loam bound with white mycelium | the set's main and calm wall | finished |
| `kr_rtveil` | special | 256 x 256 tile | organic | foliage | none | translucent 0.6 | fungus veil, lace-like | veils across openings | finished |
| `kr_rtcaps` | wall | 256 x 256 tile | organic | earth | glowing (the caps) | opaque | wall of glowing caps | the Glowcap cathedral, lit walls | finished |
| `kr_rtstone` | wall | 256 x 256 tile | organic | stone | none | opaque | wet stone | old walls, steps | finished |
| `kr_rtcomp` | floor | 256 x 256 tile | organic | earth | none | opaque | compost floor with small bones | every Rot floor | finished |
| `kr_rtsacs` | wall | 256 x 256 tile | organic | painted | none | opaque | wall of spore sacs | sac walls (destructible sacs) | finished |
| `kr_rtroot` | ceiling | 256 x 256 tile | organic | wood | none | opaque | root ceiling | every Rot ceiling | finished |
| `kr_rttrim` | trim | 256 x 64 trim | structural | wood | none | opaque | a band of matted roots | wall tops, frames | finished |
| `kr_rtdoor` | door | 256 x 256 picture | special | wood | none | opaque | a door of woven roots | 384 x 384 doors | finished |
| `kr_rtgate` | gate | 256 x 256 picture (painted 384:320) | special | wood | none | opaque | a double gate of woven roots and fungus | 768 x 640 gates | finished |

## Sunworks (`t07_sunworks`, wave 4)

Used by D13, D14.

| Key | Role | Size | Cut | Class | Glow | Lay | What | Where | State |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `kr_swgold` | wall | 256 x 256 tile | module 128 x 128 | bright_metal | none | opaque | alloy inlaid with gold lines | the set's main wall | finished |
| `kr_swcalm` | calm | 256 x 256 tile | module 256 x 256 | bright_metal | none | opaque | plain alloy, one fine gold border | large walls | finished |
| `kr_swmirr` | wall | 256 x 256 tile | module 128 x 128 | bright_metal | none | opaque | mirror plates in brass frames | mirror walls | finished |
| `kr_swcomb` | wall | 256 x 256 tile | organic | bright_metal | glowing (the light leaks) | opaque | dark honeycomb back of a sky panel with light leaks | the backs of the sky panels | finished |
| `kr_swgril` | wall | 256 x 256 tile | module 64 x 64 | iron | none | opaque | heat-blued grille | grilles, vents | finished |
| `kr_swdeck` | floor | 256 x 256 tile | module 64 x 64 | bright_metal | none | opaque | perforated gantry plate | every Sunworks floor | finished |
| `kr_swpane` | floor | 256 x 256 tile | module 256 x 256 | glass | none | translucent 0.2 | glass floor pane in a gold frame | glass floors over the decks | finished |
| `kr_swring` | trim | 256 x 64 trim | structural | patina | none | opaque | brass orrery ring with gear teeth | trims, rings | finished |
| `kr_swseam` | trim | 256 x 32 trim | structural | bright_metal | glowing (the seam) | opaque | gold seam inlay that glows | the light of D14's halls and D13's decks | finished |
| `kr_swshut` | wall | 256 x 256 tile | module 0 x 32 | bright_metal | none | opaque | shutter slats | shutters | finished |
| `kr_swfrst` | wall | 256 x 256 tile | module 128 x 128 | bright_metal | none | opaque | kr_swgold under frost | D14's Winter ring | finished |
| `kr_swdoor` | door | 256 x 256 picture | special | bright_metal | none | opaque | a gold-inlaid alloy door | 384 x 384 doors | finished |
| `kr_swgate` | gate | 256 x 256 picture (painted 384:320) | special | bright_metal | none | opaque | a double gate with a sun disc in gold | 768 x 640 gates | finished |

## Structures (lane P's names, 2026-12-05) (`t01_rime_alloy`, wave 1)

Used by lane P's deck structures: the hull wall and its ribs, the terrace rail, the hedges, the broken sky panel over the Fall (P11).

| Key | Role | Size | Cut | Class | Glow | Lay | What | Where | State |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `kr_hullpn` | wall | 512 x 512 tile | module 256 x 256 | bright_metal | none | opaque | the deck wall's inner face: big bone-white alloy hull panels, inlaid seams, weathered | kr_hull_wall, kr_terrace_rail | finished |
| `kr_hullms` | wall | 512 x 512 tile | module 256 x 256 | bright_metal | none | opaque | kr_hullpn's panels with moss climbing from the foot (the wall's lower third) | kr_hull_wall's lower third | finished |
| `kr_hulltr` | trim | 512 x 128 trim | structural | bright_metal | none | opaque | the hull wall's plinth and cornice band: alloy mouldings | kr_hull_wall plinth and cornice, kr_terrace_rail | finished |
| `kr_hullrb` | special | 256 x 512 tile | structural | bright_metal | none | opaque | a hull rib: a long bone-white alloy strut with a seam down its middle | kr_hull_wall_rib | finished |
| `kr_hedgewl` | special | 256 x 256 tile | organic | foliage | none | cutout | clipped hedge leaves, its top edge cut by alpha into a leafy fringe; laid once up a side | kr_hedge_wall's sides | finished |
| `kr_hedgetp` | special | 256 x 256 tile | organic | foliage | none | opaque | the clipped top of a hedge seen from above | kr_hedge_wall's top | finished |
| `kr_hedgebr` | special | 256 x 256 tile | organic | foliage | none | cutout | a thin brown sparse hedge, branches showing, top edge cut by alpha (the breakable one) | kr_hedge_wall_thin | finished |
| `kr_railblk` | special | 64 x 64 tile | organic | painted | none | cutout | nothing: fully transparent (lane P's invisible collision plane between balusters; `kr_railblock` is 12 bytes, a face name holds ten) | kr_terrace_rail's blockers | placeholder |
| `kr_skypn` | special | 512 x 512 tile | module 512 x 512 | painted | none | opaque | a sky panel seen from below, the vault's colour with its seam at the edges (matches kr_sky_seams) | kr_fall_panel's underside | finished |
| `kr_skybrk` | special | 256 x 256 tile | organic | bright_metal | none | opaque | the panel's torn skin: honeycomb backing, the dark outside | kr_fall_panel's broken edge and backing | finished |

## The Rind's ground keys (lane D's request, 2026-12-05 19:00) (`t01_rime_alloy`, wave 1)

Used by kr_rind.blv's floor faces drawn as terrain (maps/rind/atmosphere.yml `ground`): each key selects one layer of art/terrain/INDEX.md "The Rind's ground"; never laid on a wall, never seen as a face (the placeholder carries the layer's mean colour for Studio and the bake).

| Key | Role | Size | Cut | Class | Glow | Lay | What | Where | State |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `kr_rgice` | floor | 256 x 256 tile | organic | glass | none | opaque | the Rind's blue ice ground (terrain layer `ice`, kr_rindice) | kr_rind.blv floors: the Limb's shelves, the Drift, round the blisters | placeholder |
| `kr_rgcrust` | floor | 256 x 256 tile | organic | earth | none | opaque | the Rind's snow crust (terrain layer `snow_crust`, kr_crust) | kr_rind.blv floors: the Dock's and courts' snow, the mast field | placeholder |
| `kr_rgplate` | floor | 256 x 256 tile | module 256 x 256 | bright_metal | none | opaque | bare hull plate (terrain layer `hull_plate`, kr_hullplate) | kr_rind.blv floors: the cleared way, bare plate | placeholder |
| `kr_rgtrack` | floor | 256 x 256 tile | module 256 x 256 | bright_metal | none | opaque | the heated track: hull plate darker, no ice (terrain layer `heated_track`) | kr_rind.blv floors: the heated track of rind_v2 | placeholder |

## Liquids (no art: the liquid renderer draws them, rows in `../liquids_kore.yml`)

| Key | Kind | Where |
| --- | --- | --- |
| `kr_honey` | tar | D05's honey channels and the Royal cell's ring (shallow, slows the party to half speed; lit by the room) |
| `kr_sap` | lava | D06's Sap cistern: glowing amber sap, self-lit, not swum (added 2026-12-05, wave 2) |
| `kr_coolant` | lava | D03's coolant channels and moat (hurts); a cold cyan self-lit look |
| `kr_water` | water | clear see-through water, faces only (lane D: D04's Lily tank, D09's cisterns, kr_p0's pool) |
| `kr_dwater` | water | the decks' shallow water, opaque, terrain and faces (lane O) |
