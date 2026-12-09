# Kore: every monster row with its numbers

Written by `tools/derive.py` from `monsters.yml`; do not edit. Damage is the average of one hit of attack 1 (the dice beside it). Resistances in the table order: fire, air, water, earth, mind, spirit, body, light, dark, physical. Body sizes are in BODIES.md.

## Gardeners

| Id | Name | L | HP | AC | XP | Attack 1 | Avg | Attack 2 | Spells | Bonus | Fly | Speed | Resistances | Shield | Modifiers | Seed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 12010 | Pruner | 35 | 140 | 29 | 945 | Phys 3D7+9 | 21 |  |  |  | Y | 420 | 18 0 18 18 Imm Imm Imm 38 18 21 |  | mm9_ai |  |
| 12011 | Hedge Pruner | 50 | 240 | 40 | 1800 | Phys 4D8+11 | 29 |  |  |  | Y | 420 | 25 0 25 25 Imm Imm Imm 45 25 25 |  | mm9_ai |  |
| 12012 | Topiary Pruner | 65 | 370 | 55 | 2925 | Phys 5D8+15 | 38 |  |  |  | Y | 420 | 32 0 32 32 Imm Imm Imm 52 32 33 |  | mm9_ai |  |
| 12020 | Arborist | 60 | 540 | 50 | 4200 | Phys 7D8+18 | 50 | 25% Phys 5D7+15 (KRSawDisc) |  |  | N | 230 | 30 0 30 30 Imm Imm Imm 50 30 30 |  | true_aim |  |
| 12021 | Senior Arborist | 75 | 790 | 65 | 6375 | Phys 9D8+24 | 65 | 30% Phys 6D8+18 (KRSawDisc) |  |  | N | 230 | 38 0 38 38 Imm Imm Imm 58 38 37 |  | never_staggers, true_aim |  |
| 12022 | Head Arborist | 90 | 1100 | 80 | 9000 | Phys 12D8+31 | 85 | 35% Phys 8D8+23 (KRSawDisc) | 15% Blades M17 |  | N | 230 | 45 0 45 45 Imm Imm Imm 65 45 45 |  | never_staggers, true_aim |  |
| 12030 | Sower | 55 | 470 | 45 | 3575 | Earth 7D7+18 (KRSeedPod) | 46 |  |  |  | N | 160 | 28 0 28 28 Imm Imm Imm 48 28 27 |  | missile_blast, missile_spawn, kites_party |  |
| 12031 | Broadcast Sower | 70 | 700 | 60 | 5600 | Earth 8D8+22 (KRSeedPod) | 58 |  |  |  | N | 160 | 35 0 35 35 Imm Imm Imm 55 35 35 |  | missile_blast, missile_spawn, kites_party |  |
| 12032 | Drill Sower | 85 | 980 | 75 | 8075 | Earth 11D8+29 (KRSeedPod) | 78 |  |  |  | N | 160 | 42 0 42 42 Imm Imm Imm 62 42 43 |  | missile_blast, missile_spawn, kites_party |  |
| 12033 | Snap Pod | 45 | 140 | 36 | 0 | Phys 5D8+16 | 38 |  |  |  | N | 0 | 22 0 22 22 Imm Imm Imm 42 22 24 |  | anchored |  |
| 12040 | Mister | 50 | 240 | 40 | 3000 | Water 3D7+9 (Water) | 21 |  |  | Weak | Y | 220 | 25 0 25 25 Imm Imm Imm 45 25 25 |  |  |  |
| 12041 | Fogger | 65 | 370 | 55 | 4875 | Water 4D7+11 (Water) | 27 |  |  | Weak | Y | 220 | 32 0 32 32 Imm Imm Imm 52 32 33 |  |  |  |
| 12042 | Rainmaker | 80 | 530 | 70 | 7200 | Water 5D8+13 (Water) | 36 |  |  | Weak | Y | 220 | 40 0 40 40 Imm Imm Imm 60 40 40 |  |  |  |
| 12050 | Tiller | 100 | 1700 | 90 | 11000 | Phys 16D8+43 | 115 |  |  |  | N | 200 | 55 0 55 55 Imm Imm Imm 75 55 50 |  | never_staggers, charge |  |
| 12051 | Harrow Tiller | 110 | 2000 | 98 | 13200 | Phys 21D7+61 | 145 |  |  |  | N | 200 | 59 0 59 59 Imm Imm Imm 79 59 54 |  | never_staggers, charge |  |
| 12052 | Deep Tiller | 120 | 2350 | 106 | 15600 | Phys 27D7+80 | 188 |  |  |  | N | 200 | 63 0 63 63 Imm Imm Imm 83 63 58 |  | never_staggers, charge |  |
| 12059 | **Old Share** | 125 | 4500 | 110 | 84375 | Phys 30D7+90 | 210 |  |  |  | N | 170 | 65 0 65 65 Imm Imm Imm 85 65 60 |  | never_staggers, charge |  |
| 12060 | Heliostat | 105 | 1400 | 94 | 12075 | Light 19D7+54 (KRSunbeam) | 130 |  |  |  | N | 140 | 57 0 57 57 Imm Imm Imm Imm 57 52 |  | never_staggers |  |
| 12061 | Burning Glass | 115 | 1650 | 102 | 14375 | Light 24D7+71 (KRSunbeam) | 167 |  |  |  | N | 140 | 61 0 61 61 Imm Imm Imm Imm 61 56 |  | never_staggers |  |
| 12062 | Solar Array | 125 | 1950 | 110 | 16875 | Light 30D7+90 (KRSunbeam) | 210 |  | 20% Light Bolt G84 |  | N | 140 | 65 0 65 65 Imm Imm Imm Imm 65 60 |  | never_staggers |  |
| 12063 | Lamp Mirror | 125 | 1550 | 110 | 16875 | Light 30D7+90 (KRSunbeam) | 210 |  |  |  | N | 140 | 65 0 65 65 Imm Imm Imm Imm 65 60 | link source | never_staggers |  |
| 12070 | Orchard Pruner | 100 | 780 | 90 | 6600 | Phys 12D7+32 | 80 |  |  |  | Y | 420 | 55 0 55 55 Imm Imm Imm 75 55 50 |  | mm9_ai |  |
| 12071 | Reaper Pruner | 108 | 890 | 96 | 7646 | Phys 14D7+41 | 97 |  |  |  | Y | 420 | 58 0 58 58 Imm Imm Imm 78 58 53 |  | mm9_ai |  |
| 12072 | Master Pruner | 116 | 1000 | 103 | 8770 | Phys 17D7+52 | 120 |  |  |  | Y | 420 | 61 0 61 61 Imm Imm Imm 81 61 56 |  | mm9_ai |  |
| 12080 | Orchard Arborist | 105 | 1400 | 94 | 12075 | Phys 19D7+54 | 130 | 30% Phys 13D7+39 (KRSawDisc) |  |  | N | 230 | 57 0 57 57 Imm Imm Imm 77 57 52 |  | never_staggers, true_aim |  |
| 12081 | Harvest Arborist | 115 | 1650 | 102 | 14375 | Phys 24D7+71 | 167 | 30% Phys 17D7+49 (KRSawDisc) | 15% Blades M33 |  | N | 230 | 61 0 61 61 Imm Imm Imm 81 61 56 |  | never_staggers, true_aim |  |
| 12082 | Lamp Arborist | 125 | 1950 | 110 | 16875 | Phys 30D7+90 | 210 | 35% Phys 21D7+63 (KRSawDisc) | 20% Blades G42 |  | N | 230 | 65 0 65 65 Imm Imm Imm 85 65 60 | 1200 KoreField | never_staggers, true_aim |  |
| 12090 | Field Sower | 102 | 1350 | 92 | 11424 | Earth 17D8+44 (KRSeedPod) | 121 |  |  |  | N | 160 | 56 0 56 56 Imm Imm Imm 76 56 51 |  | missile_blast, missile_spawn, kites_party |  |
| 12091 | Row Sower | 110 | 1550 | 98 | 13200 | Earth 21D7+61 (KRSeedPod) | 145 |  |  |  | N | 160 | 59 0 59 59 Imm Imm Imm 79 59 54 |  | missile_blast, missile_spawn, kites_party |  |
| 12092 | Seed Drill | 118 | 1750 | 104 | 15104 | Earth 26D7+76 (KRSeedPod) | 180 |  |  |  | N | 160 | 62 0 62 62 Imm Imm Imm 82 62 57 |  | missile_blast, missile_spawn, kites_party |  |
| 12093 | Snap Pod | 92 | 450 | 82 | 0 | Phys 13D7+39 | 91 |  |  |  | N | 0 | 47 0 47 47 Imm Imm Imm 67 47 46 |  | anchored |  |
| 12109 | **The Hatch Warden** | 90 | 1250 | 80 | 22500 | Ener 10D7+28 (Ener) | 68 |  |  |  | N | 0 | 45 0 45 45 Imm Imm Imm 65 45 45 | 800 KoreField link source | never_staggers, anchored, frenzy |  |
| 12112 | **The Winter Warden** | 110 | 2350 | 98 | 79200 | Water 21D7+61 | 145 | 30% Water 14D8+38 (Cold) | 25% IceBlast G20; 25% IceBolt G36 | Paralyze | N | 220 | 0 0 Imm 59 Imm Imm Imm 79 59 54 | 1175 KoreField | never_staggers, frenzy |  |
| 12113 | **The Spring Warden** | 115 | 3550 | 102 | 86250 | Phys 24D7+71 | 167 |  | 30% Blades G33; 15% Deadly Swarm G40 |  | N | 220 | 61 0 61 61 Imm Imm Imm 81 61 56 |  | never_staggers, charge |  |
| 12115 | **The Harvest Warden** | 140 | 5800 | 121 | 168000 | Phys 34D7+104 | 240 |  | 25% Shrapmetal G14; 20% Blades G48 | BrkArmor | N | 220 | 70 0 70 70 Imm Imm Imm 90 70 64 |  | never_staggers, frenzy, detonate |  |
| 12116 | **The Lamplighter** | 145 | 5800 | 125 | 179800 | Phys 36D7+106 | 250 | 40% Light 25D7+75 (KRSunbeam) | 30% Light Bolt G100 |  | N | 220 | 72 0 72 72 Imm Imm Imm Imm 72 65 | 2900 KoreWard (linked) | never_staggers, frenzy |  |
| 12121 | **The Archivist** | 100 | 2350 | 90 | 55000 | Water 16D8+43 (Cold) | 115 | 40% Water 12D7+32 (Cold) | 25% IceBolt G29 |  | N | 0 | 55 0 55 55 Imm Imm Imm 75 55 50 |  | never_staggers, anchored, missile_blast |  |
| 12124 | **The Miller** | 130 | 5400 | 114 | 127400 | Phys 31D8+80 | 220 |  | 30% Rock Blast G49 | BrkArmor | N | 170 | 67 0 67 67 Imm Imm Imm 87 67 61 | 1782 KoreField | never_staggers, detonate |  |
| 12130 | Seed Pod | 110 | 310 | 98 | 0 | Phys - | 0 |  |  |  | N | 0 | 0 0 59 59 Imm Imm Imm 79 59 0 |  | anchored |  |
| 12139 | **The Husbandman** | 160 | 7750 | 135 | 272000 | Phys 40D7+120 | 280 | 35% Phys 28D7+84 (KRSawDisc) | 30% Blades G56; 20% Shrapmetal G18 | BrkArmor | N | 0 | 75 0 75 75 Imm Imm Imm 95 75 70 | 3875 KoreWard | never_staggers, anchored, true_aim, detonate |  |

## Stock

| Id | Name | L | HP | AC | XP | Attack 1 | Avg | Attack 2 | Spells | Bonus | Fly | Speed | Resistances | Shield | Modifiers | Seed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 12340 | Frost Weaver | 30 | 140 | 25 | 1200 | Phys 4D7+10 | 26 |  |  | Poison2 | N | 320 | 0 25 Imm 15 15 15 15 15 15 5 |  |  | aimgrain |
| 12341 | Rime Weaver | 42 | 240 | 34 | 2184 | Phys 5D8+13 | 36 |  |  | Poison3 | N | 320 | 0 31 Imm 21 21 21 21 21 21 8 |  |  | aimgrain |
| 12342 | Glass Widow | 55 | 370 | 45 | 3575 | Phys 7D7+18 | 46 |  | 25% Paralyze M5 | Poison3 | N | 320 | 0 38 Imm 28 28 28 28 28 28 12 |  | spell_conditions | aimgrain |
| 12320 | Rime Walker | 35 | 270 | 29 | 1575 | Water 4D8+12 | 30 | 25% Water 3D7+9 (Cold) |  |  | N | 200 | 0 28 Imm 18 18 18 18 18 18 6 |  |  | stonefruit |
| 12321 | Rime Sentry | 50 | 480 | 40 | 3000 | Water 6D7+18 | 42 | 30% Water 4D8+11 (Cold) |  |  | N | 200 | 0 35 Imm 25 25 25 25 25 25 10 |  |  | stonefruit |
| 12322 | Rime Colossus | 65 | 740 | 55 | 4875 | Water 8D7+22 | 54 | 30% Water 5D8+15 (Cold) | 20% IceBolt M13 | Paralyze | N | 200 | 0 42 Imm 32 32 32 32 32 32 18 |  | never_staggers | stonefruit |
| 12330 | Yeti Yearling | 40 | 280 | 32 | 2000 | Phys 5D7+14 | 34 | 25% Phys 3D9+9 (Rock) |  |  | N | 280 | 0 30 Imm 20 20 20 20 20 20 8 |  | frenzy | ironwood |
| 12331 | Yeti | 55 | 470 | 45 | 3575 | Phys 7D7+18 | 46 | 30% Phys 5D7+12 (Rock) |  |  | N | 280 | 0 38 Imm 28 28 28 28 28 28 12 |  | frenzy | ironwood |
| 12332 | Silverback Yeti | 70 | 700 | 60 | 5600 | Phys 8D8+22 | 58 | 30% Phys 6D7+17 (Rock) |  | Weak | N | 280 | 0 45 Imm 35 35 35 35 35 35 20 |  | never_staggers, frenzy | ironwood |
| 12210 | Snapdragon | 50 | 400 | 40 | 3000 | Body 6D7+18 (KRSpit) | 42 |  |  | Poison2 | N | 0 | 0 25 45 Imm Imm 25 45 25 25 10 |  | anchored, missile_blast | aimgrain |
| 12211 | Tall Snapdragon | 62 | 570 | 52 | 4464 | Body 7D8+20 (KRSpit) | 52 |  |  | Poison2 | N | 0 | 0 31 51 Imm Imm 31 51 31 31 16 |  | anchored, missile_blast | aimgrain |
| 12212 | Tyrant Snapdragon | 75 | 790 | 65 | 6375 | Body 9D8+24 (KRSpit) | 65 |  | 25% Poison Spray M12 | Poison3 | N | 0 | 0 38 58 Imm Imm 38 58 38 38 22 |  | anchored, missile_blast | aimgrain |
| 12220 | Pollinator | 50 | 280 | 40 | 3000 | Phys 5D7+14 | 34 |  |  | Poison2 | Y | 340 | 0 25 25 25 35 25 35 25 25 10 |  |  | clover |
| 12221 | Forager | 60 | 380 | 50 | 4200 | Phys 6D7+16 | 40 |  |  | Poison2 | Y | 340 | 0 30 30 30 40 30 40 30 30 15 |  |  | clover |
| 12222 | Soldier Pollinator | 72 | 510 | 62 | 5904 | Phys 7D7+21 | 49 |  |  | Poison3 | Y | 340 | 0 36 36 36 46 36 46 36 36 21 |  |  | clover |
| 12223 | Brood Pollinator | 45 | 170 | 36 | 619 | Phys 4D8+12 | 30 |  |  | Poison1 | Y | 340 | 0 22 22 22 32 22 32 22 22 9 |  |  |  |
| 12229 | **The Comb Queen** | 105 | 2950 | 94 | 72450 | Phys 19D7+54 | 130 | 35% Body 13D7+39 (KRHoney) | 25% Deadly Swarm G31 | Poison3 | Y | 200 | 0 57 57 57 67 57 67 57 57 37 |  | never_staggers, missile_blast, frenzy |  |
| 12230 | Orchid Mantis | 60 | 540 | 50 | 4200 | Phys 7D8+18 | 50 |  |  | Weak | N | 300 | 30 30 30 40 30 30 40 30 30 15 |  | blink | aimgrain |
| 12231 | Petal Mantis | 72 | 730 | 62 | 5904 | Phys 9D7+25 | 61 |  |  | Weak | N | 300 | 36 36 36 46 36 36 46 36 36 21 |  | blink | aimgrain |
| 12232 | Ghost Mantis | 85 | 980 | 75 | 8075 | Phys 11D8+29 | 78 |  |  | Paralyze | N | 300 | 42 42 42 52 42 42 52 42 42 28 |  | blink | aimgrain |
| 12239 | **The Pale Lady** | 100 | 2950 | 90 | 55000 | Phys 16D8+43 | 115 |  |  | Paralyze | N | 320 | 55 55 55 65 55 55 65 55 55 35 |  | never_staggers, charge |  |
| 12240 | Blossom Treant | 62 | 740 | 52 | 4464 | Phys 7D8+20 | 52 | 40% Earth 5D8+14 (Earth) |  |  | N | 0 | 0 31 51 Imm Imm 31 51 31 31 16 |  | anchored, never_staggers, missile_blast | ironwood |
| 12241 | Old Blossom Treant | 76 | 1050 | 66 | 6536 | Phys 9D8+26 | 66 | 40% Earth 7D7+18 (Earth) |  |  | N | 0 | 0 38 58 Imm Imm 38 58 38 38 23 |  | anchored, never_staggers, missile_blast | ironwood |
| 12242 | Crown Blossom Treant | 90 | 1400 | 80 | 9000 | Phys 12D8+31 | 85 | 45% Earth 8D8+23 (Earth) |  | Weak | N | 0 | 0 45 65 Imm Imm 45 65 45 45 30 |  | anchored, never_staggers, missile_blast | ironwood |
| 12260 | Pheasant Griffin | 60 | 540 | 50 | 4200 | Phys 7D8+18 | 50 |  |  |  | Y | 330 | 30 30 30 40 30 30 40 30 30 15 |  | charge | skyseed |
| 12261 | Hunting Griffin | 72 | 730 | 62 | 5904 | Phys 9D7+25 | 61 |  |  |  | Y | 330 | 36 36 36 46 36 36 46 36 36 21 |  | charge | skyseed |
| 12262 | Royal Pheasant Griffin | 84 | 960 | 74 | 7896 | Phys 11D7+33 | 77 |  |  | Afraid | Y | 330 | 42 42 42 52 42 42 52 42 42 27 |  | charge | skyseed |
| 12269 | **The First Griffin** | 85 | 1250 | 75 | 24225 | Phys 11D8+29 | 78 |  |  | Afraid | Y | 330 | 42 42 42 52 42 42 52 42 42 28 |  | never_staggers, charge |  |
| 12270 | Damselfly | 50 | 240 | 40 | 3000 | Phys 4D8+11 | 29 |  |  |  | Y | 440 | 0 25 25 25 35 25 35 25 25 10 |  | mm9_ai | pearl |
| 12271 | Jewel Damselfly | 60 | 320 | 50 | 4200 | Phys 5D7+15 | 35 |  |  | Weak | Y | 440 | 0 30 30 30 40 30 40 30 30 15 |  | mm9_ai | pearl |
| 12272 | Emperor Damselfly | 70 | 420 | 60 | 5600 | Phys 6D7+17 | 41 |  |  | Weak | Y | 440 | 0 35 35 35 45 35 45 35 35 20 |  | mm9_ai | pearl |
| 12280 | Koi Serpent | 65 | 620 | 55 | 4875 | Phys 8D7+22 | 54 | 35% Water 5D8+15 (Water) |  |  | YS | 180 | 32 0 Imm 42 32 32 42 32 32 18 |  | missile_blast | pearl |
| 12281 | Brocade Serpent | 78 | 840 | 68 | 6864 | Phys 10D7+29 | 69 | 40% Water 7D7+20 (Water) |  |  | YS | 180 | 39 0 Imm 49 39 39 49 39 39 24 |  | missile_blast | pearl |
| 12282 | Dragon Koi | 92 | 1100 | 82 | 9384 | Phys 13D7+39 | 91 | 40% Water 9D7+28 (Water) |  | Afraid | YS | 180 | 47 0 Imm 57 47 47 57 47 47 31 |  | missile_blast | pearl |
| 12289 | **The Thawed** | 95 | 1950 | 85 | 39900 | Phys 14D8+37 | 100 | 40% Water 10D7+30 (Cold) |  | Afraid | YS | 180 | 0 0 Imm 60 50 50 60 50 50 32 |  | never_staggers, missile_blast, detonate, blink |  |
| 12300 | Plumed Couatl | 68 | 670 | 58 | 5304 | Phys 8D7+24 | 56 |  | 35% Lightning Bolt M12; 15% Sparks M10 |  | N | 240 | 34 Imm 34 44 34 34 44 34 34 19 |  | kites_party | skyseed |
| 12301 | Sun Couatl | 80 | 880 | 70 | 7200 | Phys 10D8+26 | 72 |  | 35% Lightning Bolt M16; 20% Sparks M14 |  | N | 240 | 40 Imm 40 50 40 40 50 40 40 25 |  | kites_party | skyseed |
| 12302 | Feathered Elder | 92 | 1100 | 82 | 9384 | Phys 13D7+39 | 91 |  | 40% Lightning Bolt G20; 20% Sparks G16 |  | N | 240 | 47 Imm 47 57 47 47 57 47 47 31 |  | kites_party | skyseed |
| 12310 | Seedlight | 55 | 280 | 45 | 3575 | Light 5D7+12 | 32 |  |  | DrainSP | Y | 260 | 28 28 28 28 Imm 28 28 Imm 0 32 |  |  | skyseed |
| 12311 | Pollen Light | 68 | 400 | 58 | 5304 | Light 6D7+15 | 39 |  | 20% Mind Blast E18 | DrainSP | Y | 260 | 34 34 34 34 Imm 34 34 Imm 0 39 |  |  | skyseed |
| 12312 | Corona Seedlight | 80 | 530 | 70 | 7200 | Light 7D8+19 | 50 |  | 25% Mind Blast M24 | DrainSP | Y | 260 | 40 40 40 40 Imm 40 40 Imm 0 45 |  |  | skyseed |
| 12360 | Shrike | 70 | 490 | 60 | 5600 | Phys 7D7+18 | 46 |  |  |  | Y | 380 | 35 35 35 45 35 35 45 35 35 20 |  |  |  |
| 12361 | Butcher Shrike | 80 | 620 | 70 | 7200 | Phys 8D8+21 | 57 |  |  | Weak | Y | 380 | 40 40 40 50 40 40 50 40 40 25 |  |  |  |
| 12362 | Lammergeier | 90 | 760 | 80 | 9000 | Phys 10D7+28 | 68 |  |  | Afraid | Y | 380 | 45 45 45 55 45 45 55 45 45 30 |  |  |  |
| 12369 | **The Sunbird** | 120 | 3550 | 106 | 93600 | Fire 27D7+80 (Fire) | 188 |  | 25% Incinerate G19; 25% Fireball G32 |  | Y | 300 | Imm 63 0 73 63 63 73 63 63 43 |  | never_staggers, missile_blast |  |
| 12400 | Peacock Hydra | 105 | 1850 | 94 | 12075 | Phys 19D7+54 | 130 | 35% Water 13D7+39 (Water) |  |  | N | 200 | 57 57 57 67 57 57 67 57 57 37 |  | never_staggers, missile_blast | stonefruit |
| 12401 | Crested Hydra | 115 | 2150 | 102 | 14375 | Phys 24D7+71 | 167 | 35% Water 17D7+49 (Water) |  | Poison3 | N | 200 | 61 61 61 71 61 61 71 61 61 41 |  | never_staggers, missile_blast | stonefruit |
| 12402 | Pavonine Hydra | 125 | 2500 | 110 | 16875 | Phys 30D7+90 | 210 | 40% Water 21D7+63 (Water) | 20% Acid Burst M40 | Poison3 | N | 200 | 65 65 65 75 65 65 75 65 65 45 |  | never_staggers, missile_blast | stonefruit |
| 12409 | **The Seven-Crowned** | 130 | 5400 | 114 | 127400 | Phys 31D8+80 | 220 | 40% Water 22D7+66 (Water) | 30% Acid Burst G42; 20% Poison Spray G20 | Poison3 | S | 180 | 67 67 67 77 67 67 77 67 67 46 |  | never_staggers, missile_blast |  |
| 12410 | Russet Treant | 104 | 1800 | 93 | 11856 | Phys 18D7+55 | 127 | 40% Earth 13D7+37 (Earth) |  |  | N | 0 | 0 57 77 Imm Imm 57 77 57 57 37 |  | anchored, never_staggers, missile_blast | ironwood |
| 12411 | Old Russet Treant | 112 | 2050 | 100 | 13664 | Phys 22D7+66 | 154 | 40% Earth 15D8+40 (Earth) |  | Weak | N | 0 | 0 60 80 Imm Imm 60 80 60 60 40 |  | anchored, never_staggers, missile_blast | ironwood |
| 12412 | Crown Russet Treant | 122 | 2400 | 108 | 16104 | Phys 28D7+85 | 197 | 45% Earth 20D7+58 (Earth) | 20% Rock Blast M44 | Weak | N | 0 | 0 64 84 Imm Imm 64 84 64 64 44 |  | anchored, never_staggers, missile_blast | ironwood |
| 12430 | Greenwolf | 100 | 1050 | 90 | 11000 | Phys 16D8+43 | 115 |  |  |  | N | 400 | 55 55 55 65 55 55 65 55 55 35 |  |  | quickpod |
| 12431 | Mossback Wolf | 108 | 1200 | 96 | 12744 | Phys 20D7+59 | 139 |  |  | Weak | N | 400 | 58 58 58 68 58 58 68 58 58 38 |  |  | quickpod |
| 12432 | Leafmane Alpha | 118 | 1400 | 104 | 15104 | Phys 26D7+76 | 180 |  |  | Afraid | N | 400 | 62 62 62 72 62 62 72 62 62 42 |  | never_staggers, frenzy | quickpod |
| 12433 | Greenwolf Whelp | 92 | 450 | 82 | 2346 | Phys 13D7+39 | 91 |  |  |  | N | 400 | 47 47 47 57 47 47 57 47 47 31 |  |  |  |
| 12440 | Garden Basilisk | 102 | 1350 | 92 | 11424 | Phys 17D8+44 | 121 |  | 25% Paralyze M5 | Poison3 | N | 220 | 56 56 56 Imm 56 56 66 56 56 36 |  | spell_conditions | stonefruit |
| 12441 | Hedge Basilisk | 112 | 1600 | 100 | 13664 | Phys 22D7+66 | 154 |  | 25% Paralyze M8 | Poison3 | N | 220 | 60 60 60 Imm 60 60 70 60 60 40 |  | spell_conditions | stonefruit |
| 12442 | King Basilisk | 122 | 1850 | 108 | 16104 | Phys 28D7+85 | 197 |  | 30% Paralyze G10 | Stone | N | 220 | 64 64 64 Imm 64 64 74 64 64 44 |  | never_staggers, spell_conditions | stonefruit |
| 12450 | Brass Calf | 108 | 1800 | 96 | 12744 | Phys 20D7+59 | 139 |  |  |  | N | 240 | Imm Imm 58 58 58 58 58 58 58 53 |  | never_staggers, charge | ironwood |
| 12451 | Bronze Bull | 116 | 2050 | 103 | 14616 | Phys 24D8+63 | 171 |  |  | Paralyze | N | 240 | Imm Imm 61 61 61 61 61 61 61 56 |  | never_staggers, charge | ironwood |
| 12452 | Iron Bull | 124 | 2300 | 109 | 16616 | Phys 29D8+75 | 206 |  |  | Paralyze | N | 240 | Imm Imm 65 65 65 65 65 65 65 60 |  | never_staggers, charge | ironwood |
| 12459 | **The First Bull** | 135 | 5800 | 118 | 137025 | Phys 33D7+98 | 230 |  | 10% Stone Skin G30 | Paralyze | N | 260 | Imm Imm 68 68 68 68 68 68 68 63 |  | never_staggers, charge |  |
| 12460 | Mycoid | 100 | 1300 | 90 | 11000 | Body 16D8+43 | 115 |  | 20% Toxic Cloud E8 |  | Y | 170 | 0 55 55 55 Imm 55 Imm 55 65 35 |  |  | clover |
| 12461 | Puffcap | 108 | 1500 | 96 | 12744 | Body 20D7+59 | 139 |  | 25% Toxic Cloud M10 | Poison3 | Y | 170 | 0 58 58 58 Imm 58 Imm 58 68 38 |  |  | clover |
| 12462 | Sporemother | 116 | 1700 | 103 | 14616 | Body 24D8+63 | 171 |  | 25% Toxic Cloud M14 | Disease3 | Y | 170 | 0 61 61 61 Imm 61 Imm 61 71 41 |  |  | clover |
| 12463 | Mould Carpet | 110 | 460 | 98 | 3300 | Body - | 0 |  |  |  | N | 0 | 0 50 50 50 Imm 59 Imm 50 50 80 |  | anchored |  |
| 12469 | **Old Mould** | 135 | 5400 | 118 | 137025 | Body 33D7+98 (KRSpit) | 230 | 40% Body 23D7+69 (KRSpit) | 30% Toxic Cloud G30; 20% Poison Spray G22 | Disease3 | N | 0 | 0 68 68 68 Imm 68 Imm 68 78 48 |  | never_staggers, anchored, missile_blast |  |
| 12470 | Cull | 104 | 1950 | 93 | 11856 | Phys 18D7+55 | 127 |  |  | Disease3 | N | 170 | 57 57 57 67 57 57 Imm 57 77 37 |  | never_staggers | stonefruit |
| 12471 | Wingless Cull | 112 | 2250 | 100 | 13664 | Phys 22D7+66 | 154 |  | 20% Spirit Lash M32 | Disease3 | N | 170 | 60 60 60 70 60 60 Imm 60 80 40 |  | never_staggers | stonefruit |
| 12472 | Great Cull | 120 | 2500 | 106 | 15600 | Phys 27D7+80 | 188 |  | 25% Spirit Lash G40 | Curse | N | 170 | 63 63 63 73 63 63 Imm 63 83 43 |  | never_staggers | stonefruit |
| 12490 | Chaff Light | 100 | 780 | 90 | 11000 | Light 12D7+32 | 80 |  | 20% Mind Blast M39 | DrainSP | Y | 260 | 55 55 55 55 Imm 55 55 Imm 0 55 |  |  | skyseed |
| 12491 | Ember Seedlight | 108 | 890 | 96 | 12744 | Light 14D7+41 | 97 |  | 25% Mind Blast M47 | DrainSP | Y | 260 | 58 58 58 58 Imm 58 58 Imm 0 58 |  |  | skyseed |
| 12492 | Harvest Corona | 116 | 1000 | 103 | 14616 | Light 17D7+52 | 120 |  | 25% Psychic Shock M17 | DrainSP | Y | 260 | 61 61 61 61 Imm 61 61 Imm 0 61 |  |  | skyseed |
| 12500 | Paddy Serpent | 104 | 1400 | 93 | 11856 | Phys 18D7+55 | 127 | 40% Water 13D7+37 (Water) |  |  | YS | 180 | 57 0 Imm 67 57 57 67 57 57 37 |  | missile_blast | pearl |
| 12501 | Lotus Serpent | 112 | 1600 | 100 | 13664 | Phys 22D7+66 | 154 | 40% Water 15D8+40 (Water) |  | Afraid | YS | 180 | 60 0 Imm 70 60 60 70 60 60 40 |  | missile_blast | pearl |
| 12502 | Cistern Dragon | 120 | 1800 | 106 | 15600 | Phys 27D7+80 | 188 | 45% Water 19D7+56 (Water) |  | Afraid | YS | 180 | 63 0 Imm 73 63 63 73 63 63 43 |  | never_staggers, missile_blast | pearl |
| 12539 | **The Sire** | 150 | 7750 | 128 | 240000 | Phys 37D7+112 | 260 | 30% Fire 26D7+78 (Fire) | 35% Dragon Breath G26 | Afraid | N | 260 | 90 80 80 80 Imm 80 80 60 60 60 |  | never_staggers, missile_blast, detonate, frenzy |  |

## Herd

| Id | Name | L | HP | AC | XP | Attack 1 | Avg | Attack 2 | Spells | Bonus | Fly | Speed | Resistances | Shield | Modifiers | Seed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 12200 | Bloomstag Hind | 55 | 470 | 45 | 3575 | Phys 7D7+18 | 46 |  |  |  | N | 330 | 28 28 28 38 28 28 38 28 28 12 |  | charge | quickpod |
| 12201 | Bloomstag | 65 | 620 | 55 | 4875 | Phys 8D7+22 | 54 |  |  |  | N | 330 | 32 32 32 42 32 32 42 32 32 18 |  | charge | quickpod |
| 12202 | Royal Bloomstag | 78 | 840 | 68 | 6864 | Phys 10D7+29 | 69 |  |  |  | N | 330 | 39 39 39 49 39 39 49 39 39 24 | link source | charge | quickpod |
| 12203 | Bloomstag Fawn | 45 | 170 | 36 | 619 | Phys 5D8+16 | 38 |  |  |  | N | 330 | 22 22 22 32 22 22 32 22 22 9 |  | charge |  |
| 12209 | **The White Hart** | 105 | 2450 | 94 | 48300 | Phys 19D7+54 | 130 | 25% Light 13D7+39 (Light) |  |  | N | 360 | 57 57 57 67 57 57 67 57 57 37 | 1500 KoreField (linked) | never_staggers, charge, blink |  |
| 12250 | Ribbon Unicorn | 65 | 620 | 55 | 4875 | Phys 8D7+22 | 54 | 20% Light 5D8+15 (Light) |  |  | N | 320 | 32 32 32 42 52 32 42 52 32 18 |  | charge | pearl |
| 12251 | Banded Unicorn | 78 | 840 | 68 | 6864 | Phys 10D7+29 | 69 | 25% Light 7D7+20 (Light) | 15% Heal M20 |  | N | 320 | 39 39 39 49 59 39 49 59 39 24 |  | charge | pearl |
| 12252 | Herd Sire | 90 | 1100 | 80 | 9000 | Phys 12D8+31 | 85 | 25% Light 8D8+23 (Light) | 20% Heal G30 |  | N | 320 | 45 45 45 55 65 45 55 65 45 30 |  | charge | pearl |
| 12299 | **The Islandback** | 110 | 3550 | 137 | 52800 | Phys 21D7+61 | 145 | 35% Water 14D8+38 (Water) |  |  | N | 120 | 30 59 Imm 69 59 59 69 59 59 70 |  | never_staggers, missile_blast, detonate |  |
| 12420 | Furrowback | 104 | 2100 | 93 | 11856 | Phys 18D7+55 | 127 |  |  |  | N | 220 | 57 57 57 67 57 57 67 57 57 37 |  | never_staggers, charge, detonate | ironwood |
| 12421 | Bull Furrowback | 114 | 2450 | 101 | 14136 | Phys 23D7+70 | 162 |  |  |  | N | 220 | 61 61 61 71 61 61 71 61 61 41 |  | never_staggers, charge, detonate | ironwood |
| 12422 | Elder Furrowback | 124 | 2850 | 109 | 16616 | Phys 29D8+75 | 206 |  |  |  | N | 220 | 65 65 65 75 65 65 75 65 65 45 |  | never_staggers, charge, detonate | ironwood |

## Banks

| Id | Name | L | HP | AC | XP | Attack 1 | Avg | Attack 2 | Spells | Bonus | Fly | Speed | Resistances | Shield | Modifiers | Seed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 12350 | Decanting Bank | 70 | 2100 | 60 | 11200 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 20 |  | anchored |  |
| 12351 | Decanting Bank | 70 | 2100 | 60 | 11200 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 20 |  | anchored |  |
| 12352 | Decanting Bank | 70 | 2100 | 60 | 11200 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 20 |  | anchored |  |
| 12353 | Decanting Bank | 70 | 2100 | 60 | 11200 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 20 |  | anchored |  |
| 12354 | Decanting Bank | 70 | 2100 | 60 | 11200 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 20 |  | anchored |  |
| 12355 | Decanting Bank | 70 | 2100 | 60 | 11200 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 20 |  | anchored |  |
| 12356 | Decanting Bank | 70 | 2100 | 60 | 11200 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 20 |  | anchored |  |
| 12357 | Decanting Bank | 70 | 2100 | 60 | 11200 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 20 |  | anchored |  |
| 12358 | Decanting Bank | 70 | 2100 | 60 | 11200 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 20 |  | anchored |  |
| 12359 | Decanting Bank | 70 | 2100 | 60 | 11200 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 20 |  | anchored |  |
| 12510 | Decanting Bank | 110 | 4600 | 98 | 26400 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 20 |  | anchored |  |
| 12511 | Decanting Bank | 110 | 4600 | 98 | 26400 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 20 |  | anchored |  |
| 12512 | Decanting Bank | 110 | 4600 | 98 | 26400 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 20 |  | anchored |  |
| 12513 | Decanting Bank | 110 | 4600 | 98 | 26400 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 20 |  | anchored |  |
| 12514 | Decanting Bank | 110 | 4600 | 98 | 26400 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 20 |  | anchored |  |
| 12515 | Decanting Bank | 110 | 4600 | 98 | 26400 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 20 |  | anchored |  |
| 12516 | Decanting Bank | 110 | 4600 | 98 | 26400 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 20 |  | anchored |  |
| 12517 | Decanting Bank | 110 | 4600 | 98 | 26400 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 20 |  | anchored |  |
| 12518 | Decanting Bank | 110 | 4600 | 98 | 26400 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 20 |  | anchored |  |
| 12519 | Decanting Bank | 110 | 4600 | 98 | 26400 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 20 |  | anchored |  |
| 12520 | Decanting Bank | 110 | 4600 | 98 | 26400 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 20 |  | anchored |  |
| 12521 | Decanting Bank | 110 | 4600 | 98 | 26400 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 20 |  | anchored |  |

## Gleaners

| Id | Name | L | HP | AC | XP | Attack 1 | Avg | Attack 2 | Spells | Bonus | Fly | Speed | Resistances | Shield | Modifiers | Seed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 12480 | Gleaner | 100 | 650 | 90 | 5500 | Phys 10D7+29 | 69 |  |  |  | Y | 420 | 55 55 55 65 55 55 65 55 55 35 |  | mm9_ai | aimgrain |
| 12481 | Rook Gleaner | 106 | 720 | 95 | 6148 | Phys 11D8+30 | 80 |  |  |  | Y | 420 | 57 57 57 67 57 57 67 57 57 37 |  | mm9_ai | aimgrain |
| 12482 | Carrion Gleaner | 112 | 800 | 100 | 6832 | Phys 13D8+34 | 92 |  |  | Disease2 | Y | 420 | 60 60 60 70 60 60 70 60 60 40 |  | mm9_ai | aimgrain |

## Fixtures

Ruling K-15. Sensor posts, hung hives and hung seed pods **stay rows**: each carries lane W's fault tag and a KoreTag shield, one point that takes nothing from spells, so a spell that strikes the whole map cannot break them; blows, arrows and blasters do. The eleven kinds from Thin Hedge Panel to Glasshouse Pane **stand in for structures and retire with W-9**: they are in slice 0 and slice 1 only. The decanting banks (above) stay rows too.

| Id | Name | L | HP | AC | XP | Attack 1 | Avg | Attack 2 | Spells | Bonus | Fly | Speed | Resistances | Shield | Modifiers | Seed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 12550 | Sensor Post | 100 | 200 | 90 | 0 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 0 | 1 KoreTag | anchored |  |
| 12551 | Sensor Post | 100 | 200 | 90 | 0 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 0 | 1 KoreTag | anchored |  |
| 12552 | Sensor Post | 100 | 200 | 90 | 0 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 0 | 1 KoreTag | anchored |  |
| 12553 | Sensor Post | 100 | 200 | 90 | 0 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 0 | 1 KoreTag | anchored |  |
| 12554 | Sensor Post | 100 | 200 | 90 | 0 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 0 | 1 KoreTag | anchored |  |
| 12555 | Sensor Post | 100 | 200 | 90 | 0 | Phys - | 0 |  |  |  | N | 0 | 20 0 50 50 Imm Imm Imm 50 50 0 | 1 KoreTag | anchored |  |
| 12560 | Hung Hive | 50 | 60 | 40 | 0 | Phys - | 0 |  |  |  | Y | 0 | 0 25 25 25 Imm Imm Imm 25 25 0 | 1 KoreTag | anchored |  |
| 12561 | Hung Seed Pod | 100 | 60 | 90 | 0 | Phys - | 0 |  |  |  | Y | 0 | 0 55 55 55 Imm Imm Imm 55 55 0 | 1 KoreTag | anchored |  |
| 12570 | Thin Hedge Panel | 50 | 120 | 40 | 0 | Phys - | 0 |  |  |  | N | 0 | 0 25 25 25 Imm Imm Imm 25 25 0 |  | anchored |  |
| 12571 | Cracked Pier | 50 | 400 | 40 | 0 | Phys - | 0 |  |  |  | N | 0 | 0 25 25 25 Imm Imm Imm 25 25 0 |  | anchored |  |
| 12572 | Ice Block | 50 | 150 | 40 | 0 | Phys - | 0 |  |  |  | N | 0 | 0 25 25 25 Imm Imm Imm 25 25 0 |  | anchored |  |
| 12573 | Wax Cap | 50 | 80 | 40 | 0 | Phys - | 0 |  |  |  | Y | 0 | 0 25 25 25 Imm Imm Imm 25 25 0 |  | anchored |  |
| 12574 | Cracked Silo Wall | 100 | 400 | 90 | 0 | Phys - | 0 |  |  |  | N | 0 | 0 55 55 55 Imm Imm Imm 55 55 0 |  | anchored |  |
| 12575 | Brass Fence Panel | 100 | 200 | 90 | 0 | Phys - | 0 |  |  |  | N | 0 | 0 55 55 55 Imm Imm Imm 55 55 0 |  | anchored |  |
| 12576 | Crust Plate | 100 | 100 | 90 | 0 | Phys - | 0 |  |  |  | N | 0 | 0 55 55 55 Imm Imm Imm 55 55 0 |  | anchored |  |
| 12577 | Hollow Log | 100 | 300 | 90 | 0 | Phys - | 0 |  |  |  | N | 0 | 0 55 55 55 Imm Imm Imm 55 55 0 |  | anchored |  |
| 12578 | Fuel Cell | 100 | 150 | 90 | 0 | Phys - | 0 |  |  |  | N | 0 | 0 55 55 55 Imm Imm Imm 55 55 0 |  | anchored |  |
| 12579 | Side Hatch | 100 | 300 | 90 | 0 | Phys - | 0 |  |  |  | N | 0 | 0 55 55 55 Imm Imm Imm 55 55 0 |  | anchored |  |
| 12580 | Glasshouse Pane | 50 | 30 | 40 | 0 | Phys - | 0 |  |  |  | N | 0 | 0 25 25 25 Imm Imm Imm 25 25 0 |  | anchored |  |
