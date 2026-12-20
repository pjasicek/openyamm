# D-246: the second delivery's normal items (prices, like-items, tiers, weights)

Three deciders, the same brief (`D246_D247_BRIEF.md`), then one convergence round (`D246_D247_ROUND2.md`): all three
accepted the majority composite. Converged 2026-12-08.

The pack has 41 normal items (the brief said 38): 5 gauntlets, 5 small shields, 5 large shields, 6 cloaks, 4 belts,
4 rings, 4 amulets, 4 Wakazashi, 4 Nunchakas.

## Ruling

- D-242's method carries over. Like = the non-artifact engine item of the same slot, skill and Mod1 base with the same
  AC (armour pieces: every one has an exact match); weapons the same skill and dice with the nearest Mod2 (ties: the
  higher); belts, rings, amulets (no stat) the same-slot engine item nearest the contributor's gold (ties: the higher);
  AC twins go to the one nearest the contributor's gold.
- Contributor's AC and damage kept: cloaks 1/3/5/7/8/9 (the pack's table, not the ladder sheet's column); Wakazashi 2d4
  (Weapon, Sword) and Nunchakas 2d3 (Weapon, Mace, U-21) at +0/+3/+6/+9 (Mod2 adds to attack and damage).
- Value = the like-item's engine value for every piece; the contributor's gold only picks the like. Weapons with no
  exact engine match: linear between the two same-dice engine neighbours, rounded to 10. This replaces D-242's "belts
  at the engine median of their tier".
- Tier = the like-item's weighted-mean treasure level, rounded (reproduces every ladder row of sets 1-10).
- Weights = k x the mean random_items vector of the engine's non-artifact items of the same family (slot, skill, Mod1
  base; small and large shields separate) and tier, half up, at least 1 at the peak. k = 1/2 for gauntlets, small
  shields, large shields, cloaks, belts, rings, amulets; k = 1 for swords and maces.
- World:xeen, sold in Xeen's shops (no NoShop). MAW: the like-item's base (`tools/maw/xeen_balance.py`).

| Item | Stat | Like | Value | Tier | Weights |
|---|---|---|---|---|---|
| Leatherbound Gloves | 1+2 | 1712 Gauntlets | 100 | 3 | 2,6,6,4,2,0 |
| Bronze Gauntlets | 1+5 | 1713 Knight Gauntlets | 250 | 3 | 2,6,6,4,2,0 |
| Coralweave Gauntlets | 1+7 | 129 Steel Gauntlets | 450 | 4 | 0,3,5,7,5,0 |
| Runic Gauntlets | 1+9 | 915 Dragon Hide Gauntlets | 650 | 5 | 0,0,2,4,6,7 |
| Obsidian Gauntlets | 1+11 | 1715 Cavalier Gauntlets | 750 | 5 | 0,0,2,4,6,7 |
| Traveler's Buckler | 2+1 | 886 Crude Buckler | 50 | 2 | 6,6,3,0,0,0 |
| Sandstrider Shield | 2+3 | 1687 Rusty Bronze Shield | 150 | 2 | 6,6,3,0,0,0 |
| Fairywood Guard | 2+4 | 887 Bronze Shield | 200 | 2 | 6,6,3,0,0,0 |
| Skyhunter Buckler | 2+6 | 1688 Steel Shield | 300 | 3 | 0,1,4,2,0,0 |
| Obsidian Disc | 2+8 | 106 Calvary Shield | 400 | 3 | 0,1,4,2,0,0 |
| Watchman's Shield | 4+2 | 1681 Kite Shield | 200 | 2 | 4,5,3,0,0,0 |
| River Ward Shield | 4+4 | 100 Thornbark Shield | 300 | 2 | 4,5,3,0,0,0 |
| Dwarven Bastion | 4+6 | 1683 Castle Shield | 400 | 3 | 0,0,4,2,0,0 |
| Kalindran Tower Shield | 4+8 | 101 Regnan Tournament Shield | 500 | 3 | 0,0,4,2,0,0 |
| Dragonguard Aegis | 4+10 | 1684 Celestial Shield | 550 | 4 | 0,0,4,4,4,1 |
| Wayfarer's Cape | 1+0 | 122 Traveler's Cloak | 50 | 3 | 2,5,8,5,3,0 |
| Sandstrider's Wrap | 1+2 | 123 Moon Temple Cloak | 150 | 3 | 2,5,8,5,3,0 |
| Ferryman's Cape | 1+4 | 124 Alvar Cloak | 350 | 4 | 0,2,5,10,5,0 |
| Fairywood Veil | 1+6 | 1710 Cardinal Cloak | 500 | 5 | 0,0,2,4,6,7 |
| Frostbound Mantle | 1+7 | 910 Elegant Cloak | 600 | 5 | 0,0,2,4,6,7 |
| Ashen Mantle | 1+8 | 1711 Doom's Day Cloak | 750 | 5 | 0,0,2,4,6,7 |
| Wanderer's Belt | - | 117 Studded Leather Belt | 40 | 3 | 0,4,4,3,2,0 |
| Scout's Belt | - | 1703 Mercenary Belt | 100 | 3 | 0,4,4,3,2,0 |
| Ironbound Girdle | - | 1704 Vanguard Belt | 250 | 4 | 0,0,3,4,3,0 |
| Runekeeper's Sash | - | 1706 Sovereign Belt | 600 | 5 | 0,0,2,3,5,6 |
| Vertigo Copper Band | - | 137 Bronze Ring | 100 | 2 | 7,10,6,4,0,0 |
| Rivercity Pearl Ring | - | 923 Pearl Ring | 300 | 2 | 7,10,6,4,0,0 |
| Sandcaster Jeweled Ring | - | 924 Platinum Ring | 500 | 4 | 0,0,5,8,8,0 |
| Kalindran Royal Signet | - | 1726 Blessed Ring | 1000 | 4 | 0,0,5,8,8,0 |
| Shangri-La Charm | - | 932 Eyeball Amulet | 300 | 3 | 0,5,5,4,2,0 |
| Fairywood Pendant | - | 1732 Turquoise Amulet | 500 | 3 | 0,5,5,4,2,0 |
| Necropolis Onyx Amulet | - | 1734 Claw Amulet | 1000 | 4 | 0,1,4,4,4,0 |
| Pyramid Sun Medallion | - | 151 Locus Amulet | 1750 | 6 | 0,0,0,0,0,3 |
| Wakazashi | 2d4+0 | 814 Cutlass | 40 | 2 | 3,6,3,0,0,0 |
| Honed Wakazashi | 2d4+3 | 815 Goblin Cutlass | 340 | 3 | 0,7,6,3,0,0 |
| Veteran Wakazashi | 2d4+6 | 1615 Pirate Cutlass | 490 | 4 | 0,0,5,7,3,0 |
| Master Wakazashi | 2d4+9 | 19 Regnan Falchion | 820 | 4 | 0,0,5,7,3,0 |
| Nunchakas | 2d3+0 | 852 Crude Mace | 25 | 1 | 8,2,0,0,0,0 |
| Reinforced Nunchakas | 2d3+3 | 853 Spiked Mace | 160 | 3 | 0,6,6,3,0,0 |
| War Nunchakas | 2d3+6 | 1654 Thunder Mace | 300 | 4 | 0,0,5,7,4,0 |
| Master Nunchakas | 2d3+9 | 69 Reverend Sceptre | 450 | 5 | 0,0,0,3,8,5 |

Round 1 differed on: weapon prices (like value vs interpolated; 2 of 3 interpolated), belt/ring/amulet prices
(contributor's vs like's; 2 of 3 like's), k for rings/amulets (1/2 vs 1) and weapons (1/2 vs 1), shields as one or two
families. Round 2: all three accepted the majority on each. Least certain: the k values (a one-number change).
