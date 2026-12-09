# Lane T inventory: every image Kore needs that is not a model (2026-12-04)

Companion to `T.md`. `kore/` is `level_generation/projects/web_world2/kore/`; `hesper/` is
`level_generation/projects/hesper_hive/`. Names from the baseline are marked **baseline**; all others are
this lane's proposal, which the worker freezes in wave 0 (T0-2) and then keeps in `kore/art/*/INDEX.md`. When this
file and an `INDEX.md` disagree, the `INDEX.md` is right.

## A. Tile sets: face textures

Set names and where each set is used are the **baseline**'s (`kore_data.py` `TILESETS`, `baseline/world/dungeons.yml`
`tiles`). A map file stores a texture name of at most ten bytes, so every face has a native key built as `kr_`, two
letters for the set, and up to five for the face. Tiles are 256 by 256 world units (master 1,024 pixels), trims 256
by 64, pictures at their face's proportions (doors 384 by 384, main doors 512 by 448, gates 768 by 640, slabs as
`breakables.yml` gives them). The list is a start: read every room note of the set's dungeons and every `tell` in
`breakables.yml`, add what is missing, and freeze the list with lane D in wave 0, before its first dungeon (plan
10.10).

| Set (board) | Dungeons | Wave | Faces (native key: what; g = glows, t = laid translucent by the map, p = picture) |
| --- | --- | --- | --- |
| Rime Alloy (`t01_rime_alloy`) | R00, D01, D02, D03, `kr_p0.blv`, hull structures | 0 | `kr_rawall` alloy panel with inlaid lines; `kr_rafrost` the same under frost; `kr_ramoss` the same under moss (D01's lift); `kr_raice` blue ice (t); `kr_rafloor` deck plate; `kr_ragrate` grating over cyan light (g); `kr_radrawr` frozen drawer wall (g); `kr_racool` coolant pipes behind glass (g); `kr_ratrim` trim with a cyan strip (g); `kr_raslab` ceiling slab; `kr_rahatch` pressure hatch (p); `kr_rahull` weathered outer hull plate; `kr_raglass` clear glass with a faint frost rim (t; the Great Skylight's eight wedges, D01's Window gallery pane) |
| Glasshouse (`t02_glasshouse`) | D04, D07, D09, outdoor glasshouses | 0 | `kr_ghrib` white iron ribs; `kr_ghpane` clear pane (t); `kr_ghfog` fogged pane with algae (t; the burst tell of D04-2); `kr_ghtile` white and green enamel tile; `kr_ghbed` planting-bed wall with ferns; `kr_ghchan` tiled water channel; `kr_ghflag` wet flagstones; `kr_ghtrim` iron trim; `kr_ghdoor` door (p); `kr_ghalga` tile under algae (D09, wave 3) |
| Heartwood (`t03_heartwood`) | D06, root cellars | 2 | `kr_hwbark` ridged bark; `kr_hwsap` sapwood with rings; `kr_hwroot` root lattice (cut-out alpha); `kr_hwambr` amber sap window (g, t); `kr_hwfung` shelf-fungus steps; `kr_hwflor` grown floor; `kr_hwmoss` mossed floor; `kr_hwseam` ceiling seam with cables (the drop tell); `kr_hwdoor` door (p) |
| Comb (`t04_comb`) | D05, comb spires | 2 | `kr_cbcell` open cells; `kr_cbcap` capped cells lit from behind (g, t); `kr_cbprop` dark propolis arch stone; `kr_cbflor` worn wax floor; `kr_cbwax` plain wax wall (the calm one for large areas); `kr_cbfram` wax over alloy frame with a cyan light (g); `kr_cbroyl` royal cell wall; `kr_cbdoor` door (p) |
| Granary (`t05_granary`) | D08, D11, D12, silos | 3 | `kr_grflut` fluted cream ceramic; `kr_grband` brass band going green (trim); `kr_grtile` threshing tile with chaff; `kr_grseed` seed drift; `kr_grbelt` bronze-link belt; `kr_grvent` slatted vent with leaves, glowing with amber daylight (g; the light of every Granary room); `kr_grpier` pillar; `kr_grroof` roof panel (D11's falling roof); `kr_grdoor` door (p); `kr_grgrat` iron grate floor, cut-out alpha (D12's sieve decks); `kr_grchaf` heaped chaff glowing dim gold (g; D12's Chaff pit floor) |
| Rot (`t06_rot`) | D10, the Midden | 3 | `kr_rtloam` loam bound with mycelium; `kr_rtveil` fungus veil (t); `kr_rtcaps` glowing caps (g); `kr_rtstone` wet stone; `kr_rtcomp` compost floor with small bones; `kr_rtsacs` spore-sac wall; `kr_rtroot` root ceiling |
| Sunworks (`t07_sunworks`) | D13, D14 | 4 | `kr_swgold` alloy inlaid with gold; `kr_swmirr` mirror plates in brass; `kr_swcomb` dark honeycomb back of a sky panel with light leaks (g); `kr_swgril` heat-blued grille; `kr_swdeck` perforated gantry plate; `kr_swpane` glass floor pane (t); `kr_swring` brass orrery ring and gear teeth; `kr_swshut` shutter; `kr_swdoor` door (p); `kr_swseam` gold seam inlay that glows (g; the light of D14's halls and D13's decks); `kr_swfrst` `kr_swgold` under frost (D14's Winter ring, whose west wall borrows `kr_raice`, laid glowing) |

Sixty-nine faces to start. Liquids named by texture and drawn by the liquid renderer, no art: `kr_honey` (D05),
`kr_coolant` (D03); their looks are rows of `kore/art/liquids_kore.yml`.

Each face's row in `kore/art/textures/INDEX.md` gives its role (wall, calm wall, floor, ceiling, trim, door,
special), its native key and its tile module; lane D's kit reads the names by role.

Rules for glow, glass and see-through faces:

- A surface class is not transparency. The class `glass` gives relief, reflection and a glow at night outdoors and
  always indoors; `glowing` glows always. Ice, wax and glass are `glass` only where light shines through them, and
  `glowing` only where they give light. On MM6, tinted glass came back from Codex as `glowing` and glowed by day
  (`devdocs/SURFACE_MATERIALS_PLAN.md`, section 5).
- Indoors, seeing through a face is the map's choice (`translucent_faces`: opacity times the texture's alpha). A
  texture with a graded alpha laid as an ordinary face is a cut-out and its faint texels draw as speckles (Xeen,
  `devdocs/INDOOR_TRANSLUCENT_FACES.md`). Outdoors a translucent structure has no opacity number: the texture's
  alpha is the opacity, so lane P's glasshouse pane needs a graded alpha. Agree with lanes D and P how each pane,
  veil and ice face is laid before painting its alpha.
- Kore's materials have no class of their own, as Hesper's flesh and chitin had none (H-18). Start from: alloy
  `bright_metal`, enamel and wax `painted`, brass `patina`, bark and planks `wood`, loam and compost `earth`,
  leaves and moss `foliage`, propolis and wet stone `stone`.

Textures for lane P's structures, on request (known today): the hull wall panel (may be `kr_rahull`) and its rib,
the hedge wall's leaf texture with its top edge cut by alpha, the blossom leaf atlas, the broken sky panel over the
Fall (plan 10.11) and the Fall's snow column (both placeholders in wave 0 for P11), D06's falling petals (shells).

## B. Terrain materials

A map blends at most eight ground layers, the slope layer among them (two RGBA weight images:
`hesper/art/terrain/INDEX.md`). The baseline's `outdoor.yml` names more grounds per deck than that, so grounds are
folded: one layer carries several zone grounds. Kore-only layers are derived from Codex masters by `kr_terrain.py
derive`; the rest are stock rows of `assets_dev/engine/terrain_materials/library.yml`, tinted.

| Map | Layer | Covers these baseline grounds | Source |
| --- | --- | --- | --- |
| Firstleaf | meadow | flower meadow, orchard grass | stock `grass_meadow`, variant `grass_patchy` |
| | clover | clover lawn | Kore `kr_clover` |
| | moss | moss, root | Kore `kr_moss` |
| | loam | loam, rows, mud bank; also the slope layer and the shore | stock `soil` |
| | gravel | river gravel, gravel walks | stock `road_pebbles`, tinted pale |
| | flagstones | alloy flagstones, flagstones | Kore `kr_flagstone` |
| | petal carpet | petal carpet | Kore `kr_petalfall` |
| | frost | frost grass, snow (the Fall) | stock `snow`, tinted |
| Lastleaf | stubble | standing grain's ground, stubble in the swath | Kore `kr_stubble` |
| | furrow | ploughed earth | Kore `kr_furrow` |
| | leaf litter | red and gold leaf litter | Kore `kr_leaflitter` |
| | dry grass | orchard grass | stock `grass_patchy`, dry shade |
| | mud | paddy shallows' bed, mud, dikes; also the shore | stock `soil`, dark |
| | compost | compost; also the slope layer | Kore `kr_compost` |
| | flagstones | flagstones, tiled plinth, alloy plate | Kore `kr_flagstone` |
| | seed drift | seed drifts | stock `sand_flat`, tinted gold |
| The Rind (lane D's ground drawn as terrain) | ice, snow crust, bare plate, heated track | blue ice, snow crust, alloy plate | stock `ice`, `snow`; Kore `kr_hullplate` in two shades |

About twenty named grounds, nine Kore-only layers: an offer, from which lane O chooses each deck's eight (plan
10.12). An outdoor map holds dirt, two more land tile sets, water and one road set of the world's `terrainTileset`
(Hesper chose `mm8`); `terrain_materials/world.yml` maps each tile family to a ground, and `maps: {<map>: {tiles,
slope}}` lets each deck map the same tile to its own ground. Every other ground is a weighted layer that lane O's
`materials.py` paints, as Hesper's creep was. Plant rules are keyed by tile set, so the grounds that grow plants
(meadow, clover, frost; stubble, dry grass) need tile sets of their own, or lane O's density mask carries them; if
slice 0 shows two land sets cannot carry a deck's plants, that is a decider's question (plan 10.12). Write lane O's
choice ("paint this tile for this ground") per map in `kore/art/terrain/INDEX.md`.

## C. Plant atlas (`kr_plants.png`, 4 by 4 cells of 256 by 192)

| Cells | Plants | Grows on |
| --- | --- | --- |
| 0, 1 | short meadow grass, the clump base layer (keep MM's cell numbers so `clump` and `overhead_fade` carry over) | meadow |
| 2, 3 | clover, short | clover |
| 4, 5 | meadow flowers in two restrained mixes (white, yellow) | meadow, in clusters |
| 6 | blue and pink flower spikes | meadow, River Meads |
| 7 | tall seed-head grass | verges, uncut patches |
| 8, 9 | reeds | banks, paddies |
| 10 | frost grass | frost |
| 11 | fern | moss, leaf litter |
| 12, 13 | grain, 128 tall | stubble, by lane O's per-cell mask |
| 14 | stubble, short | the swath |
| 15 | dry orchard grass | dry grass |

## D. Skies and weather looks

The nine preset and theme names and the two flake looks `kr_petals` and `kr_leaves` are the **baseline**'s
(`outdoor.yml`, `kore_data.py` `SKIES`); the texture names are proposals. An open room of a dungeon takes the sky
its note in `dungeons.yml` names; a map or a room can name its preset (`devdocs/INDOOR_OPEN_SKY.md`).

| Name | Kind | Look (painting) | Used by |
| --- | --- | --- | --- |
| `kr_rind` | preset and theme | black, hard stars, the galaxy as a band, green aurora as `rim_glow` in the north, `below_horizon: sky` (`s01_sky_rind`) | `kr_rind.blv`, `kr_p0.blv`, D03's fin crown |
| `kr_first_morning` | preset and theme | pale blue vault, seams, hull ribs, the lamp due east at 40 degrees, disc 2.4 degrees, held 08:30 (`s02_sky_firstleaf`) | `kr_firstleaf.odm`, `kr_p1.odm`, D01's window, D04's and D07's glass roofs |
| `kr_last_afternoon` | preset and theme | amber vault, the lamp due west at 30 degrees, held 17:00 (`s03_sky_lastleaf`) | `kr_lastleaf.odm` |
| `kr_first_summer` | theme by `when_qbit` 121060 | deeper blue by day (`s05_high_summer`); at night clear panels and stars (`s04_night_garden`) | Firstleaf after the ending |
| `kr_last_winter` | theme by `when_qbit` 121060 | pale winter day (`s06_first_snow`); the same night | Lastleaf after the ending |
| `kr_first_crown` | preset | `kr_first_morning` with the lamp due east at 4 degrees, level with the eye; held 08:30 | D06's crown |
| `kr_last_cab` | preset | `kr_last_afternoon` with the lamp due east in the map at 30 degrees, where the cab's windows are; held 17:00 | D12's windows |
| `kr_sun_rail` | preset | black, hard stars above and below the horizon (`below_horizon: sky`), no aurora; the lamp due east at 15 degrees, disc 2.4 degrees; held 12:00 | D13 |
| `kr_midsummer` | preset | black, hard stars above and below the horizon, no sun (the lamp is the Lamp Room's sphere) | D14 |
| `kr_sky_seams` | cloud layer, `mode: color`, speed 0 | the panel-seam grid; it tiles, so the broken panel is lane P's structure (plan 10.11) | the three deck presets |
| `kr_ring_ribs` | horizon ring | hull ribs rising from the wall top, in the wall's colour; the lamp's rail low over the Season Lock wall (the Sun Rail runs along the wall's top to the lamp above the gate) | deck presets |
| `kr_night_ice` | `stars.texture` | stars seen through the cracked underside of the ice | the two after-ending themes |
| `kr_moon_skylight` | `moon_texture` | the Skylight as a pale moon | the two after-ending themes |
| `kr_petals` | flake look | pale pink discs, slow, swaying; peak 0.35 | Firstleaf until 121060 |
| `kr_leaves` | flake look | amber and red discs, swaying; peak 0.3 | Lastleaf until 121060 |
| air-snow | the engine's snow | white, in a hard wind | the Rind (an indoor open sky takes rain or snow only), Lastleaf after the ending. The Fall's column is a scrolling shell (section A) |

## E. Item icons (47; names, ids and `like` rows are the baseline's, `baseline/systems/items.yml`)

All 47 get a first version in wave 0; lane P binds every item to its icon in wave 1 and models the item on the
ground from the icon's master. The wave below is when an icon is final: a relic or graft follows the body lane C
has had accepted for its boss, and is redone once if it disagrees (lane P's model with it).

| Final in wave | Icons | Follows |
| --- | --- | --- |
| 1 (29) | seeds `kr_seed_ironwood`, `_skyseed`, `_pearl`, `_stonefruit`, `_aimgrain`, `_quickpod`, `_clover`; `kr_typeseed_mantis`; herbs `kr_herb_sunhip`, `_dewbell`, `_goldcap`, `_moonflower`; relics `kr_relic_hatch_seal`, `_monocle`, `_petal`; graft `kr_graft_mycelial_net`; arms `kr_arm_shear_blade`, `_pole_pruner`, `_plough_share`, `_dew_lance`; Livery `kr_livery_bark_cuirass`, `_sapwood_mail`, `_petal_jerkin`, `_mirror_shield`, `_husk_helm`, `_vine_girdle`, `_petal_cloak`, `_gauntlets`, `_boots` | paintings `p02_seeds_fruit`, `p06_loot` |
| 2 (5) | `kr_relic_rimefin`, `_jelly_crown`, `_heartwood_staff`; `kr_graft_pollinators_eye`; `kr_typeseed_queen` | lane C's accepted bodies of the Winter Warden, the Comb Queen, the Spring Warden, the White Hart |
| 3 (7) | `kr_relic_coulter`, `_seventh_crown`, `_millers_stone`, `_mouldheart`, `_reapers_share`; `kr_graft_heartwood`; `kr_typeseed_hydra` | Old Share, the Seven-Crowned, the Miller, Old Mould, the Harvest Warden, the Sire |
| 4 (2) | `kr_relic_lens`, `kr_relic_shears` | the Lamplighter, the Husbandman |
| end of 4 (2); 5 (2) | `kr_relic_plume`, `_bullhorn` (lane P models them then, plan section 8); `kr_typeseed_phoenix`, `_bull` | the Sunbird, the First Bull (K-5; their bodies come in wave 5, so the relics start from the paintings) |

Worn body pieces also need doll files, or the whole icon is drawn over the character: the Livery's three armours,
helm, girdle, cloak and boots, and the relics whose `like` row is a helm, cloak or belt (the monocle, the Rimefin
Mantle, the plume, the bullhorn; check the two crowns). Shields, gauntlets and weapons need none. Yours, in
wave 5 (plan 10.9).

## F. Choice-box pictures (11; 126 by 146; names are the baseline's, `baseline/systems/cradles.md` 3.5)

`kr_box_cradle`, `kr_box_fruit_<kind>` for the seven kinds of `items.yml` (`seed.tree`, in the fruit colour of
`seed.fruit_colour`), `kr_box_typebed`, `kr_box_handcar`, `kr_box_gate`. `kr_box_cradle` is made in wave 0, for
lane E's test of S-4; the other ten in wave 1.

## G. Other pictures

| Picture | Size | Source | Wave |
| --- | --- | --- | --- |
| Star chart discs `kr_web_planet_signal`, `kr_web_planet_kore`, `kr_web_planet_fallow` (**baseline** names, `directives.yml` `web_of_worlds`) | 256 by 256, transparent outside the disc | paintings `i01_signal`, `i02_kore`, `i03_fallow` | 0 |
| `npc6101.png`, the Lantern on Kore | 126 by 146 | a copy of `assets_dev/worlds/hesper/icons_x2/npc6001.png` | 0 |
| Fault tag: plate, relief and glow for lane P's `kr_fault_tag` | plate 96 by 128 units | `breakables.yml` `rules.fault_tag` | 0 |
| Loading pages, one a map or tile set: `kr_load_rind`, `kr_load_stacks` (D01 to D03), `kr_load_firstleaf`, `kr_load_glasshouse` (D04, D07, D09), `kr_load_comb` (D05), `kr_load_heartwood` (D06), `kr_load_lastleaf`, `kr_load_granary` (D08, D11, D12), `kr_load_rot` (D10), `kr_load_sunworks` (D13, D14) | 1,280 by 960 | first a crop of the place's concept painting, last a paint-over of an accepted capture | with the map's wave |
| Completion certificate `krwinbg` and its `completion_block.yml` (QBit 121060) | 1,280 by 960 | `level_generation/ui/certificates_20261031/README.md`, `hesper/art/ui/certificate/` | 4 |

Not yours: Fleet Foot's ten pictures (S-7, which is data) and the `worlds/kore x2` line of the icon packages are
copied by lane W's build; minimaps are lane O's; the deck miniature's top-down picture is lane P's.

## H. Calibration pairs and measured ranges

Pairs (K-34): the intended views. Every map's tour carries the shots of `kore/views/tours/<map>.tour.yml`, and each
shot's painting is `kore/views/raw/<id>.png` (index: `kore/views/README.md`): 7 for the Rind, 12 for each deck, 3 to
5 for each dungeon, two deck atlases (against `oymap render --view plan` and the minimap). The concept paintings
keep two jobs: the skies `s01` to `s06` (no view replaces them) and mood. The concept-era pairs (`f01` to `f07`,
`l01` to `l07`, `r01` to `r05`, `d01` to `d14`) are retired as review targets.

The intended views measured whole on 2026-12-04 (`views/make_views.py --measure`, the method of
`hesper/tools/look_metrics.py`; `views/metrics.md`). Starting ranges for `kore/art/tools/look_metrics.py`;
widen them as `CALIBRATION.md` did, because a game frame is not a painting, and judge each capture against its
own view first.

| Place | Views | Mean brightness (0 to 255) | Share darker than 40 | Share brighter than 215 | Saturation | Darkest 16 x 9 cell |
| --- | --- | --- | --- | --- | --- | --- |
| Firstleaf | 12 | 110 to 149 | 0 % to 2 % | 0.1 % to 5.3 % | 0.21 to 0.44 | 49 to 95 |
| Lastleaf | 12 | 86 to 131 | 0 % to 4 % | 0.0 % to 1.5 % | 0.40 to 0.68 | 47 to 88 |
| The Rind | 7 | 68 to 110 | 0 % to 40 % | 0.0 % to 1.4 % | 0.22 to 0.39 | 7 to 56 |
| Comb rooms | 4 | 85 to 118 | 0 % to 1 % | 0.0 % to 0.1 % | 0.61 to 0.88 | 50 to 66 |
| Glasshouse rooms | 11 | 91 to 157 | 0 % to 1 % | 0.1 % to 6.6 % | 0.14 to 0.49 | 58 to 86 |
| Granary rooms | 12 | 96 to 135 | 0 % to 1 % | 0.1 % to 0.7 % | 0.48 to 0.66 | 57 to 93 |
| Heartwood rooms | 5 | 69 to 136 | 0 % to 13 % | 0.0 % to 0.6 % | 0.31 to 0.83 | 40 to 91 |
| Rime Alloy rooms | 11 | 72 to 142 | 0 % to 45 % | 0.0 % to 5.7 % | 0.08 to 0.37 | 12 to 94 |
| Rot rooms | 4 | 70 to 102 | 1 % to 11 % | 0.0 % to 0.7 % | 0.27 to 0.34 | 35 to 51 |
| Sunworks rooms | 9 | 84 to 148 | 0 % to 25 % | 0.0 % to 5.4 % | 0.28 to 0.51 | 13 to 114 |

What the numbers say: Kore is mid-key and restrained. Firstleaf's saturation ceiling (about 0.45) is the guard
against the candy look; almost nothing is blown out anywhere; only the Rind has real darkness.
