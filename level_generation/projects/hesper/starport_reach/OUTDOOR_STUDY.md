# Dressing Starport Reach

The first sight on Hesper is the expedition ship on its landing feet. Looking back along the apron, the party can see cargo-handling equipment leading to the guns at the terminal. The field sites to either side offer fights and loot independently of that first objective. The colony and its errands belong to the old campaign.

## What the high-level outdoor maps actually place

These measurements use the shipped outdoor scenes, the encounter slots in the map table, and the outdoor decoration census. A marker rolls a group on first entry. Spacing is the median plan-view distance from each monster marker to its nearest other marker, in world units. Scenery counts exclude hidden markers and terrain-generated plants. The area column counts visible decorations per 4,096-by-4,096 square of central land. Map totals alone conceal how much land was left between groups. [Map stats](../../../../assets_dev/engine/data_tables/map_stats.txt) · [Decoration census](../../../catalogues/outdoor_decorations/map_summary.csv) · [Original Hesper spawn comparison](../../hesper_out1/README.md)

| Outdoor map | Monster markers | Monsters per marker | Median spacing | Visible scenery | Per central square | Random item markers |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| MM6 Sweet Water | 20 | 2–4 | 2,885 | 725 | 4.51 | 0 |
| MM6 Paradise Valley | 63 | 1–3 or 2–4 | 1,642 | 381 | 1.85 | 0 |
| MM6 Dragonsand | 74 | 2–3 or 2–4 | 2,008 | 446 | 2.97 | 0 |
| MM7 Land of the Giants | 66 | 1–3 | 1,402 | 383 | 3.52 | 14 |
| MM8 Plane of Fire | 70 | 1–3 | 1,527 | 0 | 0 | 0 |

All five scenes start with zero individually placed actors. Sweet Water uses 493 pieces of deadwood to carry a blighted landscape populated by just two devil families. Dragonsand uses 290 dry plants and 69 rocks. Land of the Giants combines 183 pieces of deadwood with 187 trees, and has both scattered treasure and placed ground objects. The Plane of Fire gets its silhouette from the terrain and geometry. Its empty scenery list makes it a useful encounter reference, but a poor dressing reference for a working starport.

## What changed on Reach

The archived Reach used 46 monster markers, ten loot containers and a populated settlement. The first Studio pass retained the direct trip to D01 but had four fixed actors, no monster markers and no outdoor chests. The rebuilt surface concentrates encounters around seven recognizable sites within the basin. Its compiled scene contains 492 scenery entities and one party-start record. Of those scenery entities, 112 are wire thickets, 91 are ash hoodoos and 84 are blue glass shard clusters. Eight bounded scatter areas keep those families on their own geology. The cranes, eggs, relay posts, cargo and defenses have individually authored positions. [Studio plan](plan.yml) · [Editable layout](sketch.yml)

| Site | What the player can see and do | Monster markers |
| --- | --- | ---: |
| Glass Cut | Descend past the spoil heaps and loader. The crane and ore crates identify the cache. | 4 |
| Receiver Ridge | Follow the relay posts uphill to the mast. Drone and trooper patrols cover the cache and loose Divine Power. | 5 |
| Brood Vents | Follow the resin and clustered eggs to the hatchery. The trapped cache sits inside the brood ground. | 6 |
| Freight Exchange | Fight between cargo stacks and the gantries on the route to D01. The two battery guns cover the last stretch. | 2, plus 2 fixed guns |
| Basalt Picket | Enter the rib-lined Kreegan outpost from the southern cut for its trapped chest and Divine Restoration. | 5 |
| Buried Hauler | Search the stripped industrial crawler and scattered plates for salvage. The crawler is distinct from the party’s ship. | 4 |
| Spire Overlook | Use the three spires as a landmark for the northern patrol and ridge cache. | 4 |

The 30 markers use 11 drudge packs of 2–3, ten drone packs of 1–2, and nine trooper packs of 1–3. That gives 43–82 hostiles including the two guns, before casualties. Their median nearest-marker distance is 1,172 units. This is a tighter cluster than the comparison maps, concentrated around sites with open ground between them. The first marker is 4,544 units from arrival. Only the two fixed turrets belong to the D01 shutdown group. Actor ranks, resistances, attacks, and the one-time 100,000 XP award are in the [post-campaign balance notes](../README.md#post-campaign-balance).

Six tier-6 chests offer optional detours. Five sit within 2,500 units of a monster marker. The overlook chest is 3,061 units from its nearest marker, rewarding the climb. The field also contains eight level-5 and six level-6 random item markers. The party can find Divine Cure near the ship, Divine Power at the relay, and Divine Restoration at the picket. These three pickups have fixed positions.

## Ship, ground and sky

Studio instances the Lincoln exterior from the Shoals at its original scale, roughly 6,624 by 3,072 world units. The expedition ship keeps the hull, wings, engine and native face collision. Its three feet meet a level shelf at elevation 640. The turquoise-green panel lights use the green regions of the original MM7 paint on three hull textures, cooked through the existing surface-material glow shader. Daylight shows the plate seams. At night the running lights identify the ship from across the apron. [Shoals donor](../../../../assets_dev/worlds/mm7/maps/7out15.scene.yml) · [Surface materials](../../../../devdocs/SURFACE_MATERIALS_PLAN.md)

The native terrain grid has 128 by 128 cells, 512 world units per cell and 32 world units per height step. The Studio sketch supplies the elevation samples. The compiled map ranges from 352 in the basin to 8,000 on the rim. Grade the ship footprint and terminal lane locally and retain relief at the quarry, mast and southern cut. The ground build reuses the archived boundaries between ash, rippled dunes, obsidian, canyon rock and volcanic scree. It paints ceramic beneath the new apron and resin at brood sites. The cliff material follows slope. Ground cover uses the Hesper plant atlas, with a pavement mask around the ship and lane. The minimap uses the same finished weights and elevation. [Studio outdoor procedure](../../../../devdocs/map_studio/OUTDOOR_REBUILD_PROCEDURE.md) · [Terrain materials](../../../terrain/materials/README.md)

The old sky has **one shattered moon**, a debris ring and five moving orbital lights. Two layers of drifting ash and distant spires shape the daytime horizon. Reach uses that preset again, including its night sky and calendar phase offset. A thin violet mist sits low in the basin and falls away with height, so the ridge remains visible above it. [Hesper sky source](../../../../design/kreegan_world/zone1/sky_preset.yml) · [Studio atmosphere](atmosphere.yml)

## Placement for the other Hesper outdoors

| Region | Distant landmark | Props along the approach | Encounter and loot placement |
| --- | --- | --- | --- |
| The Scour | Furnace stacks above the ore conveyor | Run spoil heaps along the cut, ore bins by the loader and fractured plates alongside the haul road. Leave the conveyor mouth clear. | Put melee packs at the haul-road bends and ranged packs on the adjoining shelves. The player can see the machinery protecting a cache before descending. |
| Brood Spires | The Seedship above its cradle | Carry resin ribs along the dry causeway. Cluster eggs near hatching vents and taller fungus around the marsh edge. Keep the dry walking surface clear. | Place broods on the two banks and guards at the cradle. Put the optional cache where a dry branch returns to the main route. |
| The Crown | Crownspire inside its cannon ring | Give each gun sector its own run of conduits and baffles. Place cover on the approach-facing side of a trench and keep the firing lanes open. | Group gunners by the node that controls them. Give independent patrols ordinary spawn markers. Place caches in the side emplacements so the final approach stays legible. |

These three rows are design guidance for the later Studio projects. Reach and D01 are the playable round trip. The [Reach playtest](playtest.yml) checks the arrival, hostility, placed pickups, walk to D01, return, and quarry cache. The [D01 playtest](../starport_terminal/playtest.yml) checks the objective, XP and saved state.

The [prop audit](PROP_AUDIT.md) measures the shipped textures and UVs of every placed decoration and records the Receiver Ridge grounding correction.

The [native screenshot tour](review_tour.yml) visits the ship and field sites by day, then sets the clock to 22:45 for the moonrise. Its last shot returns to the reported daylight view of the relay’s base. Pass its absolute path as `--set debug.screenshot_tour_path=<path>` to the isolated launch in the [workspace instructions](../README.md#build-and-play). The game writes the captures under `reach-review/` in its run directory.
