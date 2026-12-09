# Kore: every body as placed, for lane W

Written by `tools/derive.py`; do not edit. **Radius x height** is the collision body after the row's `size`, in map units (the party is 37 x 192). Class is lane W's (`world/dungeons.yml` `rules.body_classes`): man up to 60 x 220, large up to 120 x 300, huge up to 300 x 500. **Needs** is the smallest opening the body passes: 2 x radius + 64 wide, height + 16 high. **Confined**: a fixture or a rooted body never moves; a boss never leaves its arena (its gate may be any size); a leashed body stays in its water. Only rows with "no" must fit doors. **Where**: outdoor means it is never placed in a dungeon.

| Id | Row | Radius x height | Class | Flies | Confined | Needs (w x h) | Where |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 12010 | Pruner | 45 x 70 | man | Y | no | 154 x 86 | outdoor, D01, D02, D03, RIND |
| 12011 | Hedge Pruner | 45 x 70 | man | Y | no | 154 x 86 | outdoor, D01, D02, D03, D04, D05 |
| 12012 | Topiary Pruner | 50 x 77 | man | Y | no | 164 x 93 | outdoor, D01, D06 |
| 12020 | Arborist | 64 x 320 | huge | N | no | 192 x 336 | outdoor, D01, D02, D03, RIND |
| 12021 | Senior Arborist | 64 x 320 | huge | N | no | 192 x 336 | outdoor, D02, D03, D05, D06 |
| 12022 | Head Arborist | 69 x 346 | huge | N | no | 202 x 362 | outdoor, D06 |
| 12030 | Sower | 70 x 170 | large | N | no | 204 x 186 | outdoor, D04, D05 |
| 12031 | Broadcast Sower | 70 x 170 | large | N | no | 204 x 186 | outdoor, D06 |
| 12032 | Drill Sower | 77 x 187 | large | N | no | 218 x 203 | summoned only |
| 12033 | Snap Pod | 45 x 90 | man | N | rooted | - | D04 |
| 12040 | Mister | 60 x 110 | man | Y | no | 184 x 126 | outdoor, D03, D04, D05 |
| 12041 | Fogger | 60 x 110 | man | Y | no | 184 x 126 | outdoor, D06 |
| 12042 | Rainmaker | 66 x 121 | large | Y | no | 196 x 137 | D07 |
| 12050 | Tiller | 150 x 220 | huge | N | no | 364 x 236 | outdoor, D08, D12 |
| 12051 | Harrow Tiller | 150 x 220 | huge | N | no | 364 x 236 | outdoor, D12, D14 |
| 12052 | Deep Tiller | 168 x 246 | huge | N | no | 400 x 262 | outdoor, D14 |
| 12059 | Old Share | 380 x 520 | over huge | N | its arena | - | outdoor |
| 12060 | Heliostat | 100 x 300 | large | N | no | 264 x 316 | outdoor, D13, D14 |
| 12061 | Burning Glass | 100 x 300 | large | N | no | 264 x 316 | outdoor, D13, D14 |
| 12062 | Solar Array | 115 x 345 | huge | N | no | 294 x 361 | outdoor, D13, D14 |
| 12063 | Lamp Mirror | 100 x 300 | large | N | no | 264 x 316 | D13 |
| 12070 | Orchard Pruner | 45 x 70 | man | Y | no | 154 x 86 | outdoor, D08, D12, D13, D14 |
| 12071 | Reaper Pruner | 45 x 70 | man | Y | no | 154 x 86 | outdoor, D08, D12, D13, D14 |
| 12072 | Master Pruner | 50 x 77 | man | Y | no | 164 x 93 | D08, D12, D13, D14 |
| 12080 | Orchard Arborist | 64 x 320 | huge | N | no | 192 x 336 | outdoor, D08, D10, D12, D13, D14 |
| 12081 | Harvest Arborist | 64 x 320 | huge | N | no | 192 x 336 | outdoor, D08, D11, D12, D13, D14 |
| 12082 | Lamp Arborist | 69 x 346 | huge | N | no | 202 x 362 | outdoor, D08, D12, D13, D14 |
| 12090 | Field Sower | 70 x 170 | large | N | no | 204 x 186 | outdoor, D08, D10, D11, D12 |
| 12091 | Row Sower | 70 x 170 | large | N | no | 204 x 186 | outdoor, D08, D14 |
| 12092 | Seed Drill | 77 x 187 | large | N | no | 218 x 203 | D13, D14 |
| 12093 | Snap Pod | 45 x 90 | man | N | rooted | - | summoned only |
| 12109 | The Hatch Warden | 100 x 200 | large | N | its arena | - | D01 |
| 12112 | The Winter Warden | 80 x 420 | huge | N | its arena | - | D03 |
| 12113 | The Spring Warden | 80 x 420 | huge | N | its arena | - | D06 |
| 12115 | The Harvest Warden | 90 x 440 | huge | N | its arena | - | D12 |
| 12116 | The Lamplighter | 80 x 420 | huge | N | its arena | - | D13 |
| 12121 | The Archivist | 160 x 420 | huge | N | its arena | - | D02 |
| 12124 | The Miller | 140 x 440 | huge | N | its arena | - | D08 |
| 12130 | Seed Pod | 70 x 120 | large | N | rooted | - | D14 |
| 12139 | The Husbandman | 330 x 1400 | over huge | N | its arena | - | D14 |
| 12340 | Frost Weaver | 70 x 110 | large | N | no | 204 x 126 | D01, D03, RIND |
| 12341 | Rime Weaver | 70 x 110 | large | N | no | 204 x 126 | D01, D02, D03, RIND |
| 12342 | Glass Widow | 80 x 126 | large | N | no | 224 x 142 | D01, D02, D03, RIND |
| 12320 | Rime Walker | 70 x 220 | large | N | no | 204 x 236 | D02, D03, RIND |
| 12321 | Rime Sentry | 80 x 253 | large | N | no | 224 x 269 | outdoor, D02, D03, RIND |
| 12322 | Rime Colossus | 91 x 286 | large | N | no | 246 x 302 | outdoor, D02, D03, D14, RIND |
| 12330 | Yeti Yearling | 60 x 212 | man | N | no | 184 x 228 | RIND |
| 12331 | Yeti | 70 x 250 | large | N | no | 204 x 266 | D02, RIND |
| 12332 | Silverback Yeti | 80 x 288 | large | N | no | 224 x 304 | outdoor, RIND |
| 12200 | Bloomstag Hind | 50 x 153 | man | N | no | 164 x 169 | outdoor |
| 12201 | Bloomstag | 55 x 170 | man | N | no | 174 x 186 | outdoor |
| 12202 | Royal Bloomstag | 62 x 190 | large | N | no | 188 x 206 | outdoor |
| 12203 | Bloomstag Fawn | 38 x 119 | man | N | no | 140 x 135 | summoned only |
| 12209 | The White Hart | 80 x 260 | large | N | no (it roams its meadow) | - | outdoor |
| 12210 | Snapdragon | 60 x 200 | man | N | rooted | - | outdoor, D04 |
| 12211 | Tall Snapdragon | 69 x 230 | large | N | rooted | - | outdoor, D04, D06 |
| 12212 | Tyrant Snapdragon | 78 x 260 | large | N | rooted | - | outdoor, D07, D14 |
| 12220 | Pollinator | 50 x 120 | man | Y | no | 164 x 136 | outdoor, D04, D05 |
| 12221 | Forager | 50 x 120 | man | Y | no | 164 x 136 | outdoor, D04, D05 |
| 12222 | Soldier Pollinator | 57 x 138 | man | Y | no | 178 x 154 | outdoor, D04, D05 |
| 12223 | Brood Pollinator | 38 x 90 | man | Y | no | 140 x 106 | D05 |
| 12229 | The Comb Queen | 140 x 380 | huge | Y | its arena | - | D05 |
| 12230 | Orchid Mantis | 60 x 200 | man | N | no | 184 x 216 | outdoor, D04, D06 |
| 12231 | Petal Mantis | 60 x 200 | man | N | no | 184 x 216 | outdoor, D04, D06 |
| 12232 | Ghost Mantis | 72 x 240 | large | N | no | 208 x 256 | outdoor, D04, D06, D14 |
| 12239 | The Pale Lady | 90 x 330 | huge | N | its arena | - | D04 |
| 12240 | Blossom Treant | 90 x 420 | huge | N | rooted | - | outdoor, D06 |
| 12241 | Old Blossom Treant | 103 x 483 | huge | N | rooted | - | outdoor, D06 |
| 12242 | Crown Blossom Treant | 117 x 546 | over huge | N | rooted | - | outdoor |
| 12250 | Ribbon Unicorn | 60 x 200 | man | N | no | 184 x 216 | outdoor |
| 12251 | Banded Unicorn | 60 x 200 | man | N | no | 184 x 216 | outdoor |
| 12252 | Herd Sire | 67 x 224 | large | N | no | 198 x 240 | outdoor |
| 12260 | Pheasant Griffin | 80 x 190 | large | Y | no | 224 x 206 | outdoor, D06 |
| 12261 | Hunting Griffin | 80 x 190 | large | Y | no | 224 x 206 | outdoor, D06, D07 |
| 12262 | Royal Pheasant Griffin | 90 x 213 | large | Y | no | 244 x 229 | outdoor, D06 |
| 12269 | The First Griffin | 100 x 240 | large | Y | its arena | - | D02 |
| 12270 | Damselfly | 60 x 90 | man | Y | no | 184 x 106 | outdoor, D04 |
| 12271 | Jewel Damselfly | 60 x 90 | man | Y | no | 184 x 106 | outdoor |
| 12272 | Emperor Damselfly | 72 x 108 | large | Y | no | 208 x 124 | outdoor |
| 12280 | Koi Serpent | 100 x 260 | large | YS | leashed to its water | - | outdoor |
| 12281 | Brocade Serpent | 112 x 291 | large | YS | leashed to its water | - | outdoor, D04 |
| 12282 | Dragon Koi | 125 x 325 | huge | YS | leashed to its water | - | outdoor |
| 12289 | The Thawed | 170 x 420 | huge | YS | its arena | - | RIND |
| 12299 | The Islandback | 480 x 700 | over huge | N | its arena | - | outdoor |
| 12300 | Plumed Couatl | 60 x 180 | man | N | no | 184 x 196 | outdoor, D06 |
| 12301 | Sun Couatl | 60 x 180 | man | N | no | 184 x 196 | outdoor, D06 |
| 12302 | Feathered Elder | 69 x 207 | large | N | no | 202 x 223 | summoned only |
| 12310 | Seedlight | 40 x 80 | man | Y | no | 144 x 96 | outdoor, D05, D06 |
| 12311 | Pollen Light | 40 x 80 | man | Y | no | 144 x 96 | D06 |
| 12312 | Corona Seedlight | 48 x 96 | man | Y | no | 160 x 112 | D06 |
| 12350 | Decanting Bank | 152 x 260 | huge | N | fixture | - | outdoor |
| 12351 | Decanting Bank | 152 x 260 | huge | N | fixture | - | outdoor |
| 12352 | Decanting Bank | 152 x 260 | huge | N | fixture | - | outdoor |
| 12353 | Decanting Bank | 152 x 260 | huge | N | fixture | - | outdoor |
| 12354 | Decanting Bank | 152 x 260 | huge | N | fixture | - | outdoor |
| 12355 | Decanting Bank | 152 x 260 | huge | N | fixture | - | outdoor |
| 12356 | Decanting Bank | 152 x 260 | huge | N | fixture | - | outdoor |
| 12357 | Decanting Bank | 152 x 260 | huge | N | fixture | - | outdoor |
| 12358 | Decanting Bank | 152 x 260 | huge | N | fixture | - | outdoor |
| 12359 | Decanting Bank | 152 x 260 | huge | N | fixture | - | outdoor |
| 12360 | Shrike | 50 x 80 | man | Y | no | 164 x 96 | D07 |
| 12361 | Butcher Shrike | 50 x 80 | man | Y | no | 164 x 96 | D07 |
| 12362 | Lammergeier | 65 x 104 | large | Y | no | 194 x 120 | D07 |
| 12369 | The Sunbird | 150 x 330 | huge | Y | its arena | - | D07 |
| 12400 | Peacock Hydra | 150 x 330 | huge | N | no | 364 x 346 | outdoor, D09 |
| 12401 | Crested Hydra | 165 x 363 | huge | N | no | 394 x 379 | outdoor, D09 |
| 12402 | Pavonine Hydra | 180 x 396 | huge | N | no | 424 x 412 | outdoor, D09 |
| 12409 | The Seven-Crowned | 240 x 520 | over huge | S | its arena | - | D09 |
| 12410 | Russet Treant | 100 x 480 | huge | N | rooted | - | outdoor, D09 |
| 12411 | Old Russet Treant | 110 x 528 | over huge | N | rooted | - | outdoor |
| 12412 | Crown Russet Treant | 120 x 576 | over huge | N | rooted | - | outdoor |
| 12420 | Furrowback | 190 x 380 | huge | N | no | 444 x 396 | outdoor |
| 12421 | Bull Furrowback | 209 x 418 | huge | N | no | 482 x 434 | outdoor |
| 12422 | Elder Furrowback | 228 x 456 | huge | N | no | 520 x 472 | outdoor |
| 12430 | Greenwolf | 55 x 130 | man | N | no | 174 x 146 | outdoor, D12 |
| 12431 | Mossback Wolf | 55 x 130 | man | N | no | 174 x 146 | outdoor |
| 12432 | Leafmane Alpha | 66 x 156 | large | N | no | 196 x 172 | outdoor, D12 |
| 12433 | Greenwolf Whelp | 38 x 91 | man | N | no | 140 x 107 | summoned only |
| 12440 | Garden Basilisk | 80 x 130 | large | N | no | 224 x 146 | outdoor, D09 |
| 12441 | Hedge Basilisk | 88 x 143 | large | N | no | 240 x 159 | outdoor, D09 |
| 12442 | King Basilisk | 100 x 162 | large | N | no | 264 x 178 | outdoor, D09 |
| 12450 | Brass Calf | 102 x 221 | large | N | no | 268 x 237 | D11 |
| 12451 | Bronze Bull | 120 x 260 | large | N | no | 304 x 276 | D11 |
| 12452 | Iron Bull | 134 x 291 | huge | N | no | 332 x 307 | D11 |
| 12459 | The First Bull | 190 x 420 | huge | N | its arena | - | D11 |
| 12460 | Mycoid | 70 x 190 | large | Y | no | 204 x 206 | outdoor, D08, D10, D12 |
| 12461 | Puffcap | 78 x 213 | large | Y | no | 220 x 229 | outdoor, D08, D10 |
| 12462 | Sporemother | 88 x 238 | large | Y | no | 240 x 254 | outdoor, D08, D10 |
| 12463 | Mould Carpet | 160 x 60 | huge | N | rooted | - | D10 |
| 12469 | Old Mould | 300 x 620 | over huge | N | its arena | - | D10 |
| 12470 | Cull | 140 x 300 | huge | N | no | 344 x 316 | outdoor, D10 |
| 12471 | Wingless Cull | 140 x 300 | huge | N | no | 344 x 316 | outdoor, D10 |
| 12472 | Great Cull | 168 x 360 | huge | N | no | 400 x 376 | outdoor, D10 |
| 12480 | Gleaner | 40 x 60 | man | Y | no | 144 x 76 | outdoor, D08, D11, D12 |
| 12481 | Rook Gleaner | 46 x 69 | man | Y | no | 156 x 85 | outdoor, D08 |
| 12482 | Carrion Gleaner | 52 x 78 | man | Y | no | 168 x 94 | outdoor |
| 12490 | Chaff Light | 40 x 80 | man | Y | no | 144 x 96 | outdoor, D08, D09, D10, D12 |
| 12491 | Ember Seedlight | 40 x 80 | man | Y | no | 144 x 96 | outdoor, D08, D09, D10, D12 |
| 12492 | Harvest Corona | 48 x 96 | man | Y | no | 160 x 112 | D08, D09, D10, D12 |
| 12500 | Paddy Serpent | 110 x 290 | large | YS | leashed to its water | - | outdoor, D09 |
| 12501 | Lotus Serpent | 121 x 319 | huge | YS | leashed to its water | - | outdoor, D09 |
| 12502 | Cistern Dragon | 132 x 348 | huge | YS | leashed to its water | - | D09 |
| 12510 | Decanting Bank | 152 x 260 | huge | N | fixture | - | outdoor |
| 12511 | Decanting Bank | 152 x 260 | huge | N | fixture | - | outdoor |
| 12512 | Decanting Bank | 152 x 260 | huge | N | fixture | - | outdoor |
| 12513 | Decanting Bank | 152 x 260 | huge | N | fixture | - | outdoor |
| 12514 | Decanting Bank | 152 x 260 | huge | N | fixture | - | outdoor |
| 12515 | Decanting Bank | 152 x 260 | huge | N | fixture | - | outdoor |
| 12516 | Decanting Bank | 152 x 260 | huge | N | fixture | - | outdoor |
| 12517 | Decanting Bank | 152 x 260 | huge | N | fixture | - | outdoor |
| 12518 | Decanting Bank | 152 x 260 | huge | N | fixture | - | outdoor |
| 12519 | Decanting Bank | 152 x 260 | huge | N | fixture | - | outdoor |
| 12520 | Decanting Bank | 152 x 260 | huge | N | fixture | - | outdoor |
| 12521 | Decanting Bank | 152 x 260 | huge | N | fixture | - | outdoor |
| 12539 | The Sire | 330 x 600 | over huge | N | its arena | - | outdoor |
| 12550 | Sensor Post | 50 x 360 | huge | N | fixture | - | outdoor |
| 12551 | Sensor Post | 50 x 360 | huge | N | fixture | - | outdoor |
| 12552 | Sensor Post | 50 x 360 | huge | N | fixture | - | outdoor |
| 12553 | Sensor Post | 50 x 360 | huge | N | fixture | - | outdoor |
| 12554 | Sensor Post | 50 x 360 | huge | N | fixture | - | outdoor |
| 12555 | Sensor Post | 50 x 360 | huge | N | fixture | - | outdoor |
| 12560 | Hung Hive | 70 x 160 | large | Y | fixture | - | outdoor |
| 12561 | Hung Seed Pod | 60 x 140 | man | Y | fixture | - | outdoor |
| 12570 | Thin Hedge Panel | 256 x 384 | huge | N | fixture | - | outdoor |
| 12571 | Cracked Pier | 200 x 640 | over huge | N | fixture | - | outdoor |
| 12572 | Ice Block | 200 x 320 | huge | N | fixture | - | outdoor |
| 12573 | Wax Cap | 120 x 160 | large | Y | fixture | - | outdoor |
| 12574 | Cracked Silo Wall | 256 x 640 | over huge | N | fixture | - | outdoor |
| 12575 | Brass Fence Panel | 256 x 320 | huge | N | fixture | - | outdoor |
| 12576 | Crust Plate | 400 x 48 | over huge | N | fixture | - | outdoor |
| 12577 | Hollow Log | 300 x 320 | huge | N | fixture | - | outdoor |
| 12578 | Fuel Cell | 120 x 256 | large | N | fixture | - | outdoor |
| 12579 | Side Hatch | 256 x 448 | huge | N | fixture | - | outdoor |
| 12580 | Glasshouse Pane | 128 x 320 | huge | N | fixture | - | outdoor |

## Each dungeon room's largest roamer against lane W's openings

From `placement.yml` (who is in the room) and `world/dungeons.yml` (the links that touch the room; panes, ladders and holes are not counted). "Fits" means the largest roaming body of the room passes the room's widest opening, so it can leave the room to chase. A room with only confined bodies needs nothing.

| Dungeon | Room | Largest roamer | Needs | Widest opening of the room | Fits |
| --- | --- | --- | --- | --- | --- |
| RIND | Skylight court | Glass Widow (80 x 126) | 224 x 236 | 9216 x 2560 (bridge) | yes |
| RIND | Antenna Field | Silverback Yeti (80 x 288) | 224 x 336 | 2048 x 1024 (arch) | yes |
| RIND | The Drift | Rime Colossus (91 x 286) | 246 x 336 | 2048 x 1024 (arch) | yes |
| RIND | Rimeworks foot | Rime Colossus (91 x 286) | 246 x 336 | 2048 x 1024 (arch) | yes |
| RIND | Spill canyon | Rime Colossus (91 x 286) | 246 x 302 | 1024 x 1024 (arch) | yes |
| D01 | Outer hatch | Frost Weaver (70 x 110) | 204 x 126 | 512 x 448 (door) | yes |
| D01 | Decon vestibule | Glass Widow (80 x 126) | 224 x 336 | 768 x 640 (gate) | yes |
| D02 | Index hall | Rime Sentry (80 x 253) | 224 x 336 | 768 x 640 (arch) | yes |
| D02 | Tube gallery | Rime Colossus (91 x 286) | 246 x 336 | 768 x 640 (arch) | yes |
| D02 | Thaw bay | Yeti (70 x 250) | 204 x 266 | 768 x 640 (arch) | yes |
| D02 | Pest file | Senior Arborist (64 x 320) | 192 x 336 | 384 x 384 (door) | yes |
| D02 | Manifest console | Arborist (64 x 320) | 192 x 336 | 768 x 640 (gate) | yes |
| D03 | Fin root | Rime Walker (70 x 220) | 204 x 236 | 512 x 448 (door) | yes |
| D03 | Coolant gallery | Glass Widow (80 x 126) | 224 x 142 | 768 x 640 (arch) | yes |
| D03 | Pump hall | Rime Colossus (91 x 286) | 246 x 336 | 768 x 640 (arch) | yes |
| D03 | Vane stair | Rime Colossus (91 x 286) | 246 x 302 | 768 x 640 (arch) | yes |
| D03 | Cold room | Rime Colossus (91 x 286) | 246 x 302 | 512 x 448 (door) | yes |
| D04 | Potting hall | Sower (70 x 170) | 204 x 186 | 512 x 448 (door) | yes |
| D04 | Palm house | Orchid Mantis (60 x 200) | 184 x 216 | 768 x 640 (arch) | yes |
| D04 | Fern house | Sower (70 x 170) | 204 x 186 | 768 x 640 (arch) | yes |
| D04 | Orchid house | Ghost Mantis (72 x 240) | 208 x 256 | 768 x 640 (arch) | yes |
| D04 | Lily tank | Damselfly (60 x 90) | 184 x 106 | 512 x 448 (door) | yes |
| D05 | Entrance cleft | Pollinator (50 x 120) | 164 x 136 | 512 x 448 (door) | yes |
| D05 | Honey hall | Soldier Pollinator (57 x 138) | 178 x 154 | 768 x 640 (arch) | yes |
| D05 | Brood comb | Soldier Pollinator (57 x 138) | 178 x 154 | 768 x 640 (arch) | yes |
| D05 | The dance floor | Sower (70 x 170) | 204 x 336 | 768 x 640 (arch) | yes |
| D05 | Wax works | Soldier Pollinator (57 x 138) | 178 x 154 | 512 x 448 (door) | yes |
| D06 | Root cellar | Corona Seedlight (48 x 96) | 160 x 112 | 768 x 640 (arch) | yes |
| D06 | Sapwood spiral | Ghost Mantis (72 x 240) | 208 x 256 | 896 x 640 (ramp) | yes |
| D06 | The Hollow | Royal Pheasant Griffin (90 x 213) | 244 x 229 | 896 x 640 (ramp) | yes |
| D06 | Burl chamber | Ghost Mantis (72 x 240) | 208 x 256 | 512 x 448 (door) | yes |
| D06 | Sap cistern | Plumed Couatl (60 x 180) | 184 x 196 | 512 x 448 (door) | yes |
| D06 | Bough hall | Royal Pheasant Griffin (90 x 213) | 244 x 362 | 768 x 640 (arch) | yes |
| D06 | The crown | Senior Arborist (64 x 320) | 192 x 336 | 768 x 640 (gate) | yes |
| D07 | Wire gate | Shrike (50 x 80) | 164 x 96 | 768 x 640 (gate) | yes |
| D07 | Lower perches | Hunting Griffin (80 x 190) | 224 x 206 | 768 x 640 (gate) | yes |
| D07 | Hanging gardens | Lammergeier (65 x 104) | 194 x 120 | 640 x 448 (ramp) | yes |
| D07 | Sprinkler valve | Rainmaker (66 x 121) | 196 x 137 | a deck in the open: flyers only | yes |
| D08 | Weighhouse | Field Sower (70 x 170) | 204 x 186 | 512 x 448 (door) | yes |
| D08 | Silo floor | Tiller (150 x 220) | 364 x 336 | 768 x 640 (arch) | yes |
| D08 | Chute hall | Sporemother (88 x 238) | 240 x 254 | 768 x 640 (arch) | yes |
| D08 | Dust loft | Rook Gleaner (46 x 69) | 156 x 86 | 768 x 640 (ramp) | yes |
| D08 | Seed vault | Row Sower (70 x 170) | 204 x 362 | 512 x 448 (door) | yes |
| D08 | Mill room | Harvest Corona (48 x 96) | 160 x 112 | 768 x 640 (gate) | yes |
| D09 | First cistern | Hedge Basilisk (88 x 143) | 240 x 159 | 768 x 640 (arch) | yes |
| D09 | Valve gallery | King Basilisk (100 x 162) | 264 x 178 | 768 x 640 (ramp) | yes |
| D09 | Second cistern | Peacock Hydra (150 x 330) | 364 x 346 | 768 x 640 (door) | yes |
| D09 | Root siphon | Pavonine Hydra (180 x 396) | 424 x 412 | 768 x 640 (door) | yes |
| D10 | First warm cellar | Cull (140 x 300) | 344 x 316 | 768 x 640 (door) | yes |
| D10 | Second warm cellar | Sporemother (88 x 238) | 240 x 254 | 768 x 640 (arch) | yes |
| D10 | Mycelium veils | Cull (140 x 300) | 344 x 316 | 768 x 640 (arch) | yes |
| D10 | Spore hall | Sporemother (88 x 238) | 240 x 254 | 768 x 640 (arch) | yes |
| D10 | The Cull pit | Great Cull (168 x 360) | 400 x 376 | 768 x 640 (ramp) | yes |
| D11 | Yard gate | Brass Calf (102 x 221) | 268 x 237 | 768 x 640 (gate) | yes |
| D11 | Stall rows | Iron Bull (134 x 291) | 332 x 336 | 768 x 640 (gate) | yes |
| D11 | Feed store | Iron Bull (134 x 291) | 332 x 307 | 512 x 448 (door) | yes |
| D12 | Intake throat | Master Pruner (50 x 77) | 164 x 93 | 768 x 640 (arch) | yes |
| D12 | Belt hall | Field Sower (70 x 170) | 204 x 362 | 768 x 640 (arch) | yes |
| D12 | Threshing drum | Harvest Arborist (64 x 320) | 192 x 336 | 768 x 640 (arch) | yes |
| D12 | Engine room | Harvest Arborist (64 x 320) | 192 x 336 | 512 x 448 (door) | yes |
| D12 | Sieve decks | Mycoid (70 x 190) | 204 x 206 | 1024 x 768 (gate) | yes |
| D12 | Tiller hangar | Tiller (150 x 220) | 364 x 362 | 1024 x 768 (gate) | yes |
| D12 | Chaff pit | Leafmane Alpha (66 x 156) | 196 x 172 | 768 x 640 (ramp) | yes |
| D13 | Tower climb | Harvest Arborist (64 x 320) | 192 x 336 | 512 x 448 (lift) | yes |
| D13 | Sky hatch | Heliostat (100 x 300) | 264 x 316 | 768 x 640 (ramp) | yes |
| D13 | Rail gantries | Burning Glass (100 x 300) | 264 x 362 | 2048 x 640 (bridge) | yes |
| D13 | Heliostat array | Solar Array (115 x 345) | 294 x 361 | 2048 x 640 (bridge) | yes |
| D13 | Panel store | Lamp Arborist (69 x 346) | 202 x 362 | 512 x 448 (door) | yes |
| D14 | Calendar hall | Solar Array (115 x 345) | 294 x 362 | 1024 x 768 (gate) | yes |
| D14 | Winter ring | Rime Colossus (91 x 286) | 246 x 336 | 768 x 640 (arch) | yes |
| D14 | Spring ring | Ghost Mantis (72 x 240) | 208 x 336 | 768 x 640 (arch) | yes |
| D14 | Harvest ring | Deep Tiller (168 x 246) | 400 x 361 | 768 x 640 (arch) | yes |

Rooms whose largest roamer does not fit: 0.

## Each dungeon's largest roamers against its narrowest opening (lane W's test)

The widest and the tallest roaming body placed anywhere in the dungeon against the narrowest and the lowest opening a monster can use there (doors, arches, gates, ramps, lifts, bridges).

| Dungeon | Widest roamer | Tallest roamer | Needs | Narrowest, lowest opening | To spare | Fits |
| --- | --- | --- | --- | --- | --- | --- |
| RIND | Rime Colossus (91 x 286) | Arborist (64 x 320) | 246 x 336 | 768 x 640 | 522, 304 | yes |
| D01 | Glass Widow (80 x 126) | Arborist (64 x 320) | 224 x 336 | 512 x 448 | 288, 112 | yes |
| D02 | Rime Colossus (91 x 286) | Arborist (64 x 320) | 246 x 336 | 384 x 384 | 138, 48 | yes |
| D03 | Rime Colossus (91 x 286) | Arborist (64 x 320) | 246 x 336 | 512 x 448 | 266, 112 | yes |
| D04 | Ghost Mantis (72 x 240) | Ghost Mantis (72 x 240) | 208 x 256 | 512 x 448 | 304, 192 | yes |
| D05 | Sower (70 x 170) | Senior Arborist (64 x 320) | 204 x 336 | 512 x 448 | 308, 112 | yes |
| D06 | Royal Pheasant Griffin (90 x 213) | Head Arborist (69 x 346) | 244 x 362 | 512 x 448 | 268, 86 | yes |
| D07 | Hunting Griffin (80 x 190) | Hunting Griffin (80 x 190) | 224 x 206 | 640 x 448 | 416, 242 | yes |
| D08 | Tiller (150 x 220) | Lamp Arborist (69 x 346) | 364 x 362 | 512 x 448 | 148, 86 | yes |
| D09 | Pavonine Hydra (180 x 396) | Pavonine Hydra (180 x 396) | 424 x 412 | 768 x 640 | 344, 228 | yes |
| D10 | Great Cull (168 x 360) | Great Cull (168 x 360) | 400 x 376 | 512 x 448 | 112, 72 | yes |
| D11 | Iron Bull (134 x 291) | Harvest Arborist (64 x 320) | 332 x 336 | 512 x 448 | 180, 112 | yes |
| D12 | Tiller (150 x 220) | Lamp Arborist (69 x 346) | 364 x 362 | 512 x 448 | 148, 86 | yes |
| D13 | Solar Array (115 x 345) | Lamp Arborist (69 x 346) | 294 x 362 | 512 x 448 | 218, 86 | yes |
| D14 | Deep Tiller (168 x 246) | Lamp Arborist (69 x 346) | 400 x 362 | 768 x 640 | 368, 278 | yes |
