# Kore's look, locked (lane T, T0-3)

Written 2026-12-05 for the orchestrator's acceptance. It binds every map, texture, sky and picture of Kore from
wave 0 on. Its numbers are in [`ranges.yml`](ranges.yml), read by `art/tools/look_metrics.py`; its targets are the
intended views (`views/README.md`, K-34) and the paint-overs accepted into [`paintovers/`](paintovers/).

## 1. The direction

Kore is a beautiful place with nobody in it, kept by machines that do not know they can stop: an Ancient nursery
ship sealed under its own frozen air. The user asked for a world that is **not Kreegan-dark**: the atmosphere, tile
sets, dungeons, weather and skies are its own, rooms are **spacious**, and the difficulty is Hesper's. The art
direction is `art/STYLE.md`: matte gouache and oil, a hand-painted animation background, clean values, restrained
natural colour with one or two accents a view, quiet and slightly eerie. Never candy or pastel, glitter, rainbows,
lens flares, neon, god-ray overload or flowers on every metre; never houses, furniture or ruins of people; never
night inside the ship before the ending.

What the views' numbers say (`views/metrics.md`): **Kore is mid-key and restrained.** Means sit between 70 and 157
of 255; almost nothing is blown out anywhere (at most 7 % of a frame over 215, usually under 1 %); only the Rind,
the cold Rime Alloy rooms and the Sunworks' black space have real darkness; Firstleaf's saturation stops at about
0.45 (the guard against the candy look); Lastleaf and the Comb are the saturated places, warm.

## 2. How a picture is judged

1. **The view wins.** Each map is built to its intended views, from the views' own cameras (the tour shots of
   `views/tours/<map>.tour.yml`, copied unchanged). Where a view and an older concept painting disagree, the view
   wins; the concept paintings keep two jobs, the skies `s01` to `s06` and mood.
2. **The sheet.** Every round of visual work ends with the side-by-side sheet: the view's painting left, an accepted
   paint-over (if one exists) in the middle, the game's capture (HUD off, its middle 1350 by 900) right, the look
   numbers under each: `look_metrics.py --sheet <out.jpg> --pair <label> views/raw/<id>.png <capture>` (lanes O
   and D's `sheet.py` call its `sheet()`). The worker reads it first, then the orchestrator.
3. **The numbers are a floor, not the goal.** A capture must sit inside its place's ranges (section 3) and near its
   own painting (`pair` in `ranges.yml`: mean within 25, share under 40 within 15 points, share over 215 within 4,
   saturation within 0.12, darkest cell within 30). A frame can pass and still look wrong: the eye decides. Never
   meet a range with fog or post-processing: fix the sky, the materials, the bake or the lights.
4. **Seen in the game.** Nothing is done that was only looked at as an image (Hesper's first textures and skies were).

## 3. Ranges per place

From the views measured whole, widened for a game frame (the method is in `ranges.yml`'s header). Mean is sRGB luma
0 to 255; dark the share under 40; bright the share over 215; cell the darkest of a 16 x 9 grid (a high darkest cell
means flat, even light).

| Place | Views | Mean | Dark at most | Bright at most | Saturation | Darkest cell at most |
| --- | --- | --- | --- | --- | --- | --- |
| Firstleaf | 12 | 98 to 157 | 8.5 % | 7.3 % | 0.15 to 0.47 | 105 |
| Lastleaf | 12 | 74 to 139 | 9.6 % | 3.5 % | 0.34 to 0.71 | 98 |
| The Rind | 7 | 56 to 118 | 46 % | 3.4 % | 0.16 to 0.42 | 66 |
| Rime Alloy rooms | 11 | 60 to 150 | 50.6 % | 7.7 % | 0.02 to 0.40 | 104 |
| Glasshouse rooms | 11 | 79 to 165 | 6.8 % | 8.6 % | 0.08 to 0.52 | 96 |
| Comb rooms | 4 | 73 to 126 | 7.4 % | 2.1 % | 0.55 to 0.91 | 76 |
| Heartwood rooms | 5 | 57 to 144 | 19.1 % | 2.6 % | 0.25 to 0.86 | 101 |
| Granary rooms | 12 | 84 to 143 | 6.7 % | 2.7 % | 0.42 to 0.69 | 103 |
| Rot rooms | 4 | 58 to 110 | 17.3 % | 2.7 % | 0.21 to 0.37 | 61 |
| Sunworks rooms | 9 | 72 to 156 | 31.4 % | 7.4 % | 0.22 to 0.54 | 124 |

The first test (2026-12-05, `kr_rawall` on MM6's sci-fi.blv, `output/kore/review/T/testview_rime.jpg` and
`sheet_test.jpg`) already shows the commonest fault this lock exists to stop: a bone-white wall at albedo luma 169
blew 32 % of a lit corridor past 215. Hence the albedo ceilings in section 5.

## 4. Light, by place

Rule 15 holds: a few props carry a decoration light; everything else glows by emission. Every indoor room has a
visible source for its light (a lamp, a glowing strip, glass, a glowing liquid as a bake emitter), and light pools
round its sources: the darkest cell of a room's frame is darker than its lit walls.

| Place | Where the light comes from | Colour | Must not |
| --- | --- | --- | --- |
| Firstleaf | the held lamp due east, 40 degrees up, ahead of the party; a pale blue vault; long soft shadows toward the west | warm white-gold sun, cool blue sky fill | night, a moving sun, haze that hides the far wall |
| Lastleaf | the held lamp due west, 30 degrees up, behind the party; long shadows point the way ahead | amber sun, amber vault | blue sky, grey overcast |
| The Rind | starlight and the green aurora; warm light rising through the glass from the deck below (the Skylight); cyan from the gate ring and hull lamps | black, ice blue, warm uplight, one green | a lit sky, a sun, even grey ambient (keep the night ambient at 0.18 or more, never flat) |
| Rime Alloy rooms | cyan strips, grates, drawer lights, coolant behind glass; the lower lift and the Window gallery take warm light | cool blue-grey shade, cyan pools; warm only in D01's lower half | white walls, cyan everywhere, warm light in the cold rooms |
| Glasshouse rooms | daylight through glass (Firstleaf's held morning); small lamps in the potting rooms | soft warm white, green bounce from the plants | cyan, dark rooms, a grey sky behind the glass |
| Comb rooms | capped cells lit from behind, honey | deep amber, one cyan frame light | a dull brown cave |
| Heartwood rooms | amber sap windows, the crown's open sky (the lamp at 4 degrees) | amber, green moss | grey wood |
| Granary rooms | amber daylight through the slatted vents (the light of every room), gold chaff | warm amber, cream | cold light |
| Rot rooms | glowing caps, spores | pale green-white glow in dim brown | pitch black, neon green |
| Sunworks rooms | gold seams, light leaking through the sky panels' backs, the lamp | gold, white; black space through the panes | dim brass mush |

## 5. Rules per tile set

Albedo luma is the face's own mean (sRGB luma of its linear mean, `kr_tex.py check` "luma"), set by the tone gain
of its spec. Ceilings for the set's main faces keep lit walls under 215 (section 3).

| Set | Palette (albedo) | Main wall | Calm wall | Floor | Trim, accents | Glow | Rules |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Rime Alloy (t01) | bone and cream alloy `#cfc5b1`, frost `#c9d3d6`, blue ice `#86b4c8`, verdigris `#4f8f7a`, signal cyan `#5fe0e6` | `kr_rawall` 150 | `kr_racalm` 145 | `kr_rafloor` 120 | `kr_ratrim` 135 with a cyan strip | cyan only: strips, grates, drawer lights, coolant; a drawer wall glows faintly, never a whole wall | panels on the 128 grid; frost frames doors in the cold rooms; moss only on the way down to Firstleaf; saturation stays under 0.35 except the cyan |
| Glasshouse (t02) | white enamel `#dedbcb`, green dado `#3f6e4a`, white iron `#dcd7c6`, green iron `#4c6b4f`, flagstone `#79735f`, water teal | `kr_ghtile` 160 | `kr_ghcalm` 165 | `kr_ghflag` 110 | `kr_ghtrim` 95; ferns and palms the accent | none (daylight comes through the glass) | the dado is laid from the floor up, the white tile above it; glass shows the real sky with its seams and lamp; panes keep opaque bars |
| Heartwood (t03) | bark `#5b4632`, sapwood `#c9b48a`, amber `#f2b33d`, moss `#5e7a3f` | `kr_hwbark` 85 | `kr_hwsap` 150 | `kr_hwflor` 105 | `kr_hwtrim` | amber sap windows | grown, never planked; light pools under the amber |
| Comb (t04) | wax `#d9a441`, deep honey `#b5761e`, propolis `#5a3a1e`, cyan accent | `kr_cbcell` 135 | `kr_cbwax` 140 | `kr_cbflor` 120 | `kr_cbfram` | capped cells, one cyan frame light | warm and saturated (0.55 to 0.9 rooms), never a brown cave |
| Granary (t05) | cream ceramic `#ddd0aa`, brass to verdigris `#8a8a52`, threshing ochre `#b89a6a`, gold chaff | `kr_grflut` 160 | `kr_grcalm` 165 | `kr_grtile` 125 | `kr_grband` | amber vents (every room's light), chaff | flutes upright; brass bands at module heights |
| Rot (t06) | loam `#4a3b2c`, mycelium white, wet stone `#5d5a4e`, cap glow pale green | `kr_rtstone` 90 | `kr_rtloam` 70 | `kr_rtcomp` 60 | `kr_rttrim` | caps | dim but never black (rooms 58 to 110); veils translucent |
| Sunworks (t07) | gold-inlaid alloy `#d8c79a`, brass `#b08a3e`, mirror grey, heat blue `#3f4f6a`, black space | `kr_swgold` 150 | `kr_swcalm` 155 | `kr_swdeck` 115 | `kr_swring`, `kr_swseam` | gold seams, light leaks | black only through glass; gold read as metal, not yellow paint |

For every set: the calm wall covers large areas (one busy texture over a whole room read as noise on Hesper); no
texture covers more than about 45 % of a room's wall area (lane D's `texture_share.py`; glass faces, the panes and glazing
laid translucent, do not count toward the share: the orchestrator's ruling of 2026-12-05 on D04's houses); every tile is checked as a
3 x 3 repeat of colour, relief and classes (`kr_tex.py repeat`); pictures are painted at their opening's proportions;
`glowing` is used only where a face gives light, `glass` only where light passes (inventory A).

## 6. Outdoors

- **The built sky** in every deck view: a pale vault (amber on Lastleaf) with the faint grid of panel seams, hull
  ribs rising from the wall tops where a horizon should be, the lamp on its rail. The rib ring meets the wall's top
  in the wall's colour at the decks' view distance (K-36: `view_distance` 4, 126 cells, far clip 64,768, haze from
  about 35,600); the lamp's `sun_direction` equals the bake's. On the `first_v1` and `last_v1` sheets the far wall
  reads as a pale band; if it is lost in the last fog band, the sheet says so (K-36's fallback: 4.4 and a re-measure).
  Firstleaf round 1 (2026-12-05): at 4 the Season Lock wall is 98 % of the far clip from `first_v1` and draws 99.6 %
  sky colour, lost; 4.4 leaves it 86 %; about 5 makes it a pale band (T_STATE, stint 7).
- **Ground** (`art/terrain/INDEX.md`): meadow and clover a sunlit yellow-green as the views paint them (drawn about
  [126 to 140, 137 to 141, 48 to 53]; albedo targets (148, 150, 48) since Firstleaf's round 1), never the `PALETTE`'s
  bright `Meadow` swatch; loam and flagstones warm grey-brown; Lastleaf's stubble and litter ochre and
  russet. Short plant mats within a tenth of their ground's colour.
- **Planting is ordered, then feral**: rows, grids and rings, broken out of their lines.
- **Mist** (lane O's data; its colour is judged here): Firstleaf's pale blue-white, Lastleaf's amber, never grey;
  never thick enough to hide the far wall at the deck's view distance (K-36).
- **One accent a region**: blossom pink in Firstleaf's orchards and petals, russet and gold in Lastleaf's woods,
  the green aurora on the Rind, cyan only on machines.

## 7. Paint-overs

A paint-over is a game capture repainted by Codex with its geometry kept (`kr_paintover.py <view id> <capture>`);
it becomes a target only when lane T accepts it into `paintovers/` (`kr_paintover.py accept <view id>`). Lanes D and
P may run the tool on their own captures (D on two or three rooms a map, P on its test field). A map's paint-over is
named by the full view id (`rind_v1_dock_arrival_paint.png`); only a proof map's, painted in another map's look, is
named by its own label (`p0_room4`, `p1_station_e`). The two short Rind names were renamed to the full ids on
2026-12-05 (lane D's sheet tool finds both forms).

| Paint-over | Of | Status |
| --- | --- | --- |
| `d02_v2_tube_gallery` (look only) | the test capture of `kr_rawall` on MM6's sci-fi.blv (other geometry), repainted in the tube gallery's light and materials | **accepted** as the Rime Alloy material study (`paintovers/d02_v2_tube_gallery_paint.png`, sheet `paintovers/d02_v2_tube_gallery_sheet.jpg`): the panels keep their detail in a cool blue-grey room light with cyan pools and frost at the edges; mean 123, 0.2 % over 215, where the raw capture had 32 %. Not a map target (other geometry) |
| `p0_room4` (`kr_p0.blv` room 4, the drop room) | lane T's capture of lane D's r7 bake (`output/kore/T/p0_r2_on/01-t4_door.png`), painted in `d01_v1_outer_hatch`'s look (the two ceiling drawers and tags read from the door), no frost | **accepted 2026-12-05** (`paintovers/p0_room4_paint.png`, sheet `p0_room4_sheet.jpg`): geometry, tags and strips kept; pale bone-white walls and floor under the cyan strips, cyan pools under the slabs; mean 131 where the capture has 59. The target for lane D's Rime Alloy bakes: the same rooms about twice as bright |
| `p0_room3` (`kr_p0.blv` room 3, the view gallery) | lane T's capture (`output/kore/T/p0_r4/02-t3_window_level.png`), painted in `d01_v3_window_gallery`'s materials, the Rind's night beyond the pane | **accepted 2026-12-05**, round 2 (round 1 painted the room dark): `paintovers/p0_room3_paint.png`, sheet `p0_room3_sheet.jpg`. The gallery lit pale (mean 106, the floor's plates bone-grey), the only dark the starry sky through the pane, the miniature warm from within; the capture has 70 |
| `p1_station_e` (`kr_p1.odm` station E, the terrace looking east) | lane T's overlay capture with the fixed sky, one-entry ladder and petals (`output/kore/T/p1_r5/01-e.png`), painted in `first_v1_arrival`'s look | **accepted 2026-12-05** (`paintovers/p1_station_e_paint.png`, sheet `p1e_rind12_sheet.jpg`): the blue built sky with the ribs where the ring puts them, the valley readable to the far wall in morning light, the crown stand-in painted as the First Tree's crown; mean 155, saturation 0.24 (the capture 146, 0.13). Shows what the 2.4 view distance hides (LOOK section 6, T_STATE Requests) |
| `rind_v1_dock_arrival` (`kr_rind.blv`, the Dock) | lane D's round 1 capture (`output/kore/D/rind/captures/02-rind_v1_dock_arrival.png`) | **accepted 2026-12-05** (`paintovers/rind_v1_dock_arrival_paint.png`): black sky, galaxy band, low green aurora, cyan light across the plates from the gate ring, ice past the parapet; mean 72, 40 % below 40 (the capture 57, 6 %). Its galaxy band is not a target: the views paint none, and `kr_rind_stars` keeps the band overhead (2026-12-05) |
| `rind_v2_heated_track` (`kr_rind.blv`, the heated track) | lane D's round 1 capture (`03-rind_v2_heated_track.png`) | **accepted 2026-12-05** (`paintovers/rind_v2_heated_track_paint.png`): dark bare plate, the ice ridge and the leak's plume, the ice shelf past the parapet, aurora; mean 76 (the capture 61) |
| `d01_v1_outer_hatch` (`kr_d01.blv`, the outer hatch) | lane D's r1 capture (`output/kore/D/d01/captures/02-d01_v1_outer_hatch.png`, already the view's composition; r2 re-measures the tags) | **accepted 2026-12-05** (`paintovers/d01_v1_outer_hatch_paint.png`, sheet `d01_v1_outer_hatch_sheet.jpg`): the vestibule's frame frosted, the room beyond bright cold bone-white with cyan strips, scan bars and drawer frames glowing, the two tags read; mean 141 (painting 136, capture 62) |
| `d01_v2_pressure_hall` (`kr_d01.blv`, the pressure hall) | lane D's r1 capture (`03-d01_v2_pressure_hall.png`); the brief painted r1's four tall pillar stand-ins as the low domed tanks r2 builds (384 high) | **accepted 2026-12-05** (`paintovers/d01_v2_pressure_hall_paint.png`, sheet `d01_v2_pressure_hall_sheet.jpg`): pale frosted panels, the icicles and their tags, cyan strips, the gantry and the rail turret as the painting has them; mean 126 (painting 133, capture 66) |
| `rind_v6_rimeworks_foot` (`kr_rind.blv`, the Rimeworks' foot) | lane D's r2 capture (`07-rind_v6_rimeworks_foot.png`); the brief painted the fins as lane P's finished ones facing the room, the middle one with its door tunnel | **accepted 2026-12-05** (`paintovers/rind_v6_rimeworks_foot_paint.png`, sheet `rind_v6_rimeworks_foot_sheet.jpg`): ice-crusted pale fins with glowing pale-green leading edges, the door tunnel lit cyan, ice walls and floor, aurora and snow; mean 105 (painting 106, capture 50); a little more saturated than the painting (0.51 against 0.38) |
| `rind_v4_antenna_field` (`kr_rind.blv`, the Antenna Field) | lane D's r2 capture (`05-rind_v4_antenna_field.png`); the brief stood the hanging dish box up as lane P's finished dish on its podium and lit the masts' tips | **accepted 2026-12-05** (`paintovers/rind_v4_antenna_field_paint.png`, sheet `rind_v4_antenna_field_sheet.jpg`): the iced dish over the Lock's hatch with two cyan lamps, pale masts with cyan tips, blisters on snow, the bare plate way, aurora in the north; mean 99 (painting 99, capture 47) |
| `rind_v7_thaweds_pocket` (`kr_rind.blv`, the Thawed's pocket) | lane D's r2 capture (`08-rind_v7_thaweds_pocket.png`), the boss left out (lane C's) | **accepted 2026-12-05** (`paintovers/rind_v7_thaweds_pocket_paint.png`, sheet `rind_v7_thaweds_pocket_sheet.jpg`): blue ice walls lit from the pool and the aurora, floes on dark green water, the icicles and their lamps; mean 98 (painting 105, capture 56). The kit's two large tag plates stay as built; the painting hangs a small tag under each icicle |
| `rind_v5_drift_thaw` (`kr_rind.blv`, the Drift) | lane T's capture of lane D's r5 under the new sky (`output/kore/T/w4/rind_sky2/05-rind_v5_drift_thaw.png`); round 1 painted the blue ice floor as open sea, round 2 with a frozen-ground note; the creatures left out | **accepted 2026-12-05, round 2** (`paintovers/rind_v5_drift_thaw_paint.png`): a frozen plain of wind-carved snow crust over blue ice, the canisters half buried, a frozen ice block at the back, the aurora's curtains in a black sky; mean 99 (painting 104, capture 76) |
| `d02_v1_hatch_index_hall` (`kr_d02.blv`, the hatch and index hall) | lane D's r2 capture (`output/kore/T/g1/d02_r2/02-d02_v1_hatch_index_hall.png`); the brief painted the drawer walls as many small cream drawers (the blue frost-fern faces were `kr_radrawr` v1, since redone) | **accepted 2026-12-05** (`paintovers/d02_v1_hatch_index_hall_paint.png`): the index hall's drawer banks, the cyan ceiling bars, the hatch at the far end; mean 132 (painting 137, capture 128) |
| `d02_v3_thaw_bay` (`kr_d02.blv`, the thaw bay) | lane D's r2 capture (`04-d02_v3_thaw_bay.png`); the tube painted burst, the creature left out | **accepted 2026-12-05** (`paintovers/d02_v3_thaw_bay_paint.png`): cream drawer walls round the bay, the burst tube's shards and spray; mean 133 (painting 132, capture 144) |
| `d02_v4_archivists_stack` (`kr_d02.blv`, the Archivist's stack) | lane D's r2 capture (`05-d02_v4_archivists_stack.png`) | **accepted 2026-12-05** (`paintovers/d02_v4_archivists_stack_paint.png`): cream drawer cabinets with handles and frost, the scanner arm, shade in the aisles; mean 110 (painting 110, capture 131, its darkest cell 82 against the capture's 120) |
| `d04_v2_palm_house` (`kr_d04.blv`, the palm house) | lane D's r1 capture (`output/kore/T/g1/d04_r1/03-d04_v2_palm_house.png`); beds filled, mist, the baskets in flower | **accepted 2026-12-05** (`paintovers/d04_v2_palm_house_paint.png`): bright white glazing and daylight, ferns and palms in the beds, knee-deep mist, one even green dado; mean 158 (painting 157, capture 128) |
| `d04_v3_orchid_house` (`kr_d04.blv`, the orchid house) | lane D's r1 capture (`04-d04_v3_orchid_house.png`); the benches in white and violet orchids | **accepted 2026-12-05** (`paintovers/d04_v3_orchid_house_paint.png`): orchids on the tiered benches, the gate between urns, wet flagstones; mean 136 (painting 147, capture 125) |
| `d04_v1_potting_hall` (`kr_d04.blv`, the potting hall) | lane D's r1 capture (`output/kore/T/g1/d04_r1/02-d04_v1_potting_hall.png`); round 1 came back too dark (85), round 2 with a brightness note | **accepted 2026-12-05, round 2** (`paintovers/d04_v1_potting_hall_paint.png`): potting benches and pots, the urns, wet flagstones, daylight from the far doorway; mean 97 (painting 103, capture 111). Its dado still copies the capture's checker: the dado is `kr_ghdado` v2's even bottle green, not a target here |
| `d04_v4_stove_house` (`kr_d04.blv`, the stove house) | lane D's r1 capture (`05-d04_v4_stove_house.png`); the two pale stand-in blocks painted as tiled round planting beds | **accepted 2026-12-05** (`paintovers/d04_v4_stove_house_paint.png`): white orchids and ferns in tiled round beds, white glazing, dappled light on the flagstones; mean 137 (painting 155, capture 155) |
| `first_v1_arrival` (`kr_firstleaf.odm`) | lane T's capture of lane O's round 1e install at view distance 4 with the ladder fog pushed out (`output/kore/T/g1first/diag2/02-v1_fogfar.png`); the obelisk and the floating crown box painted as the First Tree | **accepted 2026-12-05** (`paintovers/first_v1_arrival_paint.png`): the terrace's warm flagstones and cream balustrade, the First Tree on its hill, the clear valley in a light morning haze, the far wall a pale band, the ribs; Firstleaf's haze, wash and far wall as they should be; mean 164 (painting 137, capture 142): brighter than its painting (its flagstones), so judge v1's brightness against the painting and take content and colour from the paint-over |
| `first_v2_terrace_from_lawns` (`kr_firstleaf.odm`) | lane T's capture (`diag2/04-v2_sun16.png`, baked sun x1.6) | **accepted 2026-12-05** (`paintovers/first_v2_terrace_from_lawns_paint.png`): the hull wall pale warm cream with moss and ivy, the ribs as cream pilasters, the bank under the terrace grassy with ivy (the painting's is masonry: lane O's), a sunlit yellow-green lawn with clover heads and lupins, slender cream pylons; mean 160 (painting 134, capture 130): brighter than its painting, so brightness from the painting, content and colour from the paint-over |
| `first_v3_glasshouse` (`kr_firstleaf.odm`) | lane T's capture (`diag2/05-v3_sun16.png`); the pink-white stand-in bushes painted as green saplings | **accepted 2026-12-05** (`paintovers/first_v3_glasshouse_paint.png`): green saplings in rows on dark loam with moss strips, ferns between, the glasshouses white iron and clear glass, the north wall cream with ivy; mean 116 (painting 111, capture 105) |
| `first_v12_the_fall` (`kr_firstleaf.odm`) | lane T's capture (`diag2/06-v12_sun16.png`); round 1 kept v1's lattice band on the walls' lower third (the moss face being redone), round 2 with a note | **accepted 2026-12-05**, round 2 (`paintovers/first_v12_the_fall_paint.png`): bright white hoar frost with a frosted fringe, the column of falling snow, the ice block with its canister, cream walls with ivy from the top and moss drifts low; no lattice; mean 150 (painting 149, capture 134) |
| the Rind's view 3, `d01_v3`, Firstleaf's other eight views | block-outs | the Rind's 3 and `d01_v3` once lane P's miniatures replace their boxes; Firstleaf's east as wave 2 builds it |

## 8. Status

**Accepted by the orchestrator on 2026-12-05 as Kore's look lock, as written**: the view wins, the sheet ends every
round, the ranges are floors and the eye decides, no range is ever met with fog or post-processing, the albedo
ceilings per set, rule 15's light sources. The first paint-overs of `kr_p0.blv` and `kr_p1.odm` are made the day
their first captures exist, and accepted here (section 7).
