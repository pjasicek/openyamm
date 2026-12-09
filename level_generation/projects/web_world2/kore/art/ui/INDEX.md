# Kore pictures (lane T): icons, choice-box pictures, chart discs, portraits, loading pages, certificate

Every picture Kore needs that is not a texture or a model. Names frozen 2026-12-05 (T0-2) from the baseline
(`baseline/systems/items.yml`, `cradles.md` 3.5, `directives.yml` `web_of_worlds`). Installs from
`art/ui/install/icons_x2/` (lowercase names, 0644; lane W's build copies the folder into `worlds/kore/icons_x2/`);
masters in `art/ui/finished/`. Until a picture exists: an item shows its `like` row's icon, a box shows no picture,
a loading page is a crop of the place's concept painting.

## Item icons (47)

Each icon is cut into its `like` icon's canvas (a weapon's or shield's icon is also drawn in the hand), with the
`like` icon as its pose reference. "Final in wave" follows the boss bodies lane C has accepted (inventory E): an
icon is first made in wave 0 and redone once if the accepted body disagrees.

| Icon | Item | Name | `like` row | Final in wave | State |
| --- | --- | --- | --- | --- | --- |
| `kr_seed_ironwood` | ironwood_nut | Ironwood Nut | 182 | 1 | first version (wave 0) |
| `kr_seed_skyseed` | skyseed | Skyseed | 182 | 1 | first version (wave 0) |
| `kr_seed_pearl` | pearl_seed | Pearl Seed | 182 | 1 | first version (wave 0) |
| `kr_seed_stonefruit` | stonefruit_pit | Stonefruit Pit | 182 | 1 | first version (wave 0) |
| `kr_seed_aimgrain` | aim_grain | Aim-grain | 182 | 1 | first version (wave 0) |
| `kr_seed_quickpod` | quickpod | Quickpod | 182 | 1 | first version (wave 0) |
| `kr_seed_clover` | clover_seed | Clover Seed | 182 | 1 | first version (wave 0) |
| `kr_typeseed_mantis` | mantis_type_seed | Mantis Type Seed | 182 | 1 | first version (wave 0) |
| `kr_typeseed_queen` | queen_type_seed | Queen Type Seed | 182 | 2 | first version (wave 0) |
| `kr_typeseed_hydra` | hydra_type_seed | Hydra Type Seed | 182 | 3 | first version (wave 0) |
| `kr_typeseed_phoenix` | phoenix_type_seed | Phoenix Type Seed | 182 | 5 | first version (wave 0) |
| `kr_typeseed_bull` | bull_type_seed | Bull Type Seed | 182 | 5 | first version (wave 0) |
| `kr_herb_sunhip` | sunhip | Sunhip | 204 | 1 | first version (wave 0) |
| `kr_herb_dewbell` | dewbell | Dewbell | 209 | 1 | first version (wave 0) |
| `kr_herb_goldcap` | goldcap | Goldcap | 214 | 1 | first version (wave 0) |
| `kr_herb_moonflower` | moonflower | Moonflower | 219 | 1 | first version (wave 0) |
| `kr_relic_hatch_seal` | hatch_seal | Hatch Seal | 151 | 1 | first version (wave 0) |
| `kr_relic_monocle` | archivists_monocle | Archivist's Monocle | 113 | 1 | first version (wave 0) |
| `kr_relic_rimefin` | rimefin_mantle | Rimefin Mantle | 126 | 2 | first version (wave 0) |
| `kr_relic_coulter` | old_shares_coulter | Old Share's Coulter | 40 | 3 | first version (wave 0) |
| `kr_relic_petal` | pale_ladys_petal | Pale Lady's Petal | 1624 | 1 | **second pass** (2026-12-05): redone against lane C's accepted Pale Lady (C-12): a curved serrated orchid-white mantis forearm blade on a brass-banded grip (ref `refs/pale_lady_attack.png`) |
| `kr_relic_jelly_crown` | royal_jelly_crown | Royal Jelly Crown | 521 | 2 | first version (wave 0) |
| `kr_relic_heartwood_staff` | heartwood_staff | Heartwood Staff | 83 | 2 | first version (wave 0) |
| `kr_relic_seventh_crown` | seventh_crown | The Seventh Crown | 521 | 3 | first version (wave 0) |
| `kr_relic_millers_stone` | millers_stone | Miller's Stone | 75 | 3 | first version (wave 0) |
| `kr_relic_mouldheart` | mouldheart | Mouldheart | 151 | 3 | first version (wave 0) |
| `kr_relic_reapers_share` | reapers_share | Reaper's Share | 10 | 3 | first version (wave 0) |
| `kr_relic_lens` | lamplighters_lens | Lamplighter's Lens | 146 | 4 | first version (wave 0) |
| `kr_relic_shears` | husbandmans_shears | Husbandman's Shears | 15 | 4 | first version (wave 0) |
| `kr_relic_plume` | sunbird_plume | Sunbird Plume | 113 | 4 | **final for wave 4** (2026-12-05; lane P models it from the master): a phoenix tail feather, flame red to gold, from the Sunbird of the painting `d07_aviary` (ref `refs/sunbird_d07.png`); its doll file in wave 5 (a helm row) |
| `kr_relic_bullhorn` | bullhorn | Bullhorn | 120 | 4 | **final for wave 4** (2026-12-05; lane P models it from the master): the First Bull's dark horn plated with brass bands, tip and mouthpiece, on a leather belt (the painting `d11_byre`, ref `refs/first_bull_d11.png`); its doll file in wave 5 (a belt row) |
| `kr_arm_shear_blade` | verdigris_shear_blade | Verdigris Shear Blade | 15 | 1 | first version (wave 0) |
| `kr_arm_pole_pruner` | pole_pruner_glaive | Pole-pruner Glaive | 840 | 1 | first version (wave 0) |
| `kr_arm_plough_share` | plough_share_axe | Plough-share Axe | 40 | 1 | first version (wave 0) |
| `kr_arm_dew_lance` | dew_lance | Dew Lance | 867 | 1 | first version (wave 0) |
| `kr_livery_bark_cuirass` | bark_cuirass | Bark Cuirass | 880 | 1 | first version (wave 0) |
| `kr_livery_sapwood_mail` | sapwood_mail | Sapwood Mail | 877 | 1 | first version (wave 0) |
| `kr_livery_petal_jerkin` | petal_jerkin | Petal Jerkin | 88 | 1 | first version (wave 0) |
| `kr_livery_mirror_shield` | mirror_plate_shield | Mirror-plate Shield | 885 | 1 | first version (wave 0) |
| `kr_livery_husk_helm` | seed_husk_helm | Seed-husk Helm | 113 | 1 | first version (wave 0) |
| `kr_livery_vine_girdle` | vine_girdle | Vine Girdle | 120 | 1 | first version (wave 0) |
| `kr_livery_petal_cloak` | petal_cloak | Petal Cloak | 126 | 1 | first version (wave 0) |
| `kr_livery_gauntlets` | pruners_gauntlets | Pruner's Gauntlets | 131 | 1 | first version (wave 0) |
| `kr_livery_boots` | wax_sealed_boots | Wax-sealed Boots | 136 | 1 | first version (wave 0) |
| `kr_graft_mycelial_net` | mycelial_net | Mycelial Net | 182 | 1 | first version (wave 0) |
| `kr_graft_pollinators_eye` | pollinators_eye | Pollinator's Eye | 182 | 2 | first version (wave 0) |
| `kr_graft_heartwood` | heartwood_graft | Heartwood Graft | 182 | 3 | first version (wave 0) |

## Choice-box pictures (11; 126 by 146, the NPC portrait size)

| Picture | Shows | Wave | State |
| --- | --- | --- | --- |
| `kr_box_cradle` | the empty bed with its arm | 0 (lane E's S-4 test) | painted 2026-12-05 (replaces the wave-0 crop of p01) |
| `kr_box_fruit_ironwood`, `_skyseed`, `_pearl`, `_stonefruit`, `_aimgrain`, `_quickpod`, `_clover` | that tree's fruit, in its `seed.fruit_colour` | 1 | painted 2026-12-05 |
| `kr_box_typebed` | the type bed with its brass plate | 1 | painted 2026-12-05 |
| `kr_box_handcar` | the handcar at a platform | 1 | painted 2026-12-05 |
| `kr_box_gate` | the gate ring | 1 | painted 2026-12-05 |

## Other pictures

| Picture | Size | Source | Wave | State |
| --- | --- | --- | --- | --- |
| `kr_web_planet_signal`, `kr_web_planet_kore`, `kr_web_planet_fallow` (star chart discs) | 256 by 256, transparent outside the disc | paintings `i01_signal`, `i02_kore`, `i03_fallow` | 0 | cut from the paintings (wave 0) |
| `npc6101.png` (the Lantern on Kore) | 126 by 146 | a copy of `assets_dev/worlds/hesper/icons_x2/npc6001.png` | 0 | the copy (wave 0) |
| Fault tag art for lane P's `kr_fault_tag` (plate, relief, glow) | plate 96 by 128 units | `breakables.yml` `rules.fault_tag` | 0 | done (T0-7): `art/ui/fault_tag/fault_tag_base.png`, `fault_tag_emit.png`; seen in `kr_p0.blv`. 2026-12-05 15:39: the plate toned down by one linear gain (enamel luma 177 -> 138, the Rime Alloy trim level; the models drew it at 212 to 226 in kr_p0 r9's drop room, 81 % of the room's glare); the emission map is the lamp disc alone (1.7 % of the picture). Round 1 kept as `art/ui/raw/fault_tag_base_r1.png` |
| `kr_load_rind`, `kr_load_stacks` (D01 to D03), `kr_load_firstleaf`, `kr_load_glasshouse` (D04, D07, D09), `kr_load_comb` (D05), `kr_load_heartwood` (D06), `kr_load_lastleaf`, `kr_load_granary` (D08, D11, D12), `kr_load_rot` (D10), `kr_load_sunworks` (D13, D14) | 1,280 by 960 | first a crop of the place's concept painting, last a paint-over of an accepted capture | with the map's wave | wave 1 painted 2026-12-05: `kr_load_rind`, `kr_load_stacks`, `kr_load_firstleaf`, `kr_load_glasshouse` (frame drawn in); wave 2 painted 2026-12-05: `kr_load_comb`, `kr_load_heartwood` (from d05_v2, d05_v1, d05_apiary; d06_v4, d06_v1, d06_heartwood; frame drawn in); wave 3 painted 2026-12-05: `kr_load_granary`, `kr_load_rot`, `kr_load_lastleaf` (from d08_v2, d08_v1, d08_granary; d10_v4, d10_v1, d10_rot; last_v1, last_v6, l01; frame drawn in); `kr_load_sunworks` with wave 4 |
| `krwinbg` (completion certificate) and its `completion_block.yml` (QBit 121060) | 1,280 by 960 | `level_generation/ui/certificates_20261031/README.md` | 4 | **done** (2026-12-05): `install/icons_x2/krwinbg.png` from `certificate/raw/kore_cert_b.png` (Hesper's brief and layout pointed at Kore, `certificate/BRIEF.md`: "Might and Magic", the "KORE" plaque, the garden deck's first night in faded sepia; text zone paler than Hesper's, the mark's spot plain); lane W adds `certificate/completion_block.yml` to `world.yml` (the text a proposal) |

Not lane T's: Fleet Foot's ten pictures (S-7, data, lane W), minimaps (lane O), the deck miniature's top-down
picture (lane P).

## How the box pictures and loading pages are made (wave 1, 2026-12-05)

`art/tools/kr_ui.py boxes gen` paints each box picture square from the concept paintings (`BOXES`: a fruit crop of
`p02_seeds_fruit` with `p01_cradle`; `p01_cradle` for the cradle and type bed; `p03_station` and `p05_kit` for the
handcar; `r01_dock` for the gate), the subject in the middle two thirds; `boxes cut` keeps the middle at 126:146
(`finished/<name>.png`, `install/icons_x2/<name>.png`). Loading pages: `pages gen` paints a landscape page from the
place's intended views and concept paintings (`PAGES`), `pages finish` keeps the middle 4:3 at 1280 x 960, `pages
frame` paints the progress bar's frame in, as MM7's and MM8's pages carry it (the engine draws only `loadprog`'s
segments at 640 x 480 (173, 459)): a rounded bone-white alloy rail with a verdigris inlay and a dark well round the
segments, a small cyan lamp on a bronze mount at each end. Run `frame` again after any `finish`. Sheet of every
installed picture: `output/kore/review/T/ui_sheet.jpg`.

Lane W's `world.yml`: `loadingScreens: [kr_load_rind, kr_load_firstleaf]`, `mapLoadingScreens`: `kr_rind.blv`
`kr_load_rind`; `kr_d01.blv`, `kr_d02.blv`, `kr_d03.blv` `kr_load_stacks`; `kr_firstleaf.odm` (and `kr_p1.odm`)
`kr_load_firstleaf`; `kr_d04.blv`, `kr_d07.blv`, `kr_d09.blv` `kr_load_glasshouse`; `kr_d05.blv` `kr_load_comb`;
`kr_d06.blv` `kr_load_heartwood`; `kr_d08.blv`, `kr_d11.blv`, `kr_d12.blv` `kr_load_granary`; `kr_d10.blv`
`kr_load_rot`; `kr_lastleaf.odm` `kr_load_lastleaf` (and `kr_load_lastleaf` joins `loadingScreens`); `kr_d13.blv`,
`kr_d14.blv` `kr_load_sunworks` (wave 4, 2026-12-05: the orrery hall of d14_v2, the glass gantry over black space
through the far arch).

